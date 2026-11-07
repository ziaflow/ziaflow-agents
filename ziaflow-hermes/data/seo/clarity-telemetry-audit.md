# Clarity Telemetry & Web Analytics Audit Guardrails

## 1. Executive Summary & Audit Baseline
Recent analytics audits revealed critical interpretation hazards that all agents (`analytics-monitor`, `seo-bot`, `web-engineer`, and `coordinator`) must respect:
- **Evidence-Before-Assertion:** Never claim site health or 100% conversion success from small, unverified sample sets.
- **Reporting Window Accuracy:** All analytics queries must specify exact UTC timestamps and property IDs—avoid imprecise terms like "past 12 hours".
- **Internal vs. Production Isolation:** Separate staging, preview, local, and Electron app sessions from production visitor streams.

## 2. Telemetry Interpretation Rules
| Metric / Observation | Invalid / Risky Assertion | Defensible Interpretation |
| :--- | :--- | :--- |
| **0 Sessions on Dashboard** | "Aggregation latency causes 0 visits." | Discrepancy observed between live recordings and aggregate dashboard. Validate timezone, date range, and bot filtering before diagnosing. |
| **Electron Traffic** | "Confirmed internal employee testing." | Suspected preview/internal session (`https://Electron`). Flag for verification; do not include in production CRO calculations. |
| **0 JS Errors** | "Site is 100% healthy." | "No client-side runtime errors detected in observed sample. Sample size is too small to certify full platform reliability." |
| **0 Smart Events** | "0 conversions occurred." | "No telemetry events captured in this window. Cross-reference backend database / CRM records to confirm whether form submissions succeeded." |
| **LCP > 5s** | "5.7s - 6.1s LCP is standard." | LCP over 2.5s is poor per Core Web Vitals. Isolate preview/Electron overhead from genuine Chrome/Safari field telemetry. |

## 3. High-Priority Action Items
1. **Audit GTM Container (`GTM-5Q2JZPVG`):** Ensure `generate_lead` and `ads_conversion_Contact_Us_1` fire strictly on verified form submission, never on initial page load (Ref: Issue #56).
2. **QA Exclusion Rule:** Gate tracking snippets when `?qa=true` or testing parameters are present (Ref: PR #53 / Issue #57).
