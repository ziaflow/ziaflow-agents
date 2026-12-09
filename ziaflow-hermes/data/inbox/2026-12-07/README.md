# 2026-12-07 analytics pastes — ingestion manifest

This folder is the durable archive for four analytics pages pasted on 2026-12-07 between 03:31:50 and 03:32:01 UTC.

## What is here

- `raw/` — the four composer-paste files, copied byte-for-byte. These are the provenance record; do not edit them.
- `normalized/` — machine-readable extracts derived from the raw pastes. Do not edit by hand; re-derive from `raw/` if a correction is needed.
- `manifest.json` — checksums, capture times, row counts, and the known discrepancies.
- `analysis/` — bounded findings written by the seo-bot / analytics-monitor / web-engineer profiles.

## Files and scope

| Key | Paste file | Capture (UTC) | What it is |
|---|---|---|---|
| `clarity_dashboard` | `pasted_content_2026-12-07_03-31-50-565_2120e5.txt` | 03:31:50 | Microsoft Clarity dashboard, Last 90 days: sessions, users, insights, smart events, referrers, browsers, performance sample, top pages, JS errors. |
| `gsc_search_performance` | `pasted_content_2026-12-07_03-31-54-297_5f7163.txt` | 03:31:54 | Search Performance, Sept 7–Dec 5, 2026: daily clicks/impressions/CTR, plus a 52-row query list. |
| `gsc_performance_3mo` | `pasted_content_2026-12-07_03-31-57-586_c6785d.txt` | 03:31:57 | Google Search Console, ziaflow.com, Sept 5–Dec 4, 2026: top 138 queries. |
| `ga4_default_property` | `pasted_content_2026-12-07_03-32-01-848_8358a9.txt` | 03:32:01 | GA4 default property, Last 90 days: overview card, countries, page titles, events, channels, manual sources, source/medium. |

## Read me first — discrepancies that matter

1. **GSC 90-day summary vs 52-row query list.** The page summary is 4 clicks / 126 impressions / 3.17% CTR. The 52-row list sums to 80 impressions / 4 clicks. The list accounts for all clicks but only 80 of 126 impressions, so it is either a filtered/sub-period list or the summary and table are not from the same scope. The normalized JSON records this explicitly.
2. **90-day vs 3-month GSC export.** The 52-row list sums to 4 clicks / 80 impressions. The 3-month top-138 list sums to 8 clicks / 1,180 impressions. They are materially different; do not combine or assume they are the same property/filter. The 3-month list is a top-N list, not a complete property total.
3. **GA4 vs Clarity conversion events.** GA4: `generate_lead` 78, `ads_conversion_Contact_Us_1` 73. Clarity: `submit_form` 14 sessions, `contact_us` 9 sessions. These are different event/session definitions and providers; do not sum or equate them.
4. **Clarity performance is a 24-pageview sample.** Score 73/100, LCP 19s, INP 310ms, CLS 0.01. The LCP result is directionally alarming but based on a tiny sample; treat it as a hypothesis, not a stable Core Web Vitals conclusion.
5. **GA4 includes non-production traffic.** `localhost:4321` = 13 sessions; `internal-qa / verification` = 3 active users. Exclude from production claims.
6. **GA4 overview card labels are missing.** The paste shows 925 / 151 / 4.6K / 923 with percentages, but not which metric is which. Do not infer labels from position.

## Normalized outputs

- `clarity-90d-2026-12-07.json` — Clarity dashboard metrics and lists.
- `gsc-daily-2026-09-07_2026-12-05.csv` — the 90-day daily table (date, clicks, impressions, CTR).
- `gsc-summary-2026-09-07_2026-12-05.json` — totals, monthly rollups, top days, data-quality notes.
- `gsc-top-queries-2026-09-07_2026-12-05.json` — the 52-row query list with inferred column order.
- `gsc-top-queries-2026-09-05_2026-12-04.json` — the 138-row 3-month query list.
- `ga4-90d-2026-12-07.json` — GA4 cards, page views, events, channels, manual sources, source/medium, countries.

## Provenance and limits

- The raw pastes are UI screenshots/transcripts, not API exports. Filters, property IDs, and account labels that were not visible are recorded as `null` or noted.
- Supplied evidence is not a fresh live observation. Re-check live dashboards before making production changes.
- No credentials, customer records, or production data were copied into this folder. If a future paste contains credentials, stop and keep it out of this repository.
