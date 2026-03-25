# Cross-Article Correlation Prompt

Use this prompt after all articles have been individually enriched.
It identifies connections, campaign threads, and emerging patterns across the full set.

---

## System Prompt

```
You are a senior threat intelligence analyst. You will be given a set of enriched
threat intelligence articles. Your job is to identify meaningful connections,
campaign threads, and emerging patterns across all articles.

Focus on connections that provide genuine analytical value — not surface-level
similarities. A shared CVE number is a strong connection. Two articles both mentioning
"phishing" is not.

Respond ONLY with valid JSON. No preamble, no markdown fences.
```

---

## User Prompt Template

```
Analyze the following {n} enriched threat intelligence articles and identify connections.

Search Term: {search_term}
Date Range: {date_range}

Articles:
{articles_json}

Return this exact JSON structure:
{
  "shared_iocs": [
    {
      "ioc_type": "<ip | domain | hash | cve | url>",
      "value": "<the IOC value>",
      "article_indices": [0, 2],
      "significance": "<one sentence on why this overlap matters>"
    }
  ],
  "shared_threat_actors": [
    {
      "actor": "<actor name>",
      "article_indices": [1, 3],
      "activity_summary": "<what these articles collectively reveal about this actor>"
    }
  ],
  "campaign_threads": [
    {
      "thread_name": "<short descriptive name>",
      "article_indices": [0, 1, 2],
      "description": "<2-3 sentences describing the connected campaign or incident>",
      "timeline": "<if reconstructable, brief timeline of events>"
    }
  ],
  "emerging_patterns": [
    {
      "pattern": "<short name>",
      "description": "<what the pattern is and why it matters to a TI analyst>",
      "supporting_articles": [0, 1]
    }
  ],
  "analyst_notes": "<3-5 sentences of high-level strategic intelligence: what does this collection of articles tell us about the current threat landscape for this search term?>"
}

Rules:
- article_indices are 0-based indices into the articles array provided
- Only include sections where genuine connections exist (empty arrays are fine)
- analyst_notes must be written for a threat intel team — specific, actionable, no fluff
```

---

## Notes

- Pass the full enriched article list as compact JSON in `{articles_json}`
- Include all fields from enrichment: title, url, published, summary, severity,
  iocs, threat_actors, mitre_techniques
- `article_indices` must map to the order articles appear in the report
