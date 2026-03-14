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

For each search result, attempt to fetch the full article body.

```python
import requests
from bs4 import BeautifulSoup

def fetch_article(url, timeout=15):
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": "Trawl/1.0"})
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        # Remove boilerplate
        for tag in soup(["nav", "footer", "script", "style", "aside", "header"]):
            tag.decompose()
        return soup.get_text(separator=" ", strip=True)[:8000]  # cap at 8K chars
    except Exception:
        return None  # silently skip failures
```

- If fetch fails (paywall, timeout, 4xx/5xx): use the RSS `summary` field as fallback
- Do NOT flag failed fetches in the report — skip silently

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
    {"id": "T1486", "name": "Data Encrypted for Impact", "tactic": "Impact"}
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
| `scripts/config.json` | 26 curated cybersecurity feed URLs + settings |

## Python Dependencies

```
feedparser
requests
beautifulsoup4
```

Install with: `pip install feedparser requests beautifulsoup4`
