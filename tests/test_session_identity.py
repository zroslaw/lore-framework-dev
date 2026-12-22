#!/usr/bin/env python3
"""Tests for the v49 `session:` map: `session-takeover identity` and the strict
native-log match. Four fixtures: own keys from env (Claude), own keys from input
lines with the engine id from the native log (Cursor), a hand-booted engine with
no own keys (Codex), and nothing resolvable.

Run:  python3 tests/test_session_identity.py -v
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMEWORK_DIR = os.environ.get(
    "LR_FRAMEWORK_DIR",
    os.path.abspath(os.path.join(HERE, "..", "..", "lore-framework")),
)
SCRIPT = os.path.join(FRAMEWORK_DIR, "scripts", "session-takeover")
sys.path.insert(0, os.path.join(HERE, "fixtures"))
from archive_fixture import claude_projects_session, codex_sessions_log  # noqa: E402

CODEX_ID = "019f0000-1111-7222-8333-444455556666"


def parse(block):
    """The block is `session:` plus `  key: "value"` lines (JSON strings)."""
    lines = block.split("\n")
    assert lines[0] == "session:" and lines[-1] == "", block
    out = {}
    for line in lines[1:-1]:
        assert line.startswith("  "), line
        key, value = line[2:].split(": ", 1)
        key = json.loads(key) if key.startswith('"') else key
        out[key] = json.loads(value)
    return out


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="lr-identity-")
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(("LORE_SESSION_", "CLAUDE_CODE_SESSION",
                                         "ANTIGRAVITY_", "CODEX_THREAD",
                                         "CURSOR_CONVERSATION"))}
        self.env.update(
            CLAUDE_PROJECTS=os.path.join(self.tmp, "claude"),
            CODEX_HOME=os.path.join(self.tmp, "codex"),
            CURSOR_HOME=os.path.join(self.tmp, "cursor"),
        )

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_identity(self, *args, stdin="", **extra_env):
        proc = subprocess.run(
            [sys.executable, SCRIPT, "identity", *args], input=stdin.encode(),
            capture_output=True, env={**self.env, **extra_env})
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.warnings = proc.stderr.decode()
        return parse(proc.stdout.decode())

    def test_1_claude_keys_from_env(self):
        d = self.run_identity(
            "--engine", "claude", "--lore-uuid", "U-1",
            CLAUDE_CODE_SESSION_ID="0bec15b4-aaaa",
            LORE_SESSION_RUNNER_ID="run-42", LORE_SESSION_TEAM="payments")
        self.assertEqual(list(d.items()), [
            ("engine", "claude"), ("engine_session_id", "0bec15b4-aaaa"),
            ("runner_id", "run-42"), ("team", "payments")])
        self.assertEqual(self.warnings, "")

    def test_2_cursor_keys_from_input_engine_id_from_log(self):
        cid = "7c1d2e3f-0000-4000-8000-123456789abc"
        d = os.path.join(self.tmp, "cursor", "projects", "p", "agent-transcripts", cid)
        os.makedirs(d)
        with open(os.path.join(d, cid + ".jsonl"), "w") as fh:
            fh.write('{"role":"user","message":{"content":[{"type":"text","text":"UUID-CUR-1"}]}}\n')
        d = self.run_identity(
            "--engine", "cursor", "--lore-uuid", "UUID-CUR-1", "--input", "-",
            stdin="Session runner_id:  rs-9 \r\nSession note: a: \"b\" $(x) \u00e9\nother\n",
            LORE_SESSION_RUNNER_ID="env-loses")
        self.assertEqual(d["engine_session_id"], cid)
        self.assertEqual(d["runner_id"], "rs-9")  # input wins over env
        self.assertEqual(d["note"], 'a: "b" $(x) \u00e9')

    def test_3_codex_no_own_keys(self):
        codex_sessions_log(self.env["CODEX_HOME"], CODEX_ID, "UUID-CDX-1")
        d = self.run_identity("--engine", "codex", "--lore-uuid", "UUID-CDX-1")
        self.assertEqual(d, {"engine": "codex", "engine_session_id": CODEX_ID})
        d = self.run_identity("--engine", "codex", CODEX_THREAD_ID="thread-1")
        self.assertEqual(d["engine_session_id"], "thread-1")

    def test_4_nothing_resolvable(self):
        d = self.run_identity("--engine", "codex", "--lore-uuid", "UUID-NONE")
        self.assertEqual(d, {"engine": "codex"})
        d = self.run_identity("--engine", "claude", CLAUDE_CODE_SESSION_ID="  ",
                              LORE_SESSION_EMPTY="")
        self.assertEqual(d, {"engine": "claude"})
        self.assertEqual(self.warnings, "")

    def test_cursor_env(self):
        d = self.run_identity("--engine", "cursor",
                              CURSOR_CONVERSATION_ID="conv-c")
        self.assertEqual(d["engine_session_id"], "conv-c")

    def test_antigravity_env(self):
        d = self.run_identity("--engine", "antigravity",
                              ANTIGRAVITY_CONVERSATION_ID="conv-7")
        self.assertEqual(d["engine_session_id"], "conv-7")

    def test_given_framework_key_wins(self):
        d = self.run_identity(
            "--engine", "claude", "--input", "-", CLAUDE_CODE_SESSION_ID="own",
            stdin="Session engine_session_id: given\n",
            LORE_SESSION_ENGINE="other")
        self.assertEqual(d, {"engine": "other", "engine_session_id": "given"})

    def test_bad_items_are_dropped_not_cut(self):
        d = self.run_identity(
            "--engine", "claude", "--input", "-",
            stdin="Session Bad: x\nSession 1a: x\nSession sep: a\u2028b\n"
                  "Session ctl: a\x07b\nSession " + "k" * 49 + ": x\n",
            LORE_SESSION_LONG="x" * 513, LORE_SESSION_MAX="x" * 512,
            LORE_SESSION_LINES="a\nb", **{"LORE_SESSION_A-B": "x"})
        self.assertEqual(d, {"engine": "claude", "max": "x" * 512})
        self.assertEqual(self.warnings.count("warning: dropped"), 8, self.warnings)

    def test_key_limit_counts_framework_keys(self):
        extra = {"LORE_SESSION_K%02d" % i: "v" for i in range(40)}
        d = self.run_identity("--engine", "claude",
                              CLAUDE_CODE_SESSION_ID="s", **extra)
        self.assertEqual(len(d), 32)
        self.assertIn("k29", d)
        self.assertNotIn("k30", d)

    def test_yaml_words_are_quoted_keys(self):
        d = self.run_identity("--engine", "claude", LORE_SESSION_ON="1")
        self.assertEqual(d["on"], "1")

    def test_input_from_file(self):
        path = os.path.join(self.tmp, "lines")
        with open(path, "w") as fh:
            fh.write("Session a: 1\n")
        self.assertEqual(self.run_identity("--engine", "x", "--input", path)["a"], "1")
        self.assertEqual(self.run_identity("--engine", "x", "--input", path + "-no"),
                         {"engine": "x"})

    def test_concurrent_sessions_never_take_the_others_id(self):
        # Another session's log is newer; ours has not flushed the UUID yet.
        claude_projects_session(self.env["CLAUDE_PROJECTS"], "other-session", "UUID-OTHER")
        d = self.run_identity("--engine", "claude", "--lore-uuid", "UUID-MINE")
        self.assertNotIn("engine_session_id", d)

    def test_claude_log_stem_when_env_missing(self):
        claude_projects_session(self.env["CLAUDE_PROJECTS"], "sess-A", "UUID-A")
        claude_projects_session(self.env["CLAUDE_PROJECTS"], "sess-B", "UUID-B")
        d = self.run_identity("--engine", "claude", "--lore-uuid", "UUID-A")
        self.assertEqual(d["engine_session_id"], "sess-A")


if __name__ == "__main__":
    unittest.main()
