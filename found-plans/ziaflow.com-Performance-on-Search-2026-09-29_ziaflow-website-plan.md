# ZiaFlow Updated Website Plan

**Prepared:** October 14, 2026
**Basis:** Clarity (90 days), GA4 (28 days), Semrush (domain, backlink, site audit, position tracking), competitor page and SERP reviews (DAS Technology, Exquisite Software, TeamLogic IT, Strive Enterprise, Rocket WebX), and research on HIPAA, AI-search citation and form design.

> Items marked **[VERIFY]** need a fact from the ZiaFlow team before publishing. Do not publish claims that cannot be supported.

---

## 1. Goals and Constraints

| Goal | Measure |
|---|---|
| Convert existing visitors reliably | Successful contact form submissions (GA4 key event) |
| Win the Phoenix-area medical and dental voice AI audience | Tracked intent keywords in top 10, qualified inquiries |
| Earn visibility in local search and AI answers | Organic sessions, monthly AI-citation spot checks |
| Build proof and trust | Google review count, published case studies |

**Constraints**
- Voice AI claims (HIPAA, BAA, practice-management integrations) must match what ZiaFlow can deliver today **[VERIFY]**.
- No guarantees of rankings, leads or revenue.
- No collection of patient health information through the website.

---

## 2. What the Data Says

| Source | Finding | Implication |
|---|---|---|
| Clarity | Form error message was the top click (12); HIPAA voice AI card 11; blog cards about 1 each | Fix the form first; demand is on voice AI |
| GA4 | About 173 users and 36 key events in 28 days; Contact page converts; 5 organic sessions; likely internal and bot traffic | Clean tracking before judging content |
| Semrush (ZiaFlow) | 0 estimated organic traffic, 9 keywords, Authority Score 4, Site Health 87% (16 errors, 33 warnings), tracked terms are generic one-word phrases | Replace tracked keywords; fix audit errors |
| Semrush (backlinks) | Overview shows 1.5K referring domains; the Dec 2025 audit showed 38 (31.6% toxic) | Likely a spam wave; re-run the audit |
| Competitors | Sytepoint leads with 32 estimated visits and 318 keywords; most others show 0 | The local field is weak; focused content can lead |
| SERPs | Dental voice AI is crowded with vendors showing PMS integrations and $99-$299/mo pricing; "Astro web development Phoenix" has one clear local rival | Differentiate on custom, local and trust content |

---

## 3. Audience and Positioning

**Primary:** Phoenix-area dental and medical practice owners and practice managers.
**Secondary:** Home service businesses losing after-hours calls.
**Tertiary:** Small businesses needing a fast Astro website.

**Positioning to test:** Engineering-led, HIPAA-aware voice AI and automation for local practices, built around your workflow and owned by you **[VERIFY]**.

HIPAA reality to reflect in copy: an AI receptionist that handles patient information acts as a business associate, so a signed BAA is required, including with sub-processors such as the LLM, telephony and hosting providers.

---

## 4. Site Architecture

```
/                                   Home (voice AI first)
/voice-ai/                          Hub: AI voice receptionist for practices
  /voice-ai/dental-practices/       Dental landing page
  /voice-ai/medical-practices/      Medical landing page
  /voice-ai/hipaa/                  HIPAA, BAA and data handling (plain language)
  /voice-ai/pricing/                Honest price ranges and what is included
/automation/                        Workflow and lead-response automation
/web-development/                   Astro web development in Phoenix
/tools/missed-call-calculator/      Lead magnet
/case-studies/                      Only real, approved projects
/blog/                              Buyer-question posts
/faq/                               Visible Q&A (not schema-dependent)
/about/                             Team, credentials, partners
/contact/                           Short form (see section 7)
/start/                             Optional longer intake for ready buyers
```

**Rules**
- One hub per pillar; every supporting post links to its hub and to Contact.
- No city pages until each can carry a named local client and unique content (start with two or three at most).
- Internal links use the final URL form (see section 8).

---

## 5. Page Specifications

