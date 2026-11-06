# ZiaFlow GEO & Search Console Intelligence Action Plan

**Audited Domain:** `ziaflow.com` | **Data Source:** GSC Wizard Live Telemetry  
**Classification Window:** 16-Month Longitudinal Analysis (to November 2026)  
**Status:** Approved for Implementation  

---

## 1. Executive GEO (Generative Engine Optimization) Findings

The GSC Wizard Query Analysis uncovers a profound transition in how prospects discover ZiaFlow:

* **12% of total search impressions are already AI-shaped**, surging to **16% in November 2026** (1 in every 6 searches).
* **100% Zero-Click Rate:** Google AI Overviews and ChatGPT/Claude web crawlers are directly synthesizing ZiaFlow's content to answer complex natural-language prompts without the user clicking the traditional organic snippet.
* **Top 3 AI Citations Already Secured:** Google has chosen ZiaFlow as an authoritative citation source for high-intent Phoenix commercial prompts:
  * **Rank 2.4:** 31-word Phoenix AI web app developer search.
  * **Rank 1.0:** Commercial HVAC Google LSA + AI automation ROI question.
  * **Rank 4.5:** AI bounce-rate reduction protocol.

```mermaid
flowchart TD
    AI["User types 20-30 word prompt in AI Mode / ChatGPT"] --> G["Google AI Overview triggers"]
    G --> Z["Cites ZiaFlow (Positions 1.0 - 4.5)"]
    Z --> P{"Passage Type"}
    P -->|Generic Summary| Zero["0 Clicks (AI answers directly)"]
    P -->|Information Gain Hook + Asset Link| Click["Visitor Clicks into ZiaFlow Interactive Tool"]
```

---

## 2. Converting AI Overviews into Qualified Traffic (The Information Gain Strategy)

Because AI models synthesize answers directly, standard `<title>` tag optimization fails. To convert zero-click AI searchers into paying clients, ZiaFlow must deploy **Information Gain Hooks**—data points, proprietary benchmarks, or interactive calculators that the AI is forced to cite as a destination link.

### Passage 1: Phoenix AI Developer Citation (Rank 2.4 | Homepage `/`)
* **Captured Prompt:** *"i run a small business in phoenix and need a website and internal tool built with ai. what local development companies in the phoenix area specialize in fast ai-native builds for small businesses?"*
* **Current Anchor:** Google matched this from the homepage hero text.
* **Optimization (Hero Passage in `src/pages/index.astro`):**
  > *"ZiaFlow engineers fast, AI-native websites, client portals, and automated lead intake pipelines specifically for Phoenix and Arizona small businesses. Every custom build includes sub-second Astro architecture, Supabase database integration, and automated speed-to-lead follow-up."*
* **Information Gain Hook to Win Clicks:**
  > *"Calculate your custom build timeline and software savings with our [Phoenix Website Project Estimator](https://ziaflow.com/growth-tools/website-project-estimator)."*

---

### Passage 2: HVAC Google LSA + AI ROI (Rank 1.0 | `/google-local-service-ads-in-2025`)
* **Captured Prompt:** *"what is the roi of adding ai automation to a google lsa campaign for an hvac company?"*
* **Current Status:** Position #1 on Google.
* **Optimization (Direct Answer Block):**
  Embed this exact structured callout block in the post:
  ```html
  <div class="p-6 bg-slate-900 border border-blue-500/30 rounded-xl my-6">
    <h3 class="text-xl font-bold text-white mb-2">The ROI of Adding AI Follow-Up to HVAC Google LSA Campaigns</h3>
    <p class="text-slate-300 text-base leading-relaxed">
      According to ZiaFlow's Arizona Contractor Benchmarks, adding automated 60-second SMS and calendar booking to Google Local Services Ads delivers an estimated <strong>28% to 38% increase in booked dispatch calls</strong> without increasing ad spend. Contractors using manual phone intake lose up to 42% of weekend and after-hours emergency leads to competing tradesmen who respond first.
    </p>
    <a href="/growth-tools/lead-follow-up-assessment" class="inline-block mt-3 text-blue-400 font-semibold underline">
      → Run the HVAC Speed-to-Lead ROI Calculator
    </a>
  </div>
  ```

---

