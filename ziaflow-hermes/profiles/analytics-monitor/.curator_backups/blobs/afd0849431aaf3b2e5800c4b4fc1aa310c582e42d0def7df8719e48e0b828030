---
name: analytics-growth-monitor
description: Monitor website traffic, conversions, search console rankings, and Core Web Vitals for Ziaflow.
---

# Analytics & Growth Monitoring Skill

This skill defines proposed checks of website telemetry, analytics pipelines, and search visibility across Ziaflow web properties. A listed source is not proof of a working integration. Verify account/property access, timestamps, source provenance and schema before using its metrics.

Do not schedule checks, send alerts or launch diagnostic workers solely because this skill describes them; obtain authorization and use existing work queues. Treat low-traffic conversion drops as an observation requiring sample-size and traffic checks, not automatic incident proof. Browser timing and lab benchmarks do not establish real-user Core Web Vitals.

## Integrated Data Sources
1. **Google Analytics 4 / OpenSEO:** Organic traffic trends, top landing pages, bounce rates, and conversion drop-offs.
2. **Google Search Console:** Impression spikes, keyword queries, CTR anomalies, and average ranking positions.
3. **Contact & Lead Conversions (`/api/contact`):** Ingestion volume, form completion rate, and sync status with Close CRM.
4. **Site Reliability & Vitals:** Playwright response latency benchmarks, 404 broken link detection, and Vercel edge deployment status.

## Review and import procedure
1. Register the supplied website, workspace, property and dashboard URLs exactly; preserve query-string date filters. Check public availability separately from authenticated report access.
2. Search an accessible documentation workspace for relevant website or KPI pages rather than requiring the user to identify a document. A workspace OAuth-success URL identifies neither an authoritative document nor a current analytics report. Label partial search coverage and review underlying exports before treating summaries as verified metrics.
3. Capture each available dataset with source URL, property/project, period, filters, units and verification depth. Label historical document summaries separately from fresh dashboard/export data. Do not calculate conversion rates from counts with unreconciled event/session denominators.
4. For a store/import request, persist available data and source links in a local artifact unless an external destination is explicitly approved. Accept user-pasted tables as importable evidence without requiring dashboard access; label them user-supplied, not authenticated exports. Preserve the supplied date range rather than silently trimming it to an earlier request. Produce a normalized CSV, provenance/summary JSON and a concise Markdown review with download links. Record inaccessible sources as blocked, not zero, and name the artifact and its actual destination in the response; local storage is not a database import. Follow [Table validation and telemetry interpretation](references/table-validation.md) for calculation and review checks.
5. Compare claims only across equivalent periods, devices and measurement methods. Homepage performance and response-time claims are marketing copy until backed by measurements; historical field LCP and a current Lighthouse score are not interchangeable evidence.
6. Review indexing issues, keyword changes and lead volume only within the verified source coverage. Confirm traffic volume and ingestion health before escalating an apparent conversion drop.

## Escalation candidates
- Draft an alert when confirmed conversion loss coincides with normal traffic, or when verified production logs show unhandled exceptions. Include source, period, sample size and expected versus observed behavior.
- Obtain authorization before sending alerts or launching diagnostics; a review does not authorize Telegram messages or autonomous workers.

For read-only hosting and repository connection checks, see [Connection evidence](references/connection-evidence.md).
