# Table validation and telemetry interpretation

## Import a pasted performance table

1. Register the source, exact inclusive dates, property, filters and units. Mark absent fields unknown; label a property inferred from conversation as assumed. Preserve relative freshness text without inventing an absolute capture timestamp.
2. Parse every supplied row into structured records using code. Retain reported CTR and position; normalize dates to ISO and explicitly name percent-valued columns so consumers do not mistake percentages for fractions.
3. Check parsed row count against the displayed total, uniqueness, date continuity and inclusive bounds. Validate reported CTR against clicks/impressions within its displayed rounding precision. Stop and resolve discrepancies before claiming a complete import.
4. Calculate aggregate CTR as total clicks divided by total impressions, not the mean of row CTRs. For daily Search Console positions, use an impression-weighted reconstruction only when a summary is needed; label it approximate because the daily inputs are rounded. Do not describe it as a verified official aggregate.
5. Compare equal-length periods with equivalent filters. Report CTR changes in percentage points, count changes in percent, and small absolute click counts alongside relative changes; large percentages from sparse data can mislead.
6. Write normalized CSV, provenance/summary JSON and Markdown review locally. Run the calculation script, read back the generated CSV and assert its row count and totals before delivering links. Record which requested sources remain missing; one supplied table does not complete a multi-source import.

## Reconcile Search Console tables

- Keep query-table totals separate from chart or daily totals; anonymized queries may be omitted from query rows, so their CTR is not necessarily property-wide CTR.
- Verify property, period, search type, country, device and other filters before attributing a mismatch to anonymization. State unresolved denominator differences rather than merging them.
- Inspect query/page/device/country/search-appearance breakdowns on impression-spike dates before blaming snippets. Increased impressions and reduced CTR may reflect a changing query mix.
- Treat isolated high average positions and zero-click queries with few impressions as observations, not stable rankings or proven CTR problems. Map relevant queries to ranking URLs before recommending content changes.

## Review secondary Clarity summaries

1. Separate supplied narrative from raw responses. Record query boundaries, timezone, project and filters when available; tool-call names alone do not verify the metrics or establish access in the current execution context.
2. Reconcile dashboard and recording filters before attributing different counts to ingestion lag. Present aggregation latency as a hypothesis unless supported by response timestamps and provider evidence.
3. Separate unusual Electron or preview-associated sessions from ordinary website visitors pending identification; the environment alone does not prove internal ownership or automation.
4. Describe missing input or smart-event telemetry as not captured, not proof that no typing or submission occurred. Verify contact endpoint and downstream lead records before claiming conversion success or failure.
5. Describe zero reported errors as limited to the queried coverage, not a healthy-site verdict. A recorded error-page view does not independently verify an HTTP status.
6. Keep page-load timing distinct from LCP. Do not call multi-second LCP acceptable merely because an extreme outlier improved, and do not extrapolate Electron observations to mobile real-user Core Web Vitals.
