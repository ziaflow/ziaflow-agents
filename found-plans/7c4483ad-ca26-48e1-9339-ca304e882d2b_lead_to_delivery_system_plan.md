# ZiaFlow Supervised Lead-to-Delivery System Plan

**Vision:** A closed-loop, supervised operating system that guides every prospect from first inquiry to collected revenue, verified delivery, client retention, and automated case study evidence.

---

## 1. System Boundaries & Ownership Model

Every platform has exactly one primary domain. No duplicate ledgers; no long-running processes blocking Astro edge pages.

| System | Role & Single Responsibility | Boundary & Hard Rule |
| :--- | :--- | :--- |
| **Astro 5 + Vercel** | Public website, fast edge routing, authenticated founder admin UI (`/admin/*`), API endpoints. | **Rule:** Request endpoints return in `<500ms`. Never run background jobs or multi-step integrations inside web handlers. |
| **Sanity Studio** | Ground-truth company profile, service definitions, claims register, blog posts, and editorial review. | **Rule:** Public Content Lake is **not** a lead database. Only store pre-approved public or editorial records. |
| **Supabase** | Transactional database: Contacts, companies, inquiries, opportunities, communication logs, approvals, audit events. | **Rule:** Stores operational state and provider references (`resend_id`, `cio_id`), never duplicating third-party databases. |
| **Resend** | Fast transactional acknowledgment emails and delivery events. | **Rule:** Only sends immediate intake receipts and founder notification alerts. Does not manage marketing nurture sequences. |
| **Customer.io** | Permission-aware nurture journeys, lifecycle campaigns, and re-engagement. | **Rule:** Consumes downstream business events; does not dictate deal win/loss status. |
| **Superhuman Docs / Coda** | Founder operational cockpit, proposal scratchpad, onboarding checklists, and client review boards. | **Rule:** Used for human-in-the-loop collaboration; syncs key milestone records to Supabase. |
| **Stripe / Accounting** | Invoices, payment collection, subscriptions, refunds, tax receipts. | **Rule:** Supabase only reflects paid/unpaid status. Stripe is the billing source of truth. |

---

## 2. Decoupled State Model (Five Independent Dimensions)

A single `status` column creates blind spots. Ziaflow will track five independent operational dimensions in Supabase:

```
┌────────────────────────────────────────────────────────────────────────┐
│                      5-DIMENSIONAL STATE MODEL                         │
├─────────────────┬─────────────────┬──────────────────┬─────────────────┤
│ 1. Opportunity  │ 2. Comms Queue  │ 3. Project/Work  │ 4. Commercial   │
├─────────────────┼─────────────────┼──────────────────┼─────────────────┤
│ • new           │ • ack_sent      │ • onboarding     │ • unbilled      │
│ • qualifying    │ • draft_ready   │ • in_progress    │ • invoiced      │
│ • discovery     │ • human_review  │ • blocked        │ • partial_paid  │
│ • proposal_sent │ • approved      │ • in_qa          │ • paid_in_full  │
│ • won / lost    │ • customer_repl │ • client_accepted│ • refunded      │
└─────────────────┴─────────────────┴──────────────────┴─────────────────┘
  5. Messaging Eligibility: [ eligible | opted_out | suppressed | unverified ]
```

---

## 3. The 4-Pass Implementation Roadmap

### Pass 1: Commercial Foundations & System Schema (Current Focus)
* **Goal:** Define what clients buy, eliminate schema drift, and build the relational backbone.
1. **Commercial Definitions in Sanity:**
   * Package 3 distinct flagship offers with deliverables, explicit exclusions, and pricing models:
     * *Offer A:* Website & Conversion Infrastructure (Astro + Core Web Vitals).
     * *Offer B:* Lead Intake & Workflow Automation (Forms + Supabase + CRM).
     * *Offer C:* Ongoing Maintenance, Optimization & Search Visibility.
2. **Supabase Schema Migration:**
   * Create `inquiries`, `opportunities`, `communications_log`, and `operational_events` tables.
   * Enable Row Level Security (RLS) with explicit service-role and admin role access.
3. **Hard Start Gate Template:**
   * Define the pre-work checklist: Signed SOW + Initial Deposit + Account Access + Reserved Delivery Window.

---

### Pass 2: Reliable, Queue-Driven Intake Loop
* **Goal:** Zero lost leads, zero unhandled errors, and pre-approved human review gates.
1. **Durable Ingestion:**
   * Update [src/pages/api/contact.ts](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/api/contact.ts) to write to `inquiries`, generate an `inquiry.accepted` event, and return `200 OK` in `<250ms`.
2. **Deterministic Acknowledgment:**
   * Use Resend with explicit 24-hour idempotency keys for customer receipt and founder alerts.
3. **Founder Qualification Action:**
   * AI parses intake $\rightarrow$ generates a draft summary with fit score and proposed response $\rightarrow$ surfaces to `/admin/communications` with **[Approve & Send]** or **[Decline]** buttons.
   * **Rule:** No custom outbound email leaves without founder sign-off.

---

### Pass 3: Client Onboarding & Delivery Control
* **Goal:** Predictable execution, scope defense, and client milestone sign-off.
1. **Standardized Onboarding:**
   * Trigger onboarding template in Superhuman Docs or linear task board upon payment confirmation webhook.
2. **Milestone Acceptance Engine:**
   * Deliver projects against testable acceptance criteria rather than open-ended hours.
3. **Change Control Protocol:**
   * Formalize out-of-scope requests: Scope Clarification (Free) vs. Change Order (Priced & Scheduled).

---

### Pass 4: Retention, Evidence & Automated Growth Loop
* **Goal:** Turn delivery into recurring cashflow and organic search authority.
1. **Measured Outcomes Gate:**
   * Measure performance 30 days post-launch against discovery baselines (Lighthouse score, form conversions, GSC impressions).
2. **Sanity Claims & Evidence Register:**
   * Successful metrics convert automatically into verified records in Sanity's `claim` and `contentBrief` schemas (with client permission).
3. **Renewal Trigger:**
   * Customer.io automated 60-day check-in triggers recurring maintenance offer.

---

## 4. Agent Authority Matrix

| Tier | Autonomy Level | Permitted Operations |
| :--- | :--- | :--- |
| **Tier 1: Fully Automated** | Executes automatically within rules. | • Accept inquiry & persist to Supabase.<br>• Dispatch standard receipt email via Resend.<br>• Record tracking events in Customer.io.<br>• Run scheduled broken link and health checks. |
| **Tier 2: Draft & Recommend** | Generates drafts; awaits human decision. | • Qualify leads against offer criteria.<br>• Draft custom proposal or SOW.<br>• Draft response emails for founder queue.<br>• Generate blog post drafts in Sanity with status `ready_for_human_review`. |
| **Tier 3: Explicit Human Approval** | Blocked until founder action. | • Sending custom outbound pricing or promises.<br>• Marking an opportunity as Won/Lost.<br>• Deploying changes to production.<br>• Publishing live articles to Sanity Content Lake.<br>• Scope changes, refunds, or contract sign-offs. |

---

## 5. Founder Daily Operating Rhythm (15 Minutes)

Instead of checking 6 different platform tabs constantly:
1. **Morning Exception Queue (`/admin/communications`):**
   * Review new inquiries (Goal: `<4hr` qualification).
   * Approve or edit drafted agent responses.
   * Check for any failed background jobs or webhook delivery warnings.
2. **Weekly Commercial & Capacity Check:**
   * Review active proposals vs. committed delivery capacity.
   * Verify milestone sign-offs and pending invoice collection.
