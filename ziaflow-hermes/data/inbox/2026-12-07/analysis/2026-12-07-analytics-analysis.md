# 2026-12-07 analytics pastes — bounded analysis

Source: four UI pastes captured 2026-12-07 03:31:50–03:32:01 UTC. Raw files are in `../raw/`; normalized extracts are in `../normalized/`; checksums and the ingestion manifest are in `../manifest.json`.

This is analysis of supplied evidence, not a fresh live observation. Filters, property IDs, and account labels that were not visible are treated as unknown.

## 1. GSC 90-day daily export (Sept 7 – Dec 5, 2026)

- Page summary: **4 clicks / 126 impressions / 3.17% CTR**.
- 4 days had a click; **86 of 90 days were zero-click**. September: 3 clicks / 37 impressions (24 days). October: 1 / 41 (31). November: 0 / 47 (30). December 1–5: 0 / 1 (5).
- Top impression days: Nov 10 (23 impressions, 0 clicks), Nov 4 (14, 0), Oct 2 (11, 0), Oct 4 (6, 0), Sep 21 (5, 0). Impressions are spread thin; the high days still produced no clicks.
- The separate 52-row query list sums to **80 impressions / 4 clicks**, so it accounts for all 4 clicks but only 80 of the 126 impressions. It is not a complete impression breakdown or covers a different sub-period.
- Query list top rows (impressions / clicks / CTR / position):
  - `microsoft advertising` 16 / 0 / 0.00% / 7.44
  - `ziaflow` 6 / 2 / 33.33% / 1.83
  - `ways to reduce bounce rates with ai` 3 / 0 / 0.00% / 2.00
  - `microst visual seo tool that show users` 3 / 0 / 0.00% / 7.00
  - `zaitflow banner` 2 / 0 / 0.00% / 4.50
  - `microsoft bing advertising strategy` 2 / 0 / 0.00% / 5.00
  - `changes to bing ads 2026` 2 / 1 / 50.00% / 1.00
  - `website building capabilities modern web development` 2 / 0 / 0.00% / 5.50
- The list is dominated by Microsoft Ads/Bing, bounce-rate, AI, and generic web-development queries, not the site's local-service service terms. Only `ziaflow` is brand. This looks like a filtered/other-property export or a mixed paste; do not treat it as the site's full query profile.

## 2. GSC 3-month top-query export (Sept 5 – Dec 4, 2026, ziaflow.com)

- 138 rows; list totals **8 clicks / 1,180 impressions**. **136 of 138 rows have zero clicks.**
- Only two rows have clicks:
  - `ziaflow` 7 / 51 / 13.7% / position 1.2
  - `home services marketing phoenix` 1 / 12 / 8.3% / position 14.3
- Top impression rows (impressions / clicks / position):
  - `ppc agency phoenix` 81 / 0 / 53.5
  - `ppc management phoenix` 78 / 0 / 37.9
  - `ppc management scottsdale` 78 / 0 / 57.2
  - `phoenix ppc services` 66 / 0 / 37.9
  - `scottsdale ppc management` 59 / 0 / 65.7
  - `marketing automation agency phoenix` 56 / 0 / 33.5
  - `ziaflow` 7 / 51 / 1.2
  - `phoenix ppc management` 45 / 0 / 37.5
  - `ppc management services arizona` 45 / 0 / 51.2
  - `marketing automation phoenix` 39 / 0 / 15.2
  - `ppc phoenix` 38 / 0 / 31.6
  - `zia flow` 0 / 25 / 2.7
- Pattern: many Phoenix/Scottsdale/Tucson local-service queries rank on page 2–3 (roughly positions 30–60) with 30–80 impressions but no clicks. The brand query is near position 1 and is the only clear winner.
- Suspicious rows: several position-1.0 rows have 0 clicks (e.g. `seo workflow tool` 11 impressions, `business address near me` 1, `businesses in my area` 1, `how to improve website conversion rates and lead generation (city: phoenix, state: arizona)` 1). A position-1 query with 11 impressions and 0 clicks is internally inconsistent; verify those rows/scope before using them.
- The 3-month export is much larger than the 90-day export and cannot be the same property/filter/date range. It is also a top-138 list, not a complete property total.

## 3. GA4 default property (Last 90 days)

- Overview card (labels not captured): 925 / 151 / 4.6K / 923 with changes +93.1% / +93.6% / +91.2% / +93.9%. Do not infer metric names from position.
- Active users in last 30 minutes: 0. Active users per minute: no data. Recently accessed: 6 days ago (five entries).
- Countries: US 621 (+140.7%), Singapore 55 (+47.6%), China 25 (+150.0%), Germany 21 (+16.7%), Canada 16 (+166.7%), UK 14 (+16.7%), Hong Kong 13 (+333.3%).
- Page-title views: home 185 (11.5%), 48-hour lead capture 172, business automation 92, **Error 404 — ZiaFlow 62 (+376.9%)**, contact 29 (+25.6%), about 31 (+13.9%), website analysis 25 (+38.9%).
- Events: page_view 1.4K (+125.4%), session_start 1K (+100.8%), first_visit 923 (+93.9%), gtm.js 641 (+32.4%), user_engagement 435 (+79.0%), **generate_lead 78 (+100.0%)**, **ads_conversion_Contact_Us_1 73 (+87.2%)**.
- Sessions by channel: Direct 909 (+134.9%), Organic Search 54 (+45.5%), Referral 38 (+245.5%), Organic Social 5 (0.0%), Unassigned 7 (+600.0%), AI Assistant 0, Organic Video 0.
- Sessions by manual source: google 43 (+53.8%), localhost:4321 13, app.partnerstack.com 7, bing 3 (+25.0%), search.google.com 7, vercel.com 4 (+100.0%), yelp-sales.lightning.force.com 4.
- Active users by source/medium: (direct)/(none) 858 (+128.8%), google/organic 38 (+55.3%), bing/organic 3 (0.0%), app.partnerstack.com/referral 4, facebook.com/referral 0, internal-qa/verification 3, m.facebook.com/referral 2.
- Average 120d value: no data (all $0.00–$1.00).
- Insights & recommendations: “Your insights will appear here soon.”

