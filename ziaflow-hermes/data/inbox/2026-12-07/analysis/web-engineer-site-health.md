# Website 404 follow-through | December 7, 2026 UTC

Verified by Charlie from the GA4 Data API and direct HTTP GETs. No redirects or production settings changed.

GA4 property 379015221, September 8–December 6 inclusive (America/Los_Angeles): the title Error 404 — ZiaFlow accounts for 62 screenPageViews across 22 paths on ziaflow.com. Another 4 views across 2 paths used the alternate title 404: Page Not Found | ZiaFlow. The original export did not print its exact dates; the 62-view count was reproduced in this explicit window. These are views, not unique users or an origin HTTP-status log. Grouped by hostName and query-free pagePath; no user identifiers or query strings retained.

| Path | GA4 views | Current GET | Decision |
|---|---:|---|---|
| /kairo-preview | 5 | 301 to / | Already redirects; no change |
| /team | 4 | 404 | Check inbound links and intent before mapping |
| /privacy-policy | 3 | 404 | Strong candidate for /privacy (200) |
| /terms-of-service | 3 | 404 | Strong candidate for /terms (200) |
| /about-us | 3 | 404 | Strong candidate for /about (200) |
| /careers | 3 | 404 | Confirm public careers intent; do not point to private preview |
| /posts/global-seo-dashboard | 3 | 404 | Verify a genuinely equivalent public destination first |
| /posts/microsoft-ads-complete-guide-2026 | 2 | 301 to /services/ppc | Existing redirect; no change in this review |
| Old web-development article path | 1 | 301 to revised article slug | Existing redirect; no change |
| /page-sitemap.xml | 1 | 404; /sitemap-index.xml returns 200 | Confirm obsolete sitemap links before changing |
 
Recommendation: The three clear legacy aliases account for 9 historical views. Before release, check the current redirect configuration and referring links; then consider only these three exact routes. Leave guessed, private, or unmatched URLs alone. A 404 is preferable to an irrelevant redirect.

Clarity's saved 19-second LCP sample is separate from the 404 evidence and is not a site-wide performance conclusion.