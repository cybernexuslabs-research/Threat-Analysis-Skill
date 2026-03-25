# Threat Intelligence Report Template

This is the Markdown structure for the final output report.
Populate each section using data from Steps 3 and 4 of the skill workflow.

---

## File Naming

```
threat-report-<search_term_slugified>-<YYYYMMDD-HHMMSS>.md
```

Examples:
- `threat-report-ransomware-20250308-142233.md`
- `threat-report-lockbit-20250308-090101.md`
- `threat-report-cve-2024-1234-20250308-113045.md`

---

## Report Structure

```markdown
# Threat Intelligence Report: {search_term}

**Generated:** {YYYY-MM-DD HH:MM:SS UTC}
**Search Term:** `{search_term}`
**Date Range:** {since_date} → {now}
**Articles Analyzed:** {n}
**Sources:** {comma-separated list of unique feed_titles}

---

## Executive Summary

{analyst_notes from correlation step — 3-5 sentences of strategic intelligence}

---

## Severity Distribution

| Severity | Count |
|---|---|
| 🔴 Critical | {n} |
| 🟠 High | {n} |
| 🟡 Medium | {n} |
| 🟢 Low | {n} |

---

## Cross-Article Connections

### Shared IOCs
{If shared_iocs is non-empty:}
| IOC Type | Value | Seen In | Significance |
|---|---|---|---|
| {ioc_type} | `{value}` | Articles {indices} | {significance} |

{If empty: "_No shared IOCs identified across articles._"}

### Shared Threat Actors
{If shared_threat_actors is non-empty:}
#### {actor}
- **Seen in:** Articles {indices}
- **Activity:** {activity_summary}

{If empty: "_No shared threat actors identified._"}

### Campaign Threads
{If campaign_threads is non-empty:}
#### {thread_name}
- **Articles:** {indices}
- **Description:** {description}
- **Timeline:** {timeline if present}

{If empty: "_No campaign threads identified._"}

### Emerging Patterns
{If emerging_patterns is non-empty:}
- **{pattern}:** {description}

{If empty: "_No emerging patterns identified._"}

---

## Article Analysis

{Repeat the following block for each article, ordered by severity (Critical first), then by date (newest first)}

---

### [{n}] {title}

| Field | Value |
|---|---|
| **Source** | {feed_title} |
| **Published** | {published} |
| **Severity** | {emoji} {severity} |
| **URL** | [{truncated_url}]({url}) |

**Summary:** {summary}

**Severity Rationale:** {severity_rationale}

**Threat Actors:** {comma-joined list or "_None identified_"}

**TTPs (Tactics, Techniques, and Procedures):**
{If techniques present:}
| ID | Technique | Tactic | Procedure |
|---|---|---|---|
| [{id}](https://attack.mitre.org/techniques/{id}/) | {name} | {tactic} | {procedure or "N/A"} |

{If empty: "_N/A_"}

**IOCs Extracted:**
{If any IOC lists are non-empty:}
- **IPs:** {comma-joined or "_none_"}
- **Domains:** {comma-joined or "_none_"}
- **Hashes:** {comma-joined or "_none_"}
- **CVEs:** {comma-joined or "_none_"}
- **URLs:** {comma-joined or "_none_"}

{If all IOC lists are empty: "_No IOCs extracted._"}

---

## Consolidated IOC Table

{Deduplicated union of all IOCs across all articles}

| IOC Type | Value | Source Articles |
|---|---|---|
| IP | `{ip}` | {article indices} |
| Domain | `{domain}` | {article indices} |
| Hash | `{hash}` | {article indices} |
| CVE | `{cve}` | {article indices} |

{If no IOCs found: "_No IOCs were extracted from this article set._"}

---

## Consolidated TTPs

{Deduplicated techniques across all articles, sorted by tactic then technique ID.
For each technique, collect all unique non-null procedures from every article that mapped it.
If all procedures for a technique are null across all articles, the Procedure column is "N/A".}

| ID | Technique | Tactic | Procedure | Articles |
|---|---|---|---|---|
| [{id}](https://attack.mitre.org/techniques/{id}/) | {name} | {tactic} | {procedure(s) or "N/A"} | {indices} |

{If none: "_No TTPs were mapped across this article set._"}

---

## Report Metadata

| Field | Value |
|---|---|
| **Skill Version** | threat-analysis v1.0 |
| **Feeds Searched** | {feed count} |
| **Articles Retrieved** | {raw count before dedup} |
| **Articles Analyzed** | {final count} |
| **Articles Skipped** | {skipped count (paywall/error)} |
| **Report Generated** | {timestamp} |
```

---

## Severity Emoji Reference

| Severity | Emoji |
|---|---|
| Critical | 🔴 |
| High | 🟠 |
| Medium | 🟡 |
| Low | 🟢 |

---

## Ordering Rules

1. Article Analysis section: sort by severity (Critical → High → Medium → Low), then by published date descending
2. Consolidated IOC table: sort by IOC type, then alphabetically by value
3. Consolidated TTPs: sort by tactic (alphabetically), then by technique ID
