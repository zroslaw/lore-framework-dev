#!/usr/bin/env python3
"""Remote git calls keep the SSH command that the user configured.

Stdlib only, no network: an SSH remote is served by a local stand-in script
that runs the `git-upload-pack` command on this machine.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

FRAMEWORK = Path(os.environ.get(
    "LR_FRAMEWORK_DIR",
    Path(__file__).resolve().parents[2] / "lore-framework")).resolve()
sys.path.insert(0, str(FRAMEWORK / "scripts"))

from lr_core import common, preflight, workspace_refresh  # noqa: E402

FAST = " -o BatchMode=yes -o ConnectTimeout=10"

# Logs its arguments, then serves the repo locally. `-G` is git's probe of an
# unknown client.
STAND_IN = """#!/bin/sh
[ "$1" = "-G" ] && exit 0
printf '%s\\n' "$*" >> "$0.log"
for last; do :; done
eval "exec $last"
"""


class Sandbox(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.global_config = self.tmp / "gitconfig"
        self.global_config.write_text(
            "[user]\n\tname = t\n\temail = t@example.invalid\n"
            "[init]\n\tdefaultBranch = main\n")
        clean = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        clean.update(GIT_CONFIG_NOSYSTEM="1",
                     GIT_CONFIG_GLOBAL=str(self.global_config),
                     GIT_CEILING_DIRECTORIES=str(self.tmp))
        patcher = mock.patch.dict(os.environ, clean, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def git(self, *args):
        return subprocess.run(["git"] + [str(a) for a in args], check=True,
                              stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE).stdout.decode()

    def stand_in(self, name):
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(STAND_IN)
        path.chmod(0o755)
        return path

    def log(self, stand_in):
        log = Path(str(stand_in) + ".log")
        return log.read_text() if log.exists() else ""

    def origin(self, name):
        seed = self.tmp / "origins" / name
        self.git("init", "-q", seed)
        (seed / "file").write_text("one\n")
        self.git("-C", seed, "add", "file")
        self.git("-C", seed, "commit", "-qm", "one")
        return seed

    def ssh_clone(self, origin, dest):
        """A clone whose origin is an SSH URL that is one commit ahead."""
        self.git("clone", "-q", origin, dest)
        self.git("-C", dest, "remote", "set-url", "origin",
                 "ssh://host%s" % origin)
        (origin / "file").write_text("two\n")
        self.git("-C", origin, "commit", "-qam", "two")
        return dest


class NetworkEnv(Sandbox):
    def setUp(self):
        super().setUp()
        self.repo = self.tmp / "repo"
        self.git("init", "-q", self.repo)

    def configure(self, value):
        self.git("-C", self.repo, "config", "core.sshCommand", value)

    def shell_ssh_command(self):
        """GIT_SSH_COMMAND as git sees it under the shell helper."""
        return subprocess.run(
            ["bash", "-c",
             'set -euo pipefail; source "$1"; lr_net_git "$2" '
             "-c 'alias.sshenv=!printf %s \"$GIT_SSH_COMMAND\"' sshenv",
             "bash", str(FRAMEWORK / "scripts" / "git-ssh-env.sh"),
             str(self.repo)],
            check=True, stdout=subprocess.PIPE).stdout.decode()

    def check(self, expected):
        """`expected` is the value to set, or None to set nothing."""
        env = common.network_env(str(self.repo))
        self.assertEqual(env.get("GIT_SSH_COMMAND"), expected)
        self.assertEqual(env["GIT_TERMINAL_PROMPT"], "0")
        inherited = os.environ.get("GIT_SSH_COMMAND", "")
        self.assertEqual(self.shell_ssh_command(),
                         inherited if expected is None else expected)

    def test_nothing_configured(self):
        self.check("ssh" + FAST)

    def test_configured_ssh_keeps_its_arguments(self):
        for command in ("ssh -i /keys/deploy -o BatchMode=no",
                        "/usr/bin/ssh -F /etc/other",
                        '"/opt/Open SSH/ssh.exe" -v',
                        "'/opt/Open SSH/ssh' -v"):
            with self.subTest(command=command):
                self.configure(command)
                self.check(command + FAST)

    def test_other_client_stays(self):
        for command in ("/opt/tools/ssh.sh", "plink -batch", "sshpass -e ssh",
                        "KEY=1 ssh", '"/opt/my ssh/wrapper"'):
            with self.subTest(command=command):
                self.configure(command)
                self.check(None)

    def test_environment_command_wins_over_config(self):
        self.configure("/opt/tools/wrapper")
        os.environ["GIT_SSH_COMMAND"] = "ssh -i /keys/env"
        self.check("ssh -i /keys/env" + FAST)
        os.environ["GIT_SSH_COMMAND"] = "/opt/tools/env-wrapper"
        self.check(None)

    def test_git_ssh_program_stays(self):
        os.environ["GIT_SSH"] = "/opt/tools/ssh"
        self.check(None)
        self.configure("ssh -v")  # config has priority over GIT_SSH
        self.check("ssh -v" + FAST)

    def test_global_config_without_a_repo(self):
        self.git("config", "--global", "core.sshCommand", "/opt/tools/wrapper")
        self.assertNotIn("GIT_SSH_COMMAND", common.network_env())


class RemoteCalls(Sandbox):
    def test_preflight_pull_uses_the_configured_wrapper(self):
        wrapper = self.stand_in("wrapper.sh")
        repo = self.ssh_clone(self.origin("a"), self.tmp / "a")
        self.git("-C", repo, "config", "core.sshCommand", wrapper)
        result = preflight.pull_repo(str(repo), ttl=0, fresh=True)
        self.assertEqual(result["status"], "pulled", result)
        self.assertNotIn("BatchMode", self.log(wrapper))
        self.assertTrue(self.log(wrapper))

    def test_preflight_pull_adds_options_to_a_configured_ssh(self):
        ssh = self.stand_in("bin/ssh")
        repo = self.ssh_clone(self.origin("a"), self.tmp / "a")
        self.git("-C", repo, "config", "core.sshCommand", "%s -i key" % ssh)
        result = preflight.pull_repo(str(repo), ttl=0, fresh=True)
        self.assertEqual(result["status"], "pulled", result)
        self.assertIn("-i key" + FAST, self.log(ssh))

    def test_workspace_pull_resolves_each_repo_and_the_clone(self):
        workspace = self.tmp / "ws"
        workspace.mkdir()
        wrappers = {name: self.stand_in(name + ".sh")
                    for name in ("a", "b", "shared")}
        self.git("config", "--global", "core.sshCommand", wrappers["shared"])
        for name in ("a", "b"):
            repo = self.ssh_clone(self.origin(name), workspace / name)
            self.git("-C", repo, "config", "core.sshCommand", wrappers[name])
        (workspace / "lore-workspace.md").write_text(
            "---\nrepos:\n  - ssh://host%s\n---\n" % self.origin("c"))

        rc, out, err = workspace_refresh._run_workspace_pull(
            str(FRAMEWORK / "scripts" / "workspace-pull"), str(workspace))

        self.assertEqual(rc, 0, out + err)
        for name, own, other in (("a", "a", "b"), ("b", "b", "a")):
            self.assertIn("origins/" + own, self.log(wrappers[own]))
            self.assertNotIn("origins/" + other, self.log(wrappers[own]))
            self.assertEqual((workspace / name / "file").read_text(), "two\n")
        # The clone, and the pull of the new clone, use the global command.
        self.assertIn("origins/c", self.log(wrappers["shared"]))
        self.assertTrue((workspace / "c" / "file").exists())
        for wrapper in wrappers.values():
            self.assertNotIn("BatchMode", self.log(wrapper))

    def test_cursor_scripts_use_the_configured_wrapper(self):
        for script in ("cursor-refresh-plugin", "install-cursor-plugin"):
            with self.subTest(script=script):
                wrapper = self.stand_in(script + ".sh")
                origin = self.origin("origin-" + script)
                (origin / "VERSION").write_text("1\n")
                self.git("-C", origin, "add", "VERSION")
                self.git("-C", origin, "commit", "-qm", "version")
                repo = self.ssh_clone(origin, self.tmp / ("fw-" + script))
                self.git("-C", repo, "config", "core.sshCommand", wrapper)
                subprocess.run(
                    [str(FRAMEWORK / "scripts" / script), str(repo)],
                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.assertEqual((repo / "file").read_text(), "two\n")
                self.assertNotIn("BatchMode", self.log(wrapper))


if __name__ == "__main__":
    unittest.main()
