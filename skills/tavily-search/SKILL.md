---
name: tavily-search
description: "Fresh web search via the Tavily API (summaries, citations, optional news mode). Use when you need current information, multi-source evidence, or context beyond local files. Requires the TAVILY_API_KEY secret and outbound HTTPS access."
metadata:
  openclaw:
    emoji: "🧭"
    requires:
      bins: ["python3"]
    env: ["TAVILY_API_KEY"]
---

# Tavily Search Skill

Tap Tavily's hosted search to fetch up-to-date web results, generate short answers, and cite sources directly from the API.

## Prerequisites

1. Store the Tavily key as `TAVILY_API_KEY` via `openclaw secrets configure` and `openclaw secrets reload`.
2. Confirm it is available with `python3 skills/tavily-search/scripts/tavily_search.py "ping" --max-results 1`.
3. Keep requests focused (Tavily is metered per query).

## Quick Start

```bash
# Basic SERP + synthesized answer
python3 skills/tavily-search/scripts/tavily_search.py \
  "latest EU AI Act implementation timeline" \
  --search-depth advanced \
  --include-answer \
  --max-results 5 \
  --pretty
```

Response fields:
- `answer`: Optional natural-language summary (enable `--include-answer`).
- `results[]`: Each entry has `title`, `url`, `content`, `score`, and optional `raw_content`.
- `images[]`: Only when `--include-images` is set.
- `response_time`, `request_id`: Useful for logging.

Always cite at least the top two relevant URLs in your final reply.

## Tool Reference: `scripts/tavily_search.py`

| Flag | Purpose |
| --- | --- |
| `query` (positional) | Required search string. |
| `--search-depth {basic,advanced}` | Use `advanced` for harder research (slower, more crawling). |
| `--topic {general,news}` | Bias ranking for evergreen vs time-sensitive topics. |
| `--max-results N` | Cap returned results (default API behavior is 5). |
| `--include-answer` | Ask Tavily to summarize findings. |
| `--include-images` / `--include-image-descriptions` | Request images plus descriptions. |
| `--include-raw-content` | Return raw page text (token-heavy; only when needed). |
| `--include-domains foo.com` | Whitelist domains (repeat flag or comma-separate). |
| `--exclude-domains foo.com` | Blacklist domains. |
| `--timeout SECONDS` | Default 30s. |
| `--pretty` | Pretty-print JSON output. |

The script POSTs to `https://api.tavily.com/search` using the env key, handles HTTP errors, and prints JSON (either raw or formatted). Extend the script if you need additional parameters—its payload builder is centralized in one function.

## Suggested Workflow

1. **Clarify the intent**: identify entities, timeframe, and desired depth.
2. **Pick parameters**:
   - Start with `--search-depth basic` for quick lookups; upgrade to `advanced` if results are thin.
   - Use `--topic news` for breaking stories (<48h) so Tavily prioritizes freshness.
   - Set `--include-answer` when you want Tavily’s own synthesis (still verify sources).
   - Restrict domains with `--include-domains` for niche searches; blacklist spam with `--exclude-domains`.
3. **Run the script** and capture the JSON (pretty output is easier to scan).
4. **Analyze results**:
   - Inspect `score` plus the snippet `content` to judge relevance.
   - If enabled, review `answer` but always corroborate with `results`.
   - If more context is needed, re-query with adjusted keywords or `advanced` depth.
5. **Respond**:
   - Synthesize in your own words.
   - Cite URLs inline (e.g., `[Source](link)`), mentioning publication names when possible.
   - Note uncertainties or conflicting sources.

## Examples

### Rapid fact check

```
python3 skills/tavily-search/scripts/tavily_search.py \
  "openclaw latest release notes" \
  --search-depth basic --max-results 3 --include-answer --pretty
```

Use when verifying documentation updates or release cadence. Cite at least two unique domains.

### News-focused brief

```
python3 skills/tavily-search/scripts/tavily_search.py \
  "taiwan earthquake relief efforts" \
  --topic news --search-depth advanced --include-answer --max-results 6 --pretty
```

Switch to `--topic news` for rapidly evolving stories. Summaries should mention report timestamps when available.

### Domain-restricted research

```
python3 skills/tavily-search/scripts/tavily_search.py \
  "typescript AST transforms" \
  --include-domains devblogs.microsoft.com,betterprogramming.pub \
  --search-depth advanced --max-results 4 --pretty
```

Combines whitelists with advanced crawling to keep results focused on trusted sources.

## Best Practices & Notes

- **Respect rate limits**: batch related questions into one well-formed query instead of spamming multiple trivial ones.
- **Avoid leaking the API key**: never echo `TAVILY_API_KEY` or include it in logs/output.
- **Handle failures**: HTTP errors are printed to stderr; rerun with adjusted query or check https://status.tavily.com/ if issues persist.
- **Citations matter**: users care about provenance—surface URLs + publication names.
- **Raw content**: enabling `--include-raw-content` dramatically increases payload size; only use when you need quotes.
- **Images**: `--include-images` can aid summaries but increases latency; skip unless the request truly needs visuals.

This skill is intentionally lean: extend the script or add reference docs if future workflows demand more specific patterns.
