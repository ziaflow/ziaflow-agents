# Cross-source reconciliation and sanitized imports

## 1. Identify sources and scope

- Verify displayed account/property identity before using analytics numbers; a saved GA4 URL can open a different business's property.
- Separate connected, authenticated, readable, writable and untested capabilities in the access matrix; connection inventory alone does not prove a provider action works.
- Recheck newly connected providers with bounded read-only calls before repeating an earlier browser-only limitation; connector access and browser login are independent.
- Resolve a CMS project and dataset from supplied project context plus repository configuration. When authenticated management access is unavailable, use an authorized public aggregate query only if appropriate; public counts do not establish draft inventory or editorial approval.

## 2. Establish comparable evidence

- Inspect reporting-view SQL definitions against the current receipt ledger; legacy contact-submission views can misclassify newer receipt-backed leads and omit explicit test flags.
- Reconcile receipt IDs to lead submission IDs directly. Treat non-test flags as metadata, not proof of qualification, consent or revenue.
- Keep provider delivery events and daily backfills as separate evidence sets until their periods, campaign scopes and internal/test exclusions match; partial webhook coverage cannot reconcile full aggregate sends.
- Keep Search Console property totals separate from page/query totals; aggregation grain and anonymized queries can prevent totals from matching.
- Record booking-query scope and time-field semantics. A complete empty result for event start times is not zero booking creations, zero attendance, or absence of events in other calendars. Follow pagination before declaring a result complete.
- Read route code before testing webhook availability; GET against a POST-only handler does not establish that ingestion is missing. Use method-appropriate checks only within authorization.

## 3. Prepare imports

1. Inspect columns, defaults, check constraints, unique indexes and permissions before constructing writes. Do not weaken an existing source/grain constraint merely to accommodate unrelated audit data.
2. Reuse supported provider snapshot tables for genuine facts. Use a separate private audit table when mixed-source findings, tool-health evidence or source limitations do not fit existing fact-table semantics.
3. Build one canonical JSON payload containing a schema version, stable import key, source identity, source window and timezone, observation/import times, collection method, metrics, limitations, and sanitized findings.
4. Allowlist exported fields before serializing. Exclude names, email addresses, phone numbers, customer IDs, raw lead payloads, credentials, free-text content and query parameters that can contain personal data; customer-record retrieval does not authorize exporting those records.
5. Preserve unknowns as unavailable with a reason. Do not turn inaccessible provider data into zero metrics, relabel historical backfills as fresh provider reads, or fabricate daily records from period totals.
6. Use conflict keys or deterministic import keys for retry safety. Define whether conflicts must preserve, compare or replace existing evidence; do not silently overwrite a different snapshot.

## 4. Write and verify Supabase

- Store manually observed Search Console totals as a period aggregate with the exact selected dates, property and search type. Record rounded dashboard CTR explicitly as displayed; do not claim it is an unrounded API value.
- Keep source observation time separate from import time. When the precise observation timestamp was not recorded, state that limitation rather than manufacturing one.
- Create audit storage with RLS enabled and explicit client-access revocation; grant only the required trusted backend access. Read catalog privileges back after creation so a successful insert cannot conceal public exposure.
- Read back each imported row by its exact stable key and compare its payload and provenance. Verify independently of the mutation response; multi-statement tool responses may expose only one statement's result even when multiple statements executed.
- Finalize and read back the canonical payload before computing its reconciliation digest. Keep mutable publication/access status outside immutable source metrics when practical; if any payload field changes, recompute the digest before exporting so the repository cannot inherit a stale checksum.
- Preserve a canonical serialization or digest for reconciliation, but do not compare hashes made with different JSON ordering or whitespace rules as if they were identical byte streams.

## 5. Export the same evidence to GitHub

- Prepare a versioned JSON export plus a readable source/limitations report and any additive database migration. Preserve the canonical payload instead of manually retyping a second set of figures.
- Keep schema names, source enums and constraints in migration files consistent with the live write; importing data without capturing a newly introduced schema leaves future environments unable to reproduce it.
- Parse JSON with a real parser when execution is available. Read back the exact remote branch files and verify their content before reporting a successful export.
- Track warehouse and repository completion separately. A branch, commit or PR requires a verifiable remote handle; local preparation or a child agent's claim is not proof of publication.

## 6. Report boundaries

- Label provider login blocks and team-scoped permission failures; do not substitute historical evidence described as a fresh read.
- Separate bounded manual imports from recurring collector repair, booking-path acceptance, campaign state and end-to-end lead qualification.
- Present a compact completion matrix showing verified destinations, source periods, privacy exclusions, blockers and untested checks. Do not describe every connected tool as tested when only relevant read/write actions were exercised.