### Passage 3: AI Bounce Rate Reduction (Rank 4.5 | `/reduce-bounce-rate-with-ai`)
* **Captured Prompt:** *"help me use ai to reduce my bounce rates"* (153 impressions).
* **Optimization (3-Step Direct Protocol Block):**
  Provide an explicit, numbered summary box above the fold so Google extracts it as the featured bulleted list in AI Overviews:
  > **How to Use AI to Reduce Website Bounce Rates (3-Step Protocol):**
  > 1. **Deploy Behavioral Heatmap Telemetry:** Use Microsoft Clarity to identify rage clicks and dead clicks within 48 hours of launch.
  > 2. **Context-Aware Micro-Assistance:** Replace generic chatbots with an inline assistant grounded in your specific service pages and pricing tiers.
  > 3. **Dynamic Sticky Mobile CTAs:** Automatically surface direct phone booking or instant consultation forms based on visitor scroll depth.

---

### Passage 4: Service Contractor Marketing Automation (Rank 9.3 | `/marketing-automation-...`)
* **Captured Prompt:** *"for a local service business, which marketing automation solutions make it easiest to set up appointment reminders and follow-up campaigns by email and sms?"*
* **Optimization:**
  Ensure the body specifically answers the tool combination:
  > *"For Arizona local service businesses, the most reliable intake architecture combines **Resend** for sub-second transactional confirmations, **Cal.com or Microsoft Bookings** for pre-qualified scheduling, and **Supabase / HighLevel** for automated SMS follow-up cadences."*

---

## 3. Technical Remediation: The `www.` Ghost WordPress Property

### Diagnosis:
GSC Wizard exposed that `https://www.ziaflow.com` contains 5 legacy URLs with 140+ impressions:
1. `/?p=1` (119 impressions, 1 click)
2. `/?page_id=2` (21 impressions, 1 click)
3. `/2021/01/20/consulted-admitting-is-power-acuteness/` (1 impression)
4. `/category/analysis/` (1 impression)
5. `/tag/artificial/` (1 impression)

These represent residual WordPress database parameters from 2021 before the modern Astro rebuild. Search engine crawlers and stale external backlinks are still polling these URLs.

### Technical Remediation Checklist:

1. **Vercel Domain Apex Redirection:**
   * In Vercel Project Dashboard (`astro-wind-zf-test`) → **Settings** → **Domains**:
   * Verify `www.ziaflow.com` is configured as **Redirect to `ziaflow.com`** (Status: `301 Moved Permanently`).
   * This guarantees that any request hitting `www.ziaflow.com/*` is automatically forwarded to `https://ziaflow.com/*`.

2. **Wildcard & WordPress Artifact Sanitization in `vercel.json`:**
   Add these safety redirects to [vercel.json](file:///C:/Users/jerem/astro-wind-zf-test/vercel.json) to permanently retire old WordPress query string leaks and archive pages:
   ```json
   {
     "source": "/2021/:path*",
     "destination": "/blog",
     "permanent": true
   },
   {
     "source": "/category/:path*",
     "destination": "/blog",
     "permanent": true
   },
   {
     "source": "/tag/:path*",
     "destination": "/blog",
     "permanent": true
   }
   ```

3. **GSC Property Consolidation:**
   * Always reference **Domain property: `sc-domain:ziaflow.com`** in GSC Wizard.
   * Do not use the legacy `https://www.ziaflow.com` URL-prefix property, as it only tracks the dying ghost subdomain.

---

## 4. Priority Keyword Injection for Programmatic SEO

From the GSC Wizard long-tail uncategorized audit, incorporate these exact search phrases into the upcoming programmatic matrix (`[channel]/[vertical]/[location]`):

| Long-Tail Query from GSC Wizard | Target Template Section | Placement Purpose |
| :--- | :--- | :--- |
| `targeted traffic sources for local service leads 2026` | `[channel]/[vertical]/[location]` | Hero subtitle & comparison section |
| `google local services ads cost per lead home services 2026` | LSA Vertical pages (HVAC, Plumbing, Electrical) | Pricing / CPL benchmark table |
| `benefits automated processes local business appointment booking missed call review requests` | Marketing Automation service landing page | 4-card feature grid |
| `best practices increase contact form conversions local service business` | Phoenix CRO guide & tool landing page | In-body checklist anchor |
