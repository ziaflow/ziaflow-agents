# Plan Review: SEO, AEO, llms.txt & Astro Decommission Audit

> [!IMPORTANT]
> I have the repository cloned locally at `c:\Users\jerem\astro-wind-zf-test` and **can make all of these changes directly**. This review validates the audit findings, flags corrections, and proposes an implementation order.

---

## Overall Assessment

The audit from Superhuman Go is **solid and accurate**. I validated every major finding against the local source code. Here's my summary:

| Proposal | Audit Accuracy | Risk | Recommend |
|----------|---------------|------|-----------|
| **A** — Canonical SEO/business info | ✅ Fully confirmed | Low | ✅ Start here |
| **B** — Structured data/AEO | ✅ Fully confirmed | Medium | ✅ Yes |
| **C** — Canonical llms.txt | ✅ Fully confirmed | Low | ✅ Yes |
| **D** — Sitemap & robots | ✅ Fully confirmed | Medium | ✅ Yes |
| **E** — Astro freeze/decommission | ✅ Accurate assessment | High | ⚠️ Plan only — don't remove yet |

---

## Finding-by-Finding Validation

### ✅ Confirmed: Static & dynamic llms.txt conflict
- [public/llms.txt](file:///c:/Users/jerem/astro-wind-zf-test/public/llms.txt) — phone `(480) 819-29292` (extra digit), references `/case-studies/*` (no such route), address says `Phoenix, AZ 85023`
- [src/pages/llms.txt.ts](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/llms.txt.ts) — phone `+1-480-819-2929`, address `2822 E Greenway Rd Suite 10 B, Phoenix, AZ 85032`, constructs blog URLs as `/blog/${p.id}` instead of using `getPermalink()`

**Both issues confirmed. The static file must go.**

### ✅ Confirmed: Global JSON-LD is overbroad
[Seo.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/components/Seo.astro) emits `Organization`, `WebSite`, `Service`, `FAQPage`, and `SearchAction` on **every page** via [Layout.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/layouts/Layout.astro#L37-L42). Additionally:
- Organization name derived from `defaultTitle.split('|')[0].trim()` — fragile
- `SearchAction` points to `/?s={search_term_string}` — no search exists
- `FAQPage` hardcodes 2 questions that aren't on most pages
- `Service` type is generic, points to `/services/web-development`

**Meanwhile**, separate page-level components exist but overlap:
- [LocalBusinessSchema.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/components/seo/LocalBusinessSchema.astro) — postal code `85032`
- [ServiceSchema.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/components/seo/ServiceSchema.astro) — postal code `85302` ⚠️ **different from LocalBusiness**
- ServiceSchema also claims `aggregateRating: 5.0, reviewCount: 50` — **unverifiable claim**

### ✅ Confirmed: Inconsistent positioning
| Source | Description |
|--------|------------|
| [config.yaml](file:///c:/Users/jerem/astro-wind-zf-test/src/config.yaml#L14) | "AI-driven SEO & conversion optimization for B2B SaaS and agencies" |
| [site.ts](file:///c:/Users/jerem/astro-wind-zf-test/src/data/site.ts#L3-L5) | "Phoenix Web Development & Digital Marketing Agency" / "50+ clients trust our Phoenix team" |
| [llms.txt.ts](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/llms.txt.ts#L61) | "conversion-first digital agency in Phoenix, AZ, specializing in high-performance web development, Local SEO..." |
| [public/llms.txt](file:///c:/Users/jerem/astro-wind-zf-test/public/llms.txt#L3) | "Phoenix Web Development & Digital Marketing Agency" |

**Four different descriptions across four files.**

### ✅ Confirmed: Placeholder social URLs in site.ts
```
facebook: 'https://www.facebook.com/your-page'   ← placeholder
twitter: 'https://twitter.com/your-handle'        ← placeholder
```
While [LocalBusinessSchema.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/components/seo/LocalBusinessSchema.astro#L32-L36) has actual URLs:
```
linkedin: 'https://www.linkedin.com/company/ziaflow/'
facebook: 'https://www.facebook.com/ZiaFlowAZ/'
instagram: 'https://www.instagram.com/ziaflowaz/'
```

### ✅ Confirmed: Duplicate metadata generation
[Layout.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/layouts/Layout.astro#L36-L42) renders **both** `Metadata` and `Seo`, which both generate OG/Twitter meta tags → duplicates in HTML output.

### ✅ Confirmed: Sitemap lastmod uses `new Date()`
[astro.config.ts line 39](file:///c:/Users/jerem/astro-wind-zf-test/astro.config.ts#L39) — every page gets the build timestamp.

### ✅ Confirmed: Sitemap filter is too narrow
[astro.config.ts line 36](file:///c:/Users/jerem/astro-wind-zf-test/astro.config.ts#L36) — only excludes `/admin` and `/staging`. Does **not** exclude:
- `/form-test` — [indexable test page](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/form-test.astro)
- `/ziaflow` — [GitHub README with placeholder images](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/ziaflow.md)
- `/homes/*`, `/landing/*` — experimental routes
- `/tag/*` — configured as `index: false` in config.yaml but still in sitemap

### ✅ Confirmed: robots.txt lacks sitemap declaration
[public/robots.txt](file:///c:/Users/jerem/astro-wind-zf-test/public/robots.txt) — only `User-agent: *` and `Disallow:`. No sitemap reference.

### ✅ Confirmed: 3 near-duplicate "Web Development in 2026" posts
In [src/data/post-generated/](file:///c:/Users/jerem/astro-wind-zf-test/src/data/post-generated):
1. `web-development-in-2026-...-conversion-ready-websites.mdx` (9.4 KB)
2. `web-development-in-2026-...-high-converting-websites.mdx` (10.6 KB)
3. `web-development-in-2026-...-highconverting-websites.mdx` (10.2 KB)

### ✅ Confirmed: IndexNow key committed
[.env.example line 25](file:///c:/Users/jerem/astro-wind-zf-test/.env.example#L25) — `INDEXNOW_KEY=23ae16e3343c4a4fae1d800cbc6d31f6`

### ✅ Confirmed: Contact API has no HTML escaping or rate limiting
[contact.ts](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/api/contact.ts#L64-L74) — user input interpolated directly into HTML email.

### ✅ Confirmed: Broken links exit 0
[check-links.mjs line 37](file:///c:/Users/jerem/astro-wind-zf-test/scripts/check-links.mjs#L37) — `process.exit(0)` even when broken links found.

### ✅ Confirmed: RSS uses outdated description
[rss.xml.ts](file:///c:/Users/jerem/astro-wind-zf-test/src/pages/rss.xml.ts#L19) — pulls from `METADATA.description` which is the B2B SaaS description.

---

## Corrections & Additions to the Audit

> [!WARNING]
> These items were not caught or insufficiently emphasized in the audit:

1. **ServiceSchema postal code mismatch**: `85302` vs `85032` in LocalBusinessSchema — one is wrong
2. **Unverifiable `aggregateRating` claim**: ServiceSchema claims `ratingValue: 5.0, reviewCount: 50` — this needs evidence or removal
3. **The `site.ts` claim**: "50+ clients trust our Phoenix team" — also unverifiable
4. **Duplicate OG metadata**: The audit mentions this but doesn't prioritize it — both `Metadata.astro` and `Seo.astro` generate `og:title`, `og:description`, `og:image`, `twitter:card`, etc. This means **every page has duplicate social meta tags**
5. **`global-seo-dashboard.mdx`**: Only 102 bytes — likely an empty placeholder in post-generated

---

## Recommended Implementation Order

I can implement all of these changes **right now** in this local checkout. Here's the order I'd follow:

### Phase 1: Quick Wins — Low Risk (Do First)
1. **Delete** `public/llms.txt` (static file)
2. **Fix** `src/pages/llms.txt.ts` — use `getPermalink()`, correct phone, add answer-ready facts, add last-updated date, deduplicate entries
3. **Noindex** `/form-test` — add robots metadata
4. **Remove or redirect** `/ziaflow` — it has placeholder images
5. **Replace** IndexNow key in `.env.example` with placeholder
6. **Fix** `robots.txt` — add `Sitemap:` declaration
7. **Update** `site.ts` — fix placeholder social URLs, remove unverifiable claims
8. **Fix** postal code inconsistency in ServiceSchema

### Phase 2: Metadata & Schema Consolidation — Medium Risk
9. **Refactor `Seo.astro`** — keep only `Organization` + `WebSite` globally, remove `Service`, `FAQPage`, `SearchAction`
10. **Add page-specific schema** — `BlogPosting` for posts, `Service` only on service pages, `FAQPage` only where FAQ exists
11. **Remove duplicate OG/Twitter tags** — make `Metadata.astro` the single source, strip social meta from `Seo.astro`
12. **Unify descriptions** across `config.yaml`, `site.ts`, `llms.txt.ts`, `rss.xml.ts`

### Phase 3: Sitemap & Content Cleanup — Medium Risk
13. **Expand sitemap filter** — exclude `/form-test`, `/ziaflow`, `/tag/*`, `/homes/*`, `/landing/*`
14. **Fix `lastmod`** — remove `new Date()`, use content dates or omit
15. **Consolidate duplicate posts** — pick one "Web Development in 2026" article, archive others
16. **Fix link checker** — `process.exit(1)` for internal broken links

### Phase 4: Security Hardening
17. **HTML-escape** contact form email output
18. **Add basic validation** — max length, email format, honeypot field

### Phase 5: Astro Freeze (Planning Only)
19. **Document** current route inventory
20. **Tag** current state as migration baseline
21. **Do NOT remove Astro** — just stop adding Astro-specific features

---

## Decision Points Before Implementation

> [!IMPORTANT]
> I need your answers on these before starting:

1. **Verified phone number** — Is `+1-480-819-2929` correct?
2. **Verified address** — Is `2822 E Greenway Rd Suite 10 B, Phoenix, AZ 85032` correct? (ServiceSchema uses `85302`)
3. **Canonical description** — Which positioning do you want?
   - *"ZiaFlow builds conversion-focused websites and connected digital systems for Arizona service businesses, healthcare practices, and growing organizations."*
   - Or something else?
4. **Duplicate posts** — Which "Web Development in 2026" variant should survive?
   - `conversion-ready-websites` (9.4 KB — shortest)
   - `high-converting-websites` (10.6 KB — longest)
   - `highconverting-websites` (10.2 KB)
5. **`/ziaflow` route** — Redirect to `/about` or delete entirely?
6. **`/form-test`** — Noindex only, or delete from production?
7. **Aggregate rating claim** — Can you verify 5.0 rating from 50+ reviews? If not, I'll remove it.
8. **Social URLs** — Are these the correct profiles?
   - LinkedIn: `linkedin.com/company/ziaflow`
   - Facebook: `facebook.com/ZiaFlowAZ`
   - Instagram: `instagram.com/ziaflowaz`
   - Twitter/X: What's the actual handle?

---

## Summary

The audit is **well done and actionable**. Every finding I checked matched the source code. The three items it missed (postal code mismatch, unverifiable rating claim, duplicate OG tags) are additions, not contradictions.

I'm ready to begin implementation across all proposals (A–D) as soon as you confirm the decision points above. For Proposal E (Astro decommission), I'll create the documentation and route inventory but won't touch the framework.