### 5.1 Home
- Hero: outcome-led headline for practices (missed calls, front desk load), one primary call to action.
- Sections in order: problem, approach, proof, process, FAQ preview, form.
- Move the HIPAA voice AI card above the fold (highest Clarity interest).
- Remove or source unverifiable stats (for example "150% Avg. Lead Growth", "50+ Arizona Clients") **[VERIFY]**.
- Update the footer year and make the Phoenix address consistent (85302 vs 85023 currently differ) **[VERIFY]**.

### 5.2 Voice AI hub and landing pages
- Answer-first opening (40-60 words) defining what the service does and for whom.
- Question-style H2s: How does it work? What happens to emergency calls? Is it HIPAA compliant? What does it cost? When is it not a fit?
- A comparison table with real text in every cell (not icon-only).
- Integrations section listing only systems that are actually built **[VERIFY]**.
- Risk reversal: a pilot, fixed-scope start or free missed-call audit instead of a ranking or lead guarantee.

### 5.3 HIPAA page
- Plain-language explanation of BAAs, encryption, access controls, audit logging, data retention and call recordings.
- State exactly what ZiaFlow signs and provides **[VERIFY]**; have counsel review before publishing.

### 5.4 Pricing
- Ranges and what drives them, even if final quotes are custom. Competitors publish visible price anchors; hiding yours increases form friction.

### 5.5 Astro web development (Phoenix)
- Own Lighthouse scores with dates; client scores only with permission.
- Honest "when Astro is not the right fit" section.
- Ownership and maintenance terms stated plainly.

### 5.6 Missed-call calculator
- Inputs: monthly inquiries, average response time, average job value.
- Use the Harvard Business Review study accurately: 2,241 companies audited; firms responding within an hour were nearly seven times as likely to qualify a lead as firms waiting one more hour.
- Fires GA4 event `calculator_completed`; optional email capture for a PDF breakdown.

### 5.7 Case studies
- Publish only with a real client, approved metrics and a named stack. Until then, show process and live demo instead.

---

## 6. Content Plan (90 Days)

| Weeks | Deliverables |
|---|---|
| 1-2 | Foundations in sections 7-9 complete |
| 3-4 | Voice AI hub; "How to evaluate an AI receptionist: 10 questions to ask any vendor" |
| 5-8 | HIPAA/BAA post; missed-call calculator and supporting post; Astro Phoenix page |
| 9-12 | "Build vs. buy" post; "What does an AI receptionist cost?"; home services after-hours post; refresh the conversion checklist post |

**Post standards:** answer-first opening, question headings, a statistic or example every 150-200 words with a source, named author with credentials, quarterly refresh, a link to the hub, and one call to action.

---

## 7. Forms

**Contact form (short, on every conversion path)**

| Field | Required |
|---|---|
| Name | Yes |
| Work email | Yes |
| Phone | No (explain why you ask) |
| What do you need help with? (dropdown) | Yes |
| Short note (with line: do not include patient information) | No |

- Button text: "Request my audit" or "Book a 20-minute consult" (not "Submit Inquiry").
- Inline validation and human error messages; keep the visitor's input on failure.
- Failure state offers retry plus a mailto link.
- Write the submission to a database first (for example Supabase), then send the email, so a failed email never loses a lead.
- Add spam control (honeypot or reCAPTCHA).
- Separate consent for contact and for marketing; counsel review the wording.
- Success state: on-screen confirmation, email receipt and booking link.

**Optional intake (`/start/`)**: multi-step form for qualified leads only, after a first conversation. Step 1 asks for basics only; avoid health details.

**Fix first:** reproduce the current "Submission failed" error in the network tab and server logs and identify the cause (CORS, validation, rate limit or email delivery).

---

## 8. Technical SEO and Performance

