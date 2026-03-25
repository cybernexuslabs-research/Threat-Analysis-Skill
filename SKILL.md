---
name: threat-analysis
description: >
  Threat intelligence analysis skill that searches RSS feeds for a given search term,
  reads and summarizes each article, extracts IOCs, maps MITRE ATT&CK techniques, tags
  threat actors, assigns AI-based severity scores, and produces a timestamped Markdown
  report with cross-article connection analysis. Use this skill whenever the user asks
  to search for threat intelligence, analyze threats, run a TI feed search, research
  threat actors or malware, or wants a threat report on any topic such as ransomware,
  CVEs, APT groups, or vulnerability campaigns. Trigger even if the user just says
  something like "run a threat search on X" or "what are feeds saying about Y".
---

# Threat Analysis Skill

Produces a comprehensive, timestamped Markdown threat intelligence report for a given
search term by searching RSS feeds, fetching article content, and running AI enrichment.

---

## Inputs

| Input | Description |
|---|---|
| `search_term` | The threat topic to research (e.g. "ransomware", "CVE-2024-1234", "LockBit") |
| `since` | Optional time filter (e.g. "7d", "today", "2025-01-01"). Default: last 7 days |
| `max_results` | Optional cap on articles to analyze. Default: 20 |

---

## Workflow

### Step 1 — Search RSS Feeds

Use the bundled `scripts/trawl.py` to find matching articles. A default `scripts/config.json`
with 26 curated cybersecurity feeds is included. Users can edit `config.json` to add or
remove feeds at any time.

```bash
python scripts/trawl.py "<search_term>" \
  --config scripts/config.json \
  --format json \
  --since 7d \
  --max-results 20 \
  --quiet
```

- Parse the JSON output into a list of `SearchResult` objects
- Each result contains: `title`, `link`, `published`, `summary`, `feed_title`
- If zero results found: report this to user and stop

---

### Step 2 — Fetch Full Article Content

For each search result, fetch full article content using the bundled fetch script via Bash.
Run up to 5 fetches concurrently using background tasks.

```bash
python scripts/fetch_article.py "<url>"
```

- Exit 0 + stdout = success, use the printed text as article content
- Exit 1 / empty output = failure, fall back to the RSS `summary` field
- The script tries `requests` with full browser headers first, then falls back to
  headless Chrome (`/Applications/Google Chrome.app`) for Cloudflare-protected sites
- Do NOT flag failed fetches in the report — skip silently
- Do NOT use the WebFetch tool for article content — it routes through Anthropic's
  servers and will be blocked by WAFs on sites like Dark Reading and SecurityWeek

---

### Step 3 — AI Enrichment (per article)

For each article, run enrichment using the Claude API. See `references/enrichment-prompt.md`
for the full system prompt. The enrichment call must return structured JSON with:

```json
{
  "summary": "2-3 sentence analyst summary",
  "severity": "Critical | High | Medium | Low",
  "severity_rationale": "One sentence explaining the score",
  "iocs": {
    "ips": [],
    "domains": [],
    "hashes": [],
    "cves": [],
    "urls": []
  },
  "threat_actors": [],
  "mitre_techniques": [
    {
      "id": "T1486",
      "name": "Data Encrypted for Impact",
      "tactic": "Impact",
      "procedure": "Actors deployed LockBit ransomware to encrypt files across network shares using AES-256, or null if not described"
    }
  ]
}
```

Process articles concurrently where possible (max 5 in parallel) to reduce latency.

---

### Step 4 — Cross-Article Analysis

After all articles are enriched, run a second AI call to identify connections.
See `references/correlation-prompt.md` for the prompt template.

Look for:
- **Shared IOCs** — same IP, domain, hash, or CVE appears in 2+ articles
- **Shared threat actors** — same group mentioned across multiple sources
- **Campaign threads** — articles describing the same attack chain or incident
- **Emerging patterns** — new TTPs, targeted sectors, or geographic trends
- **Timeline coherence** — ordering events to reconstruct a campaign

---

### Step 5 — Generate Markdown Report

Assemble the final report using the structure in `references/report-template.md`.

Save to disk as:
```
threat-report-<search_term>-<YYYYMMDD-HHMMSS>.md
```

Example: `threat-report-ransomware-20250308-142233.md`

---

## Error Handling

| Situation | Action |
|---|---|
| Feed fetch fails | Skip feed silently, continue |
| Article fetch fails | Use RSS summary as fallback |
| Paywall detected (403, login redirect) | Use RSS summary as fallback |
| Zero articles found | Inform user, suggest broadening search |
| Enrichment API error | Skip article, note count in report footer |

---

## Reference Files

- `references/enrichment-prompt.md` — System + user prompt for per-article AI enrichment
- `references/correlation-prompt.md` — Prompt for cross-article connection analysis
- `references/report-template.md` — Full Markdown report structure with field mappings

---

## Bundled Scripts

| File | Purpose |
|---|---|
| `scripts/trawl.py` | RSS feed search engine |
| `scripts/fetch_article.py` | Article fetcher: browser headers + headless Chrome fallback |
| `scripts/config.json` | 26 curated cybersecurity feed URLs + settings |

## Python Dependencies

```
feedparser
requests
beautifulsoup4
```

Install with: `pip install feedparser requests beautifulsoup4`
