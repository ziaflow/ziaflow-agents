# Ziaflow Measurement Model & Analytics Governance

## 1. Tracking Infrastructure Architecture
- **Tag Manager:** Google Tag Manager (`GTM-5Q2JZPVG`)
- **Analytics Engine:** GA4 (`G-XXXXXXXXXX`) & Microsoft Clarity
- **Rank & Search Intelligence:** Google Search Console (`ziaflow.com`) & OpenSEO MCP

## 2. Active Sprints & Governance Directives (from AGENTS.md)
- **P0 Issue #56 (Lead Event Triggers):**
  - GTM tags for `generate_lead` and Google Ads conversion `ads_conversion_Contact_Us_1` must NEVER trigger on standard page loads or view events. They must fire strictly upon verified form submission response (`200 OK` from API endpoint).
- **P0 Issue #57 / PR #53 (QA Traffic Isolation):**
  - Internal testing and automated validation scripts must append `?qa=true` or set `sessionStorage.getItem('zf_qa_mode') === 'true'`.
  - Client-side analytics scripts must bypass telemetry dispatch when QA mode is active.
- **P1 Issue #58 (GA4 & GSC Reconciliation):**
  - Reconcile click-to-session discrepancies between GSC (19 clicks in window) and GA4 (51 google/organic sessions).
  - Filter out trailing slash redirect variants and subdomains.
- **P1 Issue #59 (Traffic Anomaly Audit):**
  - Cross-examine October 14 and October 24 traffic spikes against Microsoft Clarity bot signatures and Vercel edge access logs.
