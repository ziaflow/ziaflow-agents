<img src="https://r2cdn.perplexity.ai/pplx-full-logo-primary-dark%402x.png" style="height:64px;margin-right:32px"/>

# Review this plan

# ZiaFlow’s AI-assisted business operating plan

## 1. Outcome and tool responsibilities

Build a founder-led operation where AI prepares work, monitors performance, and maintains continuity across sales and delivery. Jeremy approves client communications, publishing, production releases, pricing, and spending.

Start with ZiaFlow, then extend the proven process to one client. Allow **10+ setup hours weekly**, preserve partner-program subscriptions, and keep **total out-of-pocket software costs below \$100/month**.


| Tool | Assigned responsibility |
| :-- | :-- |
| **Superhuman Docs** | Internal business hub and separate client hubs: briefs, summaries, reports, approvals, and linked files. |
| **Linear** | Internal execution queue: priorities, requirements, dependencies, decisions, and completion evidence. |
| **Orca** | Engineering workspace: isolated worktrees, agent sessions, implementation, and review. Its CLI supports these workflows. [Orca documentation](https://www.onorca.dev/docs/cli/overview) |
| **Hermes** | Recurring operations assistant: morning briefs, overdue-work checks, reporting preparation, and workflow handoffs. It supports scheduling, persistent memory, and reusable skills. [Hermes repository](https://github.com/NousResearch/hermes-agent) |
| **Atomic Agent** | Routine local work: document extraction, CSV preparation, classification, and meeting-note summaries. Use local inference initially; assess accuracy before expanding responsibility. [Atomic Agent repository](https://github.com/AtomicBot-ai/atomic-agent) |
| **Google Antigravity** | Scoped research, implementation, and browser verification, returning reviewable evidence. [Antigravity overview](https://www.antigravity.google/docs/ide/overview/) |
| **Customer.io** | Lead lifecycle messaging, reviewed client updates, delivery reporting, and partner-program demonstrations. |
| **ClickUp** | Optional client progress view and existing project-data source. Linear remains authoritative for internal tasks. |
| **GitHub, existing database, hosting, and file storage** | Code history, operational records, deployments, and source files. Reuse current infrastructure. |

**Coordination rule:** Hermes prepares and routes work against Linear; Orca manages engineering execution. Atomic and Antigravity receive bounded assignments. Only one agent owns an issue at a time.

The local repository already contains intake, Customer.io, communications logging, and scheduled monitoring code. These are starting points requiring verification—not evidence that every integration works in production.

## 2. Two versions of the business hub

### Internal: ZiaFlow Operations

Create one private Superhuman Docs hub containing:

- **Today:** priorities, outstanding approvals, unanswered inquiries, overdue commitments, and failed integrations.
- **Sales:** opportunity summaries, qualification, next action, proposals, and confirmed bookings.
- **Delivery:** Linear project links, scope, milestones, dependencies, previews, and release evidence.
- **Client records:** private notes, communications history, delivery costs, and risks.
- **Business administration:** invoice-status links, renewal dates, recurring expenses, and follow-up drafts.
- **Partner programs:** benefits, expiration dates, training requirements, demonstration projects, and evidence of genuine platform use.

Keep operational records in their existing systems. Docs presents summaries and links rather than creating another competing database.

### Client: one separate private hub per client

Use a consistent client template:


| Client section | Contents |
| :-- | :-- |
| Summary | Completed work, results, next steps, decisions needed, and reporting period |
| Project progress | Milestones, approved scope, target dates, previews, and acceptance status |
| Website and marketing | Traffic, search performance, campaign activity, and confirmed conversions |
| Leads and communications | Website submissions, qualified leads, bookings, and available call information |
| Documents and files | Approved briefs, deliverables, reports, emails, and CSV downloads |
| Commercial information | Approved scope changes, invoice links, payment status, and renewal dates |

Use **Google Drive by default** and retain Dropbox where a client already uses it. Link files instead of maintaining duplicate copies.

Keep internal and client information in **separate documents and storage locations**. Hidden pages are not an access-control mechanism in Superhuman Docs. [Docs guidance](https://help.superhuman.com/hc/en-us/articles/46210336847373-Hide-pages-in-your-doc)

Use ClickUp only where it improves the client experience or supplies existing data. Mirror approved milestones with links to Linear; capture client requests for internal triage. Do not maintain two editable versions of the same backlog. ClickUp dashboard access depends on workspace membership and underlying permissions. [ClickUp sharing documentation](https://help.clickup.com/hc/en-us/articles/6312198211863-Share-Dashboards)

**Weekly reporting:** generate an internal report and a separate client-safe version, including a summary, shared document, email draft, and CSV. Jeremy approves the exact client version before automated delivery through Customer.io. Changed content or recipients require fresh approval.

## 3. Linear implementation roadmap

Use the existing **ZiaFlow team (`ZIA`)**. Its Projects page currently shows no projects. Create these four projects without depending on paid initiative features.

All issues belong to Jeremy initially; identify the executing agent in the issue description. Use:

**Backlog → Todo → In Progress → In Review → Done**

Add `approval-needed`, `blocked`, `operations`, `delivery`, `client-reporting`, and `growth` labels. Limit active engineering implementation to one issue, with one independent research/reporting task alongside it.

Every issue includes outcome, permitted data, scope, acceptance criteria, evidence links, and next action. `Done` requires verification.


| Project and timing | Initial issues | Completion gate |
| :-- | :-- | :-- |
| **1. Reliable operating foundation — weeks 1–2** | Inventory subscriptions and partner entitlements; document data ownership and access; reconcile intake paths and Customer.io identities/events; create Linear templates; establish baselines | A test inquiry produces one durable record and one follow-up task; actual monthly costs are documented |
| **2. Supervised AI delivery — weeks 3–4** | Configure Hermes briefing and exception checks; define Orca task handoffs; benchmark Atomic extraction; establish Antigravity verification; implement approval and execution records | One ZiaFlow improvement completes requirements → implementation → preview → approval → release → verification |
| **3. Internal and client reporting — weeks 5–6** | Build both Docs templates; connect verified metrics; produce email/CSV exports; add approved ClickUp milestone view; test access isolation | Internal and client reports reconcile; private notes never appear in client outputs; one approved update sends once |
| **4. Acquisition and repeatable service delivery — weeks 7–12** | Implement reviewed nurture; create discovery/proposal templates; improve existing conversion paths; publish a verified demonstration; pilot one client; document portal requirements | One client can use the repeatable workflow, with measured delivery effort and a documented exception process |

Project 1 blocks production automation. Project 3 depends on verified source data from Project 1. Begin acquisition research earlier, but activate external workflows only after their review and reporting controls pass.

### Operating routines

- **Morning:** Hermes prepares priorities, follow-ups, approvals, and exceptions. Jeremy chooses the day’s outcome.
- **During delivery:** agents attach work and evidence to the Linear issue. Code changes use an Orca worktree, GitHub PR, and deployment preview.
- **End of day:** summarize progress and record the next action.
- **Weekly:** prepare client reports, review costs and pipeline, and select the next improvement.

Retain existing deterministic scheduled ingestion jobs. Hermes consumes their results rather than scheduling duplicate collectors. Local agents work while the workstation is available; show missed runs and stale data explicitly.

## 4. Data, messaging, and growth workflows

**Inquiry to appointment**

Confirmed submission → durable lead record → Linear follow-up task → qualification draft → Jeremy review → Customer.io message → confirmed reply or booking → updated record.

Reconcile the existing browser, server, and database-triggered Customer.io paths before activation. Use stable lead and submission identifiers so retries cannot create duplicate tasks or messages.

Prepare an initial response and follow-up drafts for days 2 and 7. Require approval for every send and recheck reply, booking, suppression, and consent status immediately beforehand. Customer.io supports messages queued as drafts. [Customer.io documentation](https://docs.customer.io/journeys/messages-not-sending/)

**Delivery to client update**

Approved work → Orca execution → checks and preview → human release approval → verified result → client-safe summary → reviewed weekly email.

Store each report with client, reporting period, source timestamps, version, approval, and delivery status. Store each execution with its issue, agent, inputs, result, and evidence.

**Metrics**

Report website submissions, qualified leads, confirmed bookings, delivered work, overdue approvals, owner hours, and software spend. Add marketing and call metrics only where a source exists.

- Distinguish a phone click from a call and a booking click from an appointment.
- Mark unavailable information as **not connected**, never zero.
- Show attribution limits and stale data.
- Keep identifiable lead details out of general analytics exports.
- Link existing invoices initially; do not build billing or payment processing into the first release.

**Client acquisition**

Keep ZiaFlow’s existing Arizona website, software, and automation positioning. Start with three repeatable offers: website/conversion improvement, lead intake and follow-up automation, and ongoing reporting/improvement.

Each week, prepare one evidence-backed service-page improvement, one useful article or demonstration draft, and follow-ups for actual opportunities. Publish only after review. Turn ZiaFlow’s own implementation into a documented demonstration; request client permission before using client results.

Prioritize Customer.io and Superhuman partner training, reusable implementations, and permissioned case studies. Both vendors have partner programs; record ZiaFlow’s actual requirements rather than assuming advancement criteria. [Customer.io partners](https://customer.io/partners), [Superhuman partners](https://superhuman.com/partners)

## 5. Budget, acceptance, and future portal

**Budget controls**

Inventory current bills, credits, renewals, and partner-covered access first. Preserve current subscriptions; do not automatically cancel or upgrade anything.

Target \*\*\$90/month committed and metered spend**, leaving a buffer below \$100. Set provider-side limits where supported and pause optional paid execution before exhausting the remaining allowance.

Customer.io’s published paid entry plan starts at \$100/month, so using it within this budget depends on confirmed partner coverage. Superhuman Docs MCP writes require paid access; confirm the partner entitlement. [Customer.io pricing](https://customer.io/pricing), [Docs MCP access](https://superhuman.com/docs/features/docs-mcp)

If entitlements do not cover the required features, retain the subscription and prepare drafts/exports manually rather than activating additional charges. If existing unavoidable bills already exceed the cap, report the conflict before committing new spending.

**Acceptance tests**

- Duplicate submissions and replayed jobs create one lead, task, and approved send.
- Provider failures preserve inquiries and produce actionable exceptions.
- Unapproved, edited, suppressed, or stale messages cannot send.
- Client A cannot access Client B’s records or internal notes.
- Docs, email, and CSV totals reconcile for the same reporting period.
- Sleeping workstations, missing sources, and failed jobs show clear freshness status.
- Website changes pass relevant checks and preview review before release.
- AI extraction is assessed against 20 representative, redacted documents; failed cases remain manual.

Establish a one-week baseline. By day 60, target a **30% reduction in recurring administration/reporting time**, complete milestone visibility, and zero unapproved external sends. Track qualified appointments and sales without promising growth from insufficient data.

**Future portal**

After the client pilot proves the data and workflows, move the same client-safe records into an authenticated portal using the existing web stack. Include analytics, project status, documents, communications, and invoice links. Provide a separately authorized internal workspace for notes, costs, and communications; enforce separation server-side.

**Assumptions:** Atomic Agent means AtomicBot-ai’s project, confirmed by the local checkout. Live Customer.io, Superhuman Docs, and ClickUp account contents and partner entitlements remain unverified. This plan creates no account changes, projects, campaigns, or subscriptions.

This is a strong operating plan. I would **approve** the direction and authorize the foundation work, but keep production messaging and client-facing automation gated until a few implementation details are explicit.

The biggest remaining risk is not the tool selection. It is spending your limited founder time integrating the operating system instead of using it to deliver work and win business.

## What the plan gets right

Keep these decisions:

- One authoritative internal task queue in Linear, rather than synchronized, independently editable backlogs.
- Docs as a presentation and collaboration layer—not another operational database.
- Separate internal and client documents, with client-safe reporting generated deliberately.
- Human approval for communications, production changes, pricing, publishing, and spending.
- Deterministic ingestion jobs retained, with Hermes interpreting their results.
- One ZiaFlow workflow proven before extending it to one client.
- A future portal deferred until actual client usage establishes requirements.

The three proposed offers also fit ZiaFlow’s documented service mix: website development, workflow and marketing automation, and analytics/reporting. This packages existing capabilities rather than introducing a disconnected business model.[^1_1][^1_2]

## Changes I would require before activation

### 1. Replace the open-ended setup commitment with a time budget

“10+ setup hours weekly” provides a minimum, but no ceiling. Over 12 weeks, that is at least 120 founder hours before counting normal delivery and sales.

My recommended replacement:

> Allocate approximately 10 setup hours per week initially. Any increase requires an explicit tradeoff against client delivery and sales. Review setup effort and realized savings every two weeks; defer integrations that do not support the next acceptance gate.

Also distinguish:


| Time category | What belongs in it |
| :-- | :-- |
| Setup | Configuration, integration development, templates, testing |
| Recurring operation | Review, approvals, reporting, exception handling |
| Maintenance | Fixing integrations, updating agents, correcting outputs |
| Client delivery | Work that directly fulfills an engagement |
| Acquisition | Opportunity follow-up, discovery, proposals |

Otherwise, a reduction in reporting time could hide a larger increase in agent maintenance.

### 2. Keep the selected tools, but make agent activation conditional

The assigned roles are plausible: Orca documents worktree, terminal, browser, and scheduled automation support; Hermes documents persistent memory, reusable skills, and scheduling; Antigravity documents implementation and browser-based verification. Those capabilities overlap, however, so role descriptions alone do not prevent duplicated work.[^1_3][^1_4][^1_5]

I would stage activation:

- Foundation: existing ingestion, database, Linear, and manually prepared Docs summaries.
- First delivery loop: Orca for engineering; Hermes for a narrowly scoped brief.
- Specialist evaluation: Atomic for one extraction task; Antigravity for one bounded verification assignment.
- Expansion: only after the specialist demonstrates a measurable benefit.

Atomic’s repository explicitly describes it as a developer preview with moving APIs and behavior. Pin its release and model configuration before benchmarking, and keep it off the critical path until it passes.[^1_6]

This is not a recommendation to remove subscriptions or reopen the stack. It is a recommendation not to integrate every capability immediately.

### 3. Define the authoritative records—not just the authoritative tools

“Existing database” is still too vague for implementation.

Add a compact ownership table:


| Record | Recommended authority | Other systems’ role |
| :-- | :-- | :-- |
| Lead and submission | Existing database | Customer.io receives messaging attributes; Linear receives follow-up work |
| Opportunity and next commercial action | Explicitly selected existing record location | Docs displays summaries |
| Task and acceptance status | Linear | ClickUp displays approved milestones |
| Code and release evidence | GitHub and deployment system | Linear links evidence |
| Report snapshot | Versioned stored artifact with metadata | Docs and email present it |
| Approval and execution | Durable operational ledger | Linear and Docs link the record |
| Invoice/payment status | Existing invoicing system | Client hub links or summarizes verified status |

For each, name the actual table, object, or system during Project 1. Do not let agent memory become the authority for commitments, approvals, or client status.

### 4. Make approval a technical contract

Your wording correctly requires exact-content approval. Now specify what the system must bind together.

For communications, I recommend recording:

- Client and recipient identifiers.
- Exact rendered subject and body, including personalization.
- Attachments or report version.
- Content hash and approval timestamp.
- Approver identity.
- Expiration or invalidation conditions.
- Single-use execution identifier.
- Final eligibility check and provider result.

For deployments, bind approval to the tested commit and target environment—not simply to a Linear issue that might change afterward.

Customer.io does support campaign messages queued as drafts. Its documentation also describes subscription preferences, suppression, and sending conditions. That supports a supervised workflow, but it does not by itself establish your application’s exact-content approval mechanism. Prove that mechanism with the actual sending path before activation.[^1_7]

An important test to add:

> Changing a template, personalization value, attachment, recipient, or approved commit invalidates the corresponding approval.

### 5. Tighten the duplicate and failure semantics

The acceptance test currently combines different identity rules:

> “Duplicate submissions and replayed jobs create one lead, task, and approved send.”

That needs qualification. Two distinct inquiries from the same person should not necessarily collapse into one task or message.

I would replace it with:

> Replaying the same submission or execution creates no additional business effect. Distinct legitimate submissions remain separately traceable and are associated with the correct lead.

Then define separate keys for:

- Lead identity.
- Submission identity.
- Follow-up task identity.
- Approved message intent.
- Provider delivery attempt.

Also test the difficult failure:

> The provider accepts a message, but the local process crashes before saving the response.

My recommendation is to put that execution into an “outcome unknown” state and reconcile it before retrying. Do not claim duplicate-send protection solely because the local job has a retry key.

Likewise, “one agent owns an issue” needs an execution claim with an owner, run ID, heartbeat or expiry, and explicit handoff. An issue description naming the agent is not enough to resolve a crashed worker or simultaneous pickup.

### 6. Turn client-safe reporting into an allowlisted export

Separate documents are the right boundary. I would also require separate data preparation.

Recommended rule:

> Client reports are built only from approved client-facing fields and artifacts. They are not generated by asking an agent to remove private information from a complete internal report.

Include:

- Client-scoped source queries.
- A fixed client-safe schema.
- Separately scoped storage access.
- No internal links or publicly accessible private previews.
- Separate client/session memory boundaries.
- Tests covering downloaded CSVs, linked files, and previously shared report versions.

For ClickUp, test with an actual restricted client account. Its documentation states that dashboard visibility follows access to the underlying data locations; a dashboard link alone is not the isolation boundary.[^1_8]

For Docs agents, remember that MCP operates with the connected user’s existing permissions and seat. Do not assume the connector itself narrows broad founder access to a single client.[^1_9]

### 7. Resolve the budget ambiguity before building paid dependencies

Your pricing caveats are sound. Customer.io currently lists Essentials starting at \$100/month, while Docs MCP is included on paid plans; free Docs MCP access is read-only and limited. Neither public page confirms ZiaFlow’s account-specific entitlement.[^1_10][^1_9]

Add an entitlement register with:

- Current cash charge.
- Covered features and usage.
- Coverage expiration.
- Overage behavior.
- Renewal or post-credit price.
- Verification evidence.
- Approved fallback.

Also separate two budget views:

1. Actual cash payable this month, including annual renewals.
2. Normalized monthly operating cost.

A \$90 normalized total can still violate a literal monthly cash cap when an annual renewal lands.

Finally, “retain the subscription and prepare drafts manually” only works if retaining that subscription does not itself exceed the cap. If preservation and the cap conflict, Jeremy must resolve the conflict before activation. Manual operation does not eliminate an existing bill.

## Roadmap adjustments

I would retain the four projects, but make dates forecasts and completion gates authoritative.


| Phase | Adjustment |
| :-- | :-- |
| Weeks 1–2 | Prove intake, record ownership, costs, and a manual internal brief. Include backup/restore and the emergency stop procedure. |
| Weeks 3–4 | Complete one supervised delivery loop. Add agent ownership and approval binding; keep specialists optional. |
| Weeks 5–6 | Produce one reconciled internal report and one client-safe report. Defer the ClickUp mirror unless the pilot client actually needs it. |
| Weeks 7–12 | Pilot one clearly scoped offer, measure delivery effort, and document exceptions before extending the system. |

Do not postpone ordinary human-led sales until week 7. Existing opportunity follow-ups, discovery calls, and proposals can continue while automation remains disabled.

I would also treat the weekly service-page improvement and article as capacity-dependent outputs—not two additional mandatory production commitments. One verified implementation can supply the evidence for both without requiring two separate research projects.

## Strengthen the success criteria

The proposed 30% reduction is useful, but it needs a denominator and a quality condition.

Suggested definition:

> By day 60, reduce recurring founder administration and reporting time per comparable workflow by 30%, including review, correction, exception handling, and routine maintenance, without reducing reporting accuracy or bypassing approvals.

Track setup time separately so you can evaluate eventual payback rather than confusing recurring savings with total return.

Add these measures:


| Measure | Why it matters |
| :-- | :-- |
| Founder review minutes per report | Reveals whether AI merely shifts the work |
| Correction rate | Tests whether outputs are usable |
| Failed executions requiring intervention | Measures operating burden |
| Approval age | Exposes founder bottlenecks |
| Time to next action on a qualified inquiry | Connects operations to sales |
| Owner hours and realized margin per pilot | Tests whether the offer is repeatable commercially |

For the 20-document extraction test, define required fields, reference answers, unacceptable errors, and pass thresholds before running it. A benchmark sample is useful only if “passes” has an explicit meaning.

## Recommended first authorization

Authorize Project 1 only, with this exit package:

1. Verified subscription and entitlement inventory.
2. Named source-of-truth records and access boundaries.
3. One persisted inquiry with correct replay behavior.
4. One linked follow-up task.
5. One manually reviewed operating brief.
6. Baseline time measurements.
7. Tested stop, recovery, and exception procedures.

Keep the rest of the roadmap as planned—not pre-authorized.

The plan does not need more platforms or a broader agent hierarchy. It needs a small number of precise contracts around record ownership, approval, execution, and time economics. Those changes would make it a credible implementation plan rather than just a well-structured operating concept.

This review validates the proposed design and cited product capabilities; it does not verify live account contents, repository behavior, current Linear projects, or partner entitlements.

<span style="display:none">[^1_11][^1_12][^1_13][^1_14][^1_15][^1_16][^1_17][^1_18][^1_19][^1_20]</span>

<div align="center">⁂</div>

[^1_1]: ZiaFlow Notes.docx

[^1_2]: Ziaflow_content.docx

[^1_3]: https://www.onorca.dev/docs/cli/overview

[^1_4]: https://github.com/NousResearch/hermes-agent

[^1_5]: https://www.antigravity.google/docs/ide/overview/

[^1_6]: https://github.com/AtomicBot-ai/atomic-agent

[^1_7]: https://docs.customer.io/journeys/messages-not-sending/

[^1_8]: https://help.clickup.com/hc/en-us/articles/6312198211863-Share-Dashboards

[^1_9]: https://superhuman.com/docs/features/docs-mcp

[^1_10]: https://customer.io/pricing

[^1_11]: https://customer.io/partners

[^1_12]: https://superhuman.com/partners

[^1_13]: work.team_structure

[^1_14]: https://www.perplexity.ai/search/035afbf9-b440-4638-b80b-a4cd9a266d19

[^1_15]: https://www.perplexity.ai/search/0f57642c-4cca-4f62-857b-ce105fbd065d

[^1_16]: https://www.perplexity.ai/search/36496fe3-4b37-4d40-8d89-d4a028b64079

[^1_17]: https://www.perplexity.ai/search/3fdeab43-9d2b-4f74-bb71-0e99b302f79c

[^1_18]: https://www.perplexity.ai/search/61e8555c-5fb5-4e9d-a73e-fe6e33c2288c

[^1_19]: https://www.perplexity.ai/search/76cb072d-e340-42d0-87d9-552e8e60909a

[^1_20]: https://www.perplexity.ai/search/388cc988-0d99-4208-b506-9e6f3006cfc7


---

# How should I handle the weekly time budget trade-off

Treat the weekly setup budget as a **cap**, not a quota you must fill. My recommendation for ZiaFlow: reserve 10 hours in a normal week, reduce it when paid delivery needs the capacity, and increase it only when you explicitly name what you are postponing.

You should not protect the operating-system build at the expense of the business it is supposed to support.

## 1. Choose the week’s mode before scheduling tasks

Use these as proposed starting limits—not assumptions about your actual availability:


| Week type | Operating-system setup | When to use it |
| :-- | --: | :-- |
| Delivery-heavy | 3–5 hours | Client deadlines, releases, or significant support needs |
| Normal | 8–10 hours | Delivery is on track and sales follow-up has protected time |
| Deliberate setup sprint | 12–15 hours | A specific foundation milestone can be completed and displaced work is explicitly accepted |

For the first two weeks, I would aim for the normal mode. Use a setup sprint only to reach a concrete gate, such as “one inquiry persists correctly, creates one task, and survives replay”—not “get all the agents configured.”

A fixed timebox means you reassess scope when the allotted time expires instead of automatically extending the work. That is the planning principle behind this recommendation.[^2_1][^2_2]

## 2. Allocate capacity in this order

At the start of each week:

1. Establish your realistic working capacity, excluding personal commitments and breaks.
2. Reserve time for existing client commitments and essential operations.
3. Protect opportunity follow-ups, discovery calls, and proposals.
4. Leave contingency for failures, overruns, and urgent requests.
5. Allocate the remaining capacity to setup, up to the selected cap.

Do not treat sales as “whatever time is left after engineering.”

For illustration, a 40-hour working week could look like this:


| Category | Example hours |
| :-- | --: |
| Client delivery | 18 |
| Sales and opportunity follow-up | 6 |
| Recurring administration and approvals | 3 |
| Operating-system setup | 9 |
| Contingency | 4 |
| Total | 40 |

These are planning choices, not an industry benchmark. If delivery needs another six hours, reduce setup first rather than quietly turning the week into 46 hours. Scheduling buffers and reviewing actual time against planned time are established time-blocking practices.[^2_3]

## 3. Make every setup increase name its cost

Use this rule:

> No additional setup hours without naming the displaced activity, the expected benefit, and the new completion date for displaced work.

For example:

> “Spend three additional hours completing intake replay protection. Defer the optional article draft until next week. Keep client delivery and active-proposal follow-ups unchanged.”

That is a defensible trade-off.

“Spend another evening configuring Hermes because I am nearly done” is not.

My recommended displacement order is:

1. Optional platform exploration.
2. Cosmetic hub improvements and duplicate views.
3. Additional content production without a near-term opportunity attached.
4. Nonessential automation expansion.

Client commitments, security controls, and active commercial follow-ups should not be displaced without a separate, conscious decision.

## 4. Give the 10 hours one outcome

Do not divide a small weekly budget across every platform.

A useful normal-week allocation is:

- 6 hours implementing one end-to-end improvement.
- 2 hours testing, verification, and correction.
- 1 hour documenting the workflow and next action.
- 1 hour for investigation or contingency.

For your current foundation phase, the weekly outcome might be:

> A test inquiry creates one durable submission and one follow-up task, with replay behavior demonstrated.

That outcome can involve several tools, but configuring the tools is not the outcome.

At the cap, leave the system in a safe state, record what remains, and decide whether the remaining work deserves next week’s capacity. Do not cut testing or approval controls to fit the timebox; reduce scope instead. Agile timeboxing similarly treats scope as adjustable while protecting the time boundary and required quality.[^2_2]

## 5. Judge setup investments by their return

Before starting an optional automation, write down:

- How often the work occurs.
- Your current time per occurrence.
- Expected review and correction time afterward.
- Expected maintenance burden.
- Setup hours required.

For time-saving work:

$$
\text{Payback weeks} =
\frac{\text{setup hours}}
{\text{weekly time saved after review, corrections, and maintenance}}
$$

Example: an automation takes six hours to build and saves 45 minutes weekly after all ongoing effort. Its time payback is eight weeks.

My proposed rule for this initial phase:

- Prefer optional efficiency improvements with an estimated payback within 8–12 weeks.
- Defer low-frequency automations with uncertain savings.
- Evaluate security, inquiry preservation, and approval controls as required safeguards—not solely as time-saving investments.
- Evaluate revenue experiments against a specific opportunity or conversion hypothesis rather than inventing an hourly savings estimate.

This keeps “interesting to build” separate from “worth building now.”

## 6. Use a 15-minute Friday review

Record just five things:


| Question | Decision it supports |
| :-- | :-- |
| How many setup hours did I actually spend? | Whether the cap is working |
| What verified outcome did I complete? | Whether activity produced value |
| How much recurring time did the system save? | Whether the investment is paying back |
| How much review, correction, and maintenance did it add? | Whether complexity is growing |
| Did delivery or sales slip because of setup? | Whether next week’s allocation must fall |

If setup causes a missed client commitment or neglected qualified opportunity, use delivery-heavy mode the following week. If two weeks pass without a verified outcome, narrow the work before adding hours.

## Suggested replacement for your plan

> Allocate 8–10 founder hours per normal week to operating-system setup, including research, implementation, testing, and documentation. Reduce this to 3–5 hours during delivery-heavy weeks. A temporary increase to 12–15 hours requires a named milestone and an explicit decision about displaced work. Protect client commitments and active sales follow-ups, retain contingency, and review actual effort and realized benefit weekly. Unused setup hours do not accumulate. Roadmap dates move when capacity changes; verification and approval requirements do not.

<span style="display:none">[^2_10][^2_11][^2_12][^2_13][^2_4][^2_5][^2_6][^2_7][^2_8][^2_9]</span>

<div align="center">⁂</div>

[^2_1]: https://asana.com/resources/what-is-timeboxing

[^2_2]: https://www.agilebusiness.org/resource/what-is-timeboxing/

[^2_3]: https://monday.com/blog/productivity/increase-your-productivity-with-time-blocking-a-step-by-step-guide/

[^2_4]: https://www.accelo.com/glossary/what-is-timeboxing

[^2_5]: https://alltena.com/en/blog/productivity/time-management/timeboxing/

[^2_6]: https://super-productivity.com/blog/timeboxing-vs-time-blocking/

[^2_7]: https://readdle.com/blog/timeboxing

[^2_8]: https://plane.so/blog/how-to-use-time-blocking-to-get-more-work-done

[^2_9]: https://super-productivity.com/blog/calendar-blocking-vs-to-do-lists/

[^2_10]: https://resources.rework.com/libraries/project-management/timeboxing

[^2_11]: https://www.perplexity.ai/search/acd55ed4-8e9b-42af-a118-36218b8f9325

[^2_12]: https://www.perplexity.ai/search/7d16a655-f584-461f-82ab-f0a28a7a0807

[^2_13]: https://www.perplexity.ai/search/b7b0c3e3-9f43-4a9d-b26a-2e2802553608