## 4. Microsoft Clarity (Last 90 days)

- 596 sessions; 940 bot sessions excluded; 502 unique users. 1.43 pages/session, 27.5% average scroll depth, 42 seconds active time out of 1.9 minutes total. New users 513 sessions (86.07%), returning 83 (13.93%). Top user 24 sessions (US). Live users 0 (1.0 min ago).
- Insights: dead clicks 7 sessions (1.17%), quick backs 10 (1.68%), excessive scrolling 1 (0.17%), rage clicks 0 (0%).
- Smart events (sessions): submit_form 14, outbound_click 10, contact_us 9, form_focus 4, checkout 1.
- Referrers: ziaflow.com 36, google.com 20, yelp-sales.lightning.force.com 4, app.partnerstack.com 3, vercel.com 3, search.google.com 2, superhuman.com 2, www.bing.com 2, and smaller entries. Browser mix: Chrome 537 (90.10%), MobileSafari 24 (4.03%), Other 35 (5.87%).
- Performance: score 73/100 from **24 pageviews**; 50% good, 37.5% needs improvement, 12.5% poor. LCP 19 s (poor), INP 310 ms (needs improvement), CLS 0.01 (good). The 24-pageview sample is too small for a stable CWV conclusion.
- Top pages (pageviews): home 274, contact 44, about 36, blog 27, services/automation 23, Google Local Services Ads 2025 19, web development 19, website analysis tasks 16, marketing automation 15, conversion checklist 15, SEO 14.
- JavaScript errors: 4 total (0.50%); 50% resize observer loop, 50% script error. Bot traffic: no data available.

## 5. Cross-source reconciliation

- **GSC scope mismatch.** The 90-day page summary is 4/126/3.17%. The 90-day 52-row list is 80/4. The 3-month top-138 is 1,180/8. These cannot all be the same property/filter/date range. Confirm the property, date range, and any filters before using any of them as a baseline.
- **GA4 vs Clarity conversion gap.** GA4 has 78 `generate_lead` and 73 `ads_conversion_Contact_Us_1`; Clarity has 14 `submit_form` and 9 `contact_us` sessions. The gap is 5–8x. Likely causes: GA4 counts events per interaction rather than sessions, duplicate/repeated events, enhanced-measurement vs smart-event differences, different date/property scope, or different form/conversion definitions. Reconcile event parameters and dedupe logic before treating either number as lead volume.
- **Channel mix vs search demand.** GA4 shows Direct 909 and Organic Search 54, while the 3-month GSC top-138 shows 1,180 impressions. Either most search sessions are classified as direct/referral, missing UTMs, a different GA4 property, or the GSC export is a different site/scope. This is a high-priority reconciliation item.
- **404 page.** 62 views (+376.9%) is the clearest site-health signal in the GA4 data. Capture the top 404 URLs and fix the broken links/redirects.
- **Clarity performance sample.** LCP 19 s is directionally concerning but based on 24 pageviews. Re-run with a larger sample and inspect the hero, fonts, scripts, and the resize-observer/script errors before treating 19 s as a stable CWV result.
- **GA4 non-production traffic.** localhost:4321 (13 sessions) and internal-qa/verification (3 active users) should be excluded from production claims. The GA4 overview card labels are missing, so the 925/151/4.6K/923 values are not usable as named KPIs.

## 6. Bounded next actions

1. **Reconcile scopes first:** confirm GSC property/date range for the 90-day vs 3-month exports, GA4 property/date range, and whether the 90-day Search Performance export is a different property/filter. Do not combine the two GSC exports.
2. **Reconcile conversion definitions:** map GA4 `generate_lead` / `ads_conversion_Contact_Us_1` to Clarity `submit_form` / `contact_us`; check duplicate events, session vs event counting, enhanced measurement vs smart events, and the conversion action. Add a session-scoped, deduped form-submission event and a CRM handoff match.
3. **Filter QA traffic:** exclude localhost:4321, internal-qa/verification, and internal referrers from production reporting.
4. **Fix the 404:** capture top 404 URLs, correct internal links/redirects, and review the custom 404 template.
5. **Re-run performance:** larger CWV sample; inspect hero/font/JS and the two JS errors; set a performance budget. Treat 19 s LCP as a hypothesis until the sample is larger.
6. **SEO:** prioritize the high-impression, position-30–60 local-service queries (ppc management phoenix 78/37.9, ppc management scottsdale 78/57.2, phoenix ppc services 66/37.9, marketing automation agency phoenix 56/33.5, marketing automation phoenix 39/15.2, ppc phoenix 38/31.6). Address misspelled brand variants (`zia flow` 0/25/2.7) and verify the suspicious position-1 zero-click rows. Do not use the 90-day 4-click/126-impression export as the full site baseline.

## 7. Data-quality notes

- Raw pastes are UI captures, not API exports. Property IDs, account labels, and some card labels are missing.
- The GSC 90-day query column order was inferred (impressions, clicks, CTR, position) from CTR arithmetic; the 52-row list sums to 80 impressions/4 clicks versus the 126/4 page summary.
- The 3-month list is a top-138 list; its totals are not site-wide.
- The GA4 overview card has four unlabeled values. GA4 and Clarity use different session/event definitions; their counts are not additive.
- No credentials, customer records, or production secrets were copied into this folder.