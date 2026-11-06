# Clarity snapshot and dashboard review

## 1. Establish source scope

Inspect schemas and collector code before aggregating. Record API parameters, dimensions, hostname filtering, capture timestamp and source reporting window. Treat `numOfDays=1` as a previous-24-hour snapshot, not the capture date's calendar-day total; confirm provider documentation when semantics change.

If dashboard access is available, verify the selected project and visible date range, wait for metric cards to populate, and capture sessions, users, bot exclusions, scroll depth, active time, frustration events, errors and funnel coverage. Do not treat a partially loaded card as zero. Keep site-wide dashboard metrics separate from URL-grouped exports. A broader range containing the recent range is context, not a separate control cohort.

## 2. Reconcile raw and normalized storage

- Inspect raw run payloads as well as normalized rows: upserting only returned URLs can leave earlier URL rows for the same capture date, mixing snapshot times.
- Select one run identity for a snapshot report; do not sum overlapping captures as independent daily cohorts.
- Do not sum URL-grouped sessions or distinct users into site-wide unique totals: one session can visit several URLs or query variants.
- Preserve bot counts separately from `totalSessionCount`; do not subtract bots or calculate a bot share until denominator semantics are confirmed. A dashboard's explicit 'bot sessions excluded' label is stronger evidence than inferring the relationship from field names.
- Send independent SELECT statements as separate Supabase read-only calls: a multi-statement request may expose only its final result.
- Use SQL aggregation and a second grouping or raw-payload comparison to cross-check reported totals; never manually add page rows.

## 3. Interpret behavior conservatively

Low scroll depth can reflect page length, landing-page mix, immediate CTA use, QA traffic or early exits. Inspect segmented recordings before selecting a cause. Small samples and zero rage/dead clicks do not establish good usability, qualified traffic or successful conversion. Keep historical frustration events separate from the current implementation unless deployment parity is established.

An empty smart-events panel or unconfigured funnel prevents diagnosing that journey in Clarity; it does not prove GA4 or backend tracking is absent. Distinguish dashboard inspection, recording metadata, replay review and visual heatmap inspection in the deliverable.

## 4. Investigate quota failures without consuming more quota

Query active scheduler names, schedules and run outcomes read-only; avoid returning command bodies that may carry credentials. Count invocations, not just scheduler rows: one cron expression can run more than once daily. Compare all scheduled and manual/export callers with the provider's documented project-wide allowance, and leave headroom rather than scheduling to the maximum. Recurring HTTP 429s support quota investigation but do not identify another caller by themselves. Do not trigger additional exports merely to test a suspected exhausted allowance.

## 5. Report

State capture time, reporting window, timezone, source, filters and sample size. Keep known internal/QA traffic separate only with evidence, not geography or crawl-like patterns alone. Present collection health, behavioral observations, instrumentation gaps, hypotheses and next verification separately. Do not fabricate a calendar-day trend from capture-dated rolling exports.
