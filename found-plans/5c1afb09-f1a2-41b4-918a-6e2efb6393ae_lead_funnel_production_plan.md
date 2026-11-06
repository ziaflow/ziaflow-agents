# Lead Funnel Production Plan (DRAFT)

**Goal:** every accepted inquiry is traceable from submission to business outcome. Supabase holds the records, Customer.io handles email, and Data combines funnel results with GSC and content performance.

> [!NOTE]
> Draft only. Nothing here activates messaging, changes Customer.io workflows, or deploys code. All schema items are proposals pending review.

## 0. Current-state findings (from repo review)

These ground the first milestone. Verified in code; not yet verified against the live database.

| # | Finding | Where | Consequence |
|---|---|---|---|
| 1 | Supabase insert errors are never checked. supabase-js returns `{ error }` rather than throwing, so the `try/catch` never fires. | [contact.ts L55-88](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/api/contact.ts#L55-L88) | The endpoint returns `200 "Message sent successfully"` even when nothing was saved. |
| 2 | The server client uses `SUPABASE_KEY`, which in `.env`/`.env.local` is the **anon** key. A `SUPABASE_SERVICE_ROLE_KEY` exists but is unused. | [supabase.ts](file:///c:/Users/jerem/astro-wind-zf-test/src/lib/supabase.ts) | Likely the "credential mismatch": RLS can reject anon inserts, and the error is swallowed (finding 1). |
| 3 | Two inserts (`leads`, `contact_submissions`) are unlinked and non-atomic. | contact.ts | A submission can produce a lead without a receipt, or the reverse. There is no shared ID. |
| 4 | There is no idempotency key, so a retry or double-click creates duplicates. | contact.ts | Violates "one submission = one receipt = one lead". |
| 5 | The form posts to Web3Forms by default and only uses `/api/contact` if `SMTP_HOST` is set. Customer.io is triggered client-side. | [Form.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/components/ui/Form.astro) | Persistence is bypassed in the default path. The client-side Customer.io call can't prove delivery. |
| 6 | The Supabase project ref in `.env` (`ruhnueopjedaywiqhpgi`) differs from the one in the image domain list in `astro.config.ts` (`gmldsdtmahtgrbwwowtn`). | [astro.config.ts](file:///c:/Users/jerem/astro-wind-zf-test/astro.config.ts) | Confirm which project is production before any migration. |
| 7 | The SMTP notification HTML interpolates user input unescaped. | contact.ts L119-129 | HTML injection risk in internal email. Fix during the rebuild. |
| 8 | Live keys, including the service role key, are in local `.env` files. | `.env`, `.env.local` | Confirm they are git-ignored and never in client bundles. Rotate if ever committed. |

> [!WARNING]
> Until findings 1-2 are fixed, treat historical form "successes" as unverified. That matches the plan's rule to exclude unverified legacy leads.

## 1. Release the funnel in stages

| Stage | Work | Required evidence |
|---|---|---|
| **1. Repair persistence** | Use the server-only service role key for intake. Check every `{ error }`. Create a submission receipt first, then the linked lead. Return success only after the receipt is persisted. | One submission creates one receipt and one linked lead. |
| **2. Connect Customer.io** | Replace Web3Forms with server intake at `/api/contact`. After persistence, send the acknowledgment and the internal notification. | Correlated database record, provider delivery ID, and verified delivery status. |
| **3. Verify reliability** | Test duplicate retries, simultaneous submissions, invalid input, provider failure, and consent. | Retries create no duplicate leads or emails. Failures remain visible. |
| **4. Verify automation** | Confirm one event contract, owner assignment, next action, and booking/reply/unsubscribe exits. | An internal test follows the expected path and exits correctly. |
| **5. Release production** | Deploy the tested commit. Run a marked production test. Monitor closely for 48 hours. | Receipt, notifications, attribution, and test exclusion verified. |

**Rules**
- Acknowledgment is separate from marketing consent.
- Nurture enrollment requires recorded opt-in.
- Do not enroll historical leads automatically.
- Persistence must complete before any email is attempted. An email failure never un-saves a lead.

### Intake sequence (target design)

```mermaid
sequenceDiagram
  participant B as Browser
  participant API as /api/contact (server)
  participant DB as Supabase
  participant CIO as Customer.io
  B->>API: POST form + client idempotency key
  API->>API: Validate, escape, set server test flag
  API->>DB: Upsert receipt (dedup key) + linked lead
  DB-->>API: submission_id, lead_id
  API->>DB: Append lead_funnel_events (persisted)
  API-->>B: 200 with receipt ID
  API->>CIO: Acknowledgment + internal notification
  CIO-->>API: Provider delivery ID (accepted)
  CIO-->>DB: Webhook, deduped into email_delivery_events
```

## 2. Record independent statuses

A lead's business stage stays separate from email and technical delivery status.

| Record | Proposed statuses |
|---|---|
| Submission | `received`, `validated`, `persisted`, `rejected` |
| Lead | `new`, `contacted`, `qualified`, `booked`, `proposal_sent`, `won`, `lost`, `disqualified` |
| Follow-up | `pending`, `scheduled`, `completed`, `overdue`, `stopped` |
| Email | `pending`, `accepted`, `delivered`, `failed`, `bounced`, `suppressed` |
| Consent | `not_given`, `opted_in`, `withdrawn` |

> [!IMPORTANT]
> "Accepted" by Customer.io never means "delivered". An automatic acknowledgment never counts as a human response.

**Append-only transition event fields**
- Unique event ID, submission ID, lead ID, deduplication key.
- Event time, received time, source system, schema version.
- Previous/new status, reason, owner, next-action due time.
- Provider event/delivery ID when applicable.
- Server-controlled test flag and consent evidence.

**Privacy:** personal information stays in restricted operational tables. Reporting views and findings use identifiers and aggregates only.

## 3. Reporting foundation in Supabase (proposed, subject to schema review)

| Dataset | Purpose |
|---|---|
| `lead_funnel_events` | Preserve status changes and their evidence. |
| `lead_follow_up_tasks` | Record ownership, deadlines, completion, and escalation. |
| `email_delivery_events` | Deduplicate Customer.io webhook events and track delivery outcomes. |
| `content_change_log` | Record page URL, content ID, target intent, publication date, and change version. |
| Privacy-safe reporting views | Calculate consistent funnel and operational metrics. |

- Keep using `website_lead_observations` and `website_confirmed_leads_daily` for accepted inquiries. Exclude tests and unverified legacy leads.
- Store timestamps in UTC. Group business reporting by **America/Phoenix**. Preserve each source's native reporting dates and timezone.
- RLS on for all new tables. Writes through the service role only. Reporting views expose no PII.

## 4. Define the metrics once

| KPI | Definition |
|---|---|
| Qualified inquiries | Distinct verified leads that first reach `qualified`. |
| Inquiry-to-booking rate | Leads booked from an inquiry cohort ÷ accepted inquiries in that cohort. |
| Won revenue | Verified won value. Collected payments are reported separately. |

**Diagnostics**
- Accepted inquiries by landing page and source.
- Time to first human response, and % within the agreed response window.
- Leads without an owner or next action. Overdue follow-ups.
- Email delivery, bounce, suppression, and unsubscribe rates.
- Submission failures and duplicate prevention.
- GSC clicks, impressions, CTR, and average position by page/query.

Show **unknown** when a source or denominator is missing. Session conversion rate stays unknown until GA4 reporting is connected and verified. Establish a baseline before setting growth targets.

## 5. Consistent reporting windows

| View | Rule | Main decision |
|---|---|---|
| Daily | Previous complete Phoenix day. Today shown separately as partial. | Fix failed capture, delivery, or overdue follow-up. |
| Weekly | Monday-Sunday, vs the prior complete week. | Identify funnel bottlenecks and content priorities. |
| Monthly | Calendar month, vs the prior month. | Review qualified demand, bookings, and revenue. |
| Rolling 90 days | Latest 90 complete days vs the preceding 90. | Evaluate positioning, channel quality, content contribution. |
| All time | Since the verified tracking start date. | Cumulative outcomes and long-term cohorts. |

Every report shows exact dates, source freshness, coverage gaps, and metric definitions. Keep **events occurring during a period** separate from **outcomes of leads acquired during that period**. Recent cohorts need time to mature.

## 6. Connect search and content to the funnel

Source: `sc-domain:ziaflow.com` via GSC SEO & Content Planner. Range **Sep 26 - Oct 23, 2026**, compared with **Aug 29 - Sep 25**.

| Priority | Verified evidence | Proposed action |
|---|---|---|
| Homepage | 196 impressions, 3 clicks, 1.53% CTR | Review title/description. Align the CTA with the Lead Capture & Follow-Up Sprint. |
| Arizona automation article | 142 impressions, 0 clicks, avg position 19.15 | Refresh with a concrete inquiry-to-booking workflow and relevant internal links. |
| About page | 128 impressions, 1 click, 0.78% CTR | Improve snippet clarity. Connect relevant proof to the main offer. |
| Supporting content | "business automation for local service pros": 16 impressions at position 61.44 | Small-sample hypothesis. Strengthen existing coverage before creating a new page. |

**Guardrails**
- Don't auto-consolidate branded results. Several pages appearing for "ziaflow" can be legitimate.
- The tool's estimated CTR is a diagnostic benchmark, not a promised result.
- For every content change, record URL, target intent, change date, CTA, and version in `content_change_log`.
- Review GSC performance after 28 days and qualified-inquiry contribution over 90 days.
- GSC queries can't be joined to individual leads. Attribution stays page-level and states that limitation.
- GSC has about a 3-day delay and returns top rows. Store period snapshots. Don't sum overlapping ranges or invent daily data from totals.
- Trial access ends **Oct 26, 11:09 p.m. Phoenix time**. Record any later access restriction.

## First implementation milestone

Repair persistence, deploy a preview, and pass one complete internal submission plus a duplicate retry, with database and delivered-email evidence. This gates the production launch and trustworthy daily reporting.

**Milestone checklist**
- [ ] Confirm the production Supabase project ref (finding 6).
- [ ] Inspect the live `leads` / `contact_submissions` schema and RLS policies.
- [ ] Switch intake to a server-only service role client. Check every `{ error }`.
- [ ] Add a submission receipt ID, a dedup key, and a lead link.
- [ ] Return success only after persistence. Return a visible error otherwise.
- [ ] Route the form to `/api/contact`. Remove the Web3Forms default.
- [ ] Preview deploy. Submit once, retry the same key, and confirm one receipt, one lead, and one email.
- [ ] Record delivery evidence (provider ID and delivered status).

## Open decisions

1. Which Supabase project is production: `ruhnueopjedaywiqhpgi` or `gmldsdtmahtgrbwwowtn`?
2. Is Customer.io's transactional API (server-sent) or its track API/event trigger the intended acknowledgment path?
3. What is the agreed response window for "time to first human response"?
4. Who is the default lead owner, and where do owners come from?
5. Should the existing `leads` table be extended or replaced by new linked tables?
