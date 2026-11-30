---
lore: 1
type: topic
summary: "OpenAI API prompt caching (checked 2026-11-30): prompt_cache_retention (in_memory, 24h) for older models, prompt_cache_options.ttl 30m or 12h for GPT-5.6+, refresh rules, read and write prices, Azure difference, keep-warm pings."
parent: lore-context.md
---

# API prompt caching

Checked 2026-11-30. Source: https://developers.openai.com/api/docs/guides/prompt-caching (first
~40k characters read). Label: **documented**, unless a line says otherwise. Per-model cached-input
prices are in [models lineup](models-lineup.md).

## Two parameter families

- **Older models** — `prompt_cache_retention` (the guide names `gpt-5.5`, `gpt-5.4`, `gpt-5.2`,
  `gpt-4.1`):
  - `in_memory`: entries "typically remain active for around 5 to 10 minutes of inactivity, up to
    one hour".
  - `24h`: "typically keeps entries available for around 30 minutes and can retain them for up to
    24 hours".
  - Default: `24h` for organizations without Zero Data Retention (ZDR); `in_memory` for ZDR
    organizations.
  - No cache-write charge. The cached-input rate depends on the model.
- **GPT-5.6 and later** — `prompt_cache_options.ttl`: `"30m"` (default) or `"12h"`. It does not
  change the older `prompt_cache_retention` parameter.
  - Refresh: "A 30-minute read refreshes coverage to at least 30 minutes after that read". A read
    does not restart the 12-hour clock.
  - Prices: reads cost 0.1x the input rate (0.05x for some GPT-6 models). Writes cost 1.25x input
    (30m) and 2.5x input (12h). These write rates are "not surcharges on top of ordinary input".

## Third-party reports (2026)

- OpenAI community forum: one reporter saw GPT-5.6 cache hits only on exact full-prompt prefixes;
  another saw lower hit rates after a switch to `24h`.
- Azure OpenAI docs: newer models default to `24h` on Azure, and Azure does not support
  `prompt_cache_options`.

## Use for agent frameworks (inference)

A framework that keeps a session's cache warm with periodic pings must ping inside the TTL. With
GPT-5.6+ defaults (30m), ping about every 25 minutes. A ping after the entry expires pays a new
write (1.25x input).

Open: whether Codex with a ChatGPT login follows the API default TTL — see
[open verification items](open-verification-items.md), item 12.
