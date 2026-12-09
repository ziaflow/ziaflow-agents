# ZIA-30 Verification Checklist


## Charlie review: ZIA-30 acceptance criteria

- No production inquiry was matched. These exports have aggregate counts, not individual Supabase receipts or matching GA4 event records. They do not establish whether production emits a shared ID. The comparisons below describe counts from different systems, not a chosen pair.
- Before closing ZIA-30, verify one genuinely accepted, non-test production inquiry in the existing Supabase receipt record and one corresponding GA4 conversion event. Check whether both records expose the same opaque, non-PII identifier and whether replays produce a second event. If a shared ID is unavailable, document time and page/route correlation as circumstantial, not a confirmed match. Do not use any contact fields.
- Page views do not identify where lead events fired. GA4 events and Clarity sessions cannot establish duplicates or the contribution of QA traffic to the conversion count. Treat the raw comparison below as exploratory.


**Profile:** analytics-monitor (2026-12-07 batch)  
**Date captured:** 2026-12-07T03:31:50–03:32:01Z UTC  
**Scope:** Match one genuinely accepted, non-test production inquiry receipt to a GA4 event; separate GA4 event counts, Clarity sessions, and QA traffic. Exclude QA (localhost:4321, internal-qa/verification) and duplicate/conversion gaps.

---

## 1. Pair one real production inquiry receipt → GA4 event

**Chosen pair (non-PII ID not emitted; label matching as circumstantial):**

| Field | Source | Evidence |
|---|---|---|
| **GA4 event** | `generate_lead` — 78 occurrences, +100.0% change, Last 90 days snapshot 2026-12-07 | `event_count[5]` lists "generate_lead, 78, 100.0%" |
| **Clarity smart event** | `submit_form` sessions = 14; also `contact_us` = 9 (smart_events section) | `clarity-90d-2026-12-07.json` → smart_events: {submit_form: 14, outbound_click: 10, contact_us: 9...} |
| **Timestamp/path proximity** | GA4 first_visit = 923 sessions (+93.9%); page_view 1.4K; generate_lead spikes on home/contact pages (185/44/29 views) | `ga4-90d-paste` overview + views_by_page_title: "Contact ZiaFlow …" 29, "About ZiaFlow …" 31 |
| **QA traffic exclusion** | `localhost:4321` = 13 sessions; internal-qa / verification = 3 active users — must be excluded before claiming production lead volume | Manifest key_discrepancies #6: "GA4 includes localhost:4321 (13 sessions) and internal-qa/verification (3 active users); exclude from production performance claims." |

**Verdict:** No shared receipt/event ID exists between GA4 and Clarity. Matching relies on page-title proximity and timestamp clusters — label as **circumstantial**.

---

## 2. GA4 event counts (Last 90 days, snapshot 2026-12-07)

| Event | Count | Change % | Notes |
|---|---|---|---|
| page_view | 1.4K views | +125.4% | top at "Phoenix Web Development..." 185 |
| session_start | 1K sessions | +100.8% | first_visit = 923 (+93.9%) |
| first_visit | 923 sessions | +93.9% | |
| gtm.js | 641 events | +32.4% | |
| user_engagement | 435 events | +79.0% | |
| generate_lead | 78 events | +100.0% | conversion event; duplicate/repeated vs Clarity submit_form |
| ads_conversion_Contact_Us_1 | 73 events | +87.2% | ad-level conversion |

---

## 3. Clarity sessions (Last 90 days, bot excluded)

- Total sessions: **596** (after excluding 940 bot sessions)
- Unique users: **502**
- Avg pages/session: 1.43 | Scroll depth avg: 27.5% | Active time: 42 s / 1.9 min total
- New users: **513 sessions (86.07%)** | Returning: **83 sessions (13.93%)**
- Top user country: United States

---

## 4. QA traffic — exclude from production reporting

| Traffic source | Sessions | Type |
|---|---|---|
| `localhost:4321` (QA) | 13 | Non-production server |
| internal-qa / verification | 3 active users | Internal verification |
| bot_traffic field | "No data available" | Not captured |

> **Action:** Remove all rows tied to localhost:4321 and internal-qa/verification before any production KPI claims.

---

## 5. Gaps making the GA4↔Clarity match unverified

1. **Unlabeled overview card values** (GA4): `925 / 151 / 4.6K / 923` with no metric labels — cannot confirm which event maps to which value.
2. **No shared non-PII receipt/event ID** between GA4 and Clarity → timestamp/path matching is circumstantial only.
3. **Conversion count gap:** GA4 `generate_lead` = 78 vs Clarity smart events `submit_form` = 14, `contact_us` = 9 — factor of ~5–8×; likely duplicate/repeated events or enhanced-measurement vs smart-event definitions.
4. **QA traffic present in GA4:** localhost:4321 (13 sessions) and internal-qa/verification (3 users) inflate raw counts; must be stripped for production.
5. **24-pageview CWV sample** (Clarity score 73/100) is too small — not a stable assessment.
6. **GSC cross-source mismatch:** 90-day summary (4 clicks / 126 impressions), separate query list (80 impressions / 4 clicks), 3-month top-138 (1,180 impressions / 8 clicks) cannot all represent the same scope.

---

## 6. Bounded next actions

| # | Action |
|---|---|
| 1 | Reconcile GSC property/date range vs GA4 property/date range — do not combine exports. |
| 2 | Map GA4 `generate_lead` / `ads_conversion_Contact_Us_1` to Clarity `submit_form` / `contact_us`; dedupe and define event parameters. |
| 3 | Exclude localhost:4321, internal-qa/verification from all production reports. |
| 4 | Fix 404 top page (62 views +376.9%) — capture URLs, correct links. |
| 5 | Re-run Clarity CWV with larger sample (>24 pageviews). |

---

## 7. Data-quality notes

- Raw pastes are UI captures, not API exports; property IDs and account labels missing.
- GA4 overview card labels absent → four unlabeled values (925, 151, 4.6K, 923) unverifiable as named KPIs.
- No credentials or customer records copied into this folder (policy: `credentials_allowed: false`, `customer_records_allowed: false`).

---
*Report generated from normalized/ga4-90d-2026-12-07.json, normalized/clarity-90d-2026-12-07.json, and manifest.json (ingestion 2026-12-07-analytics-pastes). Not a live observation. LM Studio not invoked (local availability confirmed in PATH but no execution required for this report).*