- Internal links point to final URLs (trailing-slash form if that is canonical); use 301 for permanent normalization.
- Fix audit errors from the Semrush Site Audit (16 errors, 33 warnings); review the 404 URLs seen in GA4.
- One `@graph` of schema with distinct IDs: Organization or ProfessionalService (with `areaServed`, `sameAs`, real contact details), WebSite, BreadcrumbList, and Service on each service page. Only claim schema that is implemented.
- FAQPage markup is optional; Google ended FAQ rich results in May 2026. Keep Q&A visible in the HTML.
- Comparison tables use text (or visually hidden text) in every cell.
- Accordions use native `<details>` or `aria-expanded` and `aria-controls`.
- Font fallback metrics, hero image with `fetchpriority="high"`, responsive WebP, lazy loading below the fold.
- Check mobile performance first (GA4 flagged very high mobile bounce on a small sample).
- Load analytics scripts only after consent allows it.

---

## 9. Analytics and Measurement

**GA4**
- Add an internal-traffic filter and exclude known bots.
- Keep key events to: `form_submit_success`, booking click, phone or email click, `calculator_completed`. Remove `form_start` and similar events from key events.
- Add `form_submit_error` as a regular event (not a key event).
- Use UTM parameters on all outbound and ad links.

**Clarity:** review mobile recordings of the form and the homepage hero.

**Semrush**
- Replace tracked keywords ("automation", "digital", "marketing", "google") with 15-20 intent phrases, for example: AI voice receptionist for dentists Phoenix; AI receptionist medical practice Arizona; custom software development Phoenix; workflow automation Phoenix; Astro web development Phoenix; WordPress to Astro Phoenix.
- Re-run the Backlink Audit; check Search Console's Manual Actions report. Disavow only if a manual action for unnatural links appears.
- Refresh the On-Page SEO Checker (last run June 2026).

**Monthly scorecard**

| Metric | Source |
|---|---|
| Successful form submissions | GA4 |
| Organic sessions | GA4 |
| Tracked keywords in top 10 | Semrush Position Tracking |
| Google review count | Google Business Profile |
| Appears in AI answers for target questions | Manual check (Perplexity, ChatGPT, Google AI Overview) |

---

## 10. Trust and Authority

- Ask existing clients for Google reviews (target 20+ with real names).
- Build Clutch, The Manifest and Semrush Agency Partners profiles.
- Pursue real links: Arizona chambers, partner pages (Microsoft for Startups, Superhuman), local business directories, client sites.
- Do not buy links. Treat spam backlinks as noise unless Search Console reports a manual action.
- Source or remove stats in existing posts (for example "544% ROI", "120% more leads").

---

## 11. Timeline and Ownership

| Phase | Work | Done when |
|---|---|---|
| Weeks 1-2 | Fix form; GA4 filters and key events; audit errors; Semrush keywords; schema cleanup; consistent address and footer | Form submits reliably; clean GA4 data |
| Weeks 3-4 | Voice AI hub, HIPAA page, evaluation post; reviews and directory profiles | Hub live; review requests sent |
| Weeks 5-8 | Calculator, pricing page, Astro Phoenix page, supporting posts | Calculator event firing in GA4 |
| Weeks 9-12 | Remaining posts; first case study if a client approves; AI-citation checks | Four or more posts linked to the hub |

---

## 12. Open Questions

1. Does ZiaFlow's voice AI sign BAAs, and with which sub-processors?
2. Which practice-management systems does it actually integrate with?
3. Is there a client who can approve a case study with real metrics?
4. What is the correct Phoenix address and postal code for public listings?
5. Which pricing ranges can be published?
6. Who owns each task above?

---

## Appendix: Competitor Takeaways

| Competitor | Take | Avoid |
|---|---|---|
| DAS Technology | Pain-point navigation; free assessment tools; AI-search positioning | Unverifiable stats |
| Exquisite Software | Visible pricing guarantee; case studies with metrics and stacks | Broad, generic service list; automated-looking blog |
| TeamLogic IT | Problem-solution-proof landing page; compliant form consent | Thin proof and generic copy |
| Strive Enterprise | Productized, named offer; short first call | Inconsistent numbers; implied fake locations |
| Rocket WebX | Buyer-question blog posts; visible pricing; honest "when not to" content; clean performance markup | Templated city pages; empty schema fields; icon-only comparison table |
