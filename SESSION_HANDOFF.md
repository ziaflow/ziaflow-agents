# Session Handoff & Discovery Summary

## 1. What Was Discovered & Copied
* **Full C:\ Search for Skills, Plans & Agents**:
  * Scanned `C:\` (excluding OS/system binaries and temporary cache directories) for files matching skills, plans, and agent definitions (`.md`, `.txt`, `.pdf`, `.json`, `.yaml`, `.yml`).
  * **Destination Directory**: `C:\Users\jerem\Agents\found-agents-skills-plans\`
  * **Total Files Collected**: **5,603 files** (including skill definitions, playbooks, runbooks, architecture specs, and plan cards).
  * **Dedicated Plans Directory**: `C:\Users\jerem\Agents\found-plans\` (600 files copied earlier with `manifest.txt`).

## 2. Discovered Skill Libraries in Repo (`c:\Users\jerem\Agents`)
* **Marketing & Growth Skills** (`agent-plugins/agent skills/marketingskills/skills/`):
  * **SEO / Content**: `ai-seo`, `content-strategy`, `copy-editing`, `copywriting`, `programmatic-seo`, `schema`, `seo-audit`, `site-architecture`.
  * **Acquisition / Outbound**: `ads`, `ad-creative`, `cold-email`, `prospecting`, `directory-submissions`, `influencer-marketing`, `launch`, `lead-magnets`.
  * **Conversion / Growth**: `ab-testing`, `analytics`, `attribution`, `churn-prevention`, `cro`, `customer-research`, `marketing-loops`, `marketing-psychology`, `onboarding`, `paywalls`, `popups`, `pricing`, `referrals`, `signup`.
  * **Strategy**: `competitors`, `competitor-profiling`, `marketing-council`, `marketing-ideas`, `marketing-plan`, `product-marketing`, `revops`, `sales-enablement`.
* **Agent Framework & SDK Skills** (`agent-plugins/`):
  * TypeScript / JS (`agents-sdk-typescript`, `agents-sdk-typescript-debugging`, `agents-sdk-typescript-otel`, `bf-to-agents-sdk-typescript-migration`).
  * .NET (`agents-sdk-dotnet`, `agents-sdk-dotnet-activityhandler-migration`, `agents-sdk-dotnet-debugging`, `agents-sdk-dotnet-otel`).
  * Python (`agents-sdk-python-otel`).
  * Provisioning (`agents-sdk-provision`).
* **ZiaFlow Custom Skills** (`ziaflow-hermes/skills/`):
  * `analytics-growth-monitor`, `circuit-breaker`, `close-crm-sync`, `customer-io-journeys`, `superhuman-triage`, `ziaflow-web-dev`.

## 3. Existing Hermes Profiles (`AppData\Local\hermes\profiles\`)
1. **`copywriter`**: Copywriting Bot (emails, texts, website, SEO).
2. **`seo-bot`**: SEO Bot Zia (SEO for ziaflow.com).
3. **`coordinator`**: Coordinates priorities, task owners, and handoffs.
4. **`analytics-monitor`** *(symlinked to ZiaFlow)*: Analytics & performance tracking.
5. **`sales-leads`** *(symlinked to ZiaFlow)*: Inbound pipeline & lead handling.
6. **`inbox-superhuman`** *(symlinked to ZiaFlow)*: Inbox triage & communications.
7. **`web-engineer`** *(symlinked to ZiaFlow)*: Technical development & testing.
8. **`triage`** *(symlinked to ZiaFlow)*: Lightweight inbound triage.

## 4. Pending / Next Steps for New Chat
1. **Enable Skills on Existing Agents**:
   * E.g. Enable `marketing-psychology`, `copy-editing`, `cold-email` on `copywriter`.
   * E.g. Enable `ai-seo`, `programmatic-seo`, `schema`, `seo-audit` on `seo-bot`.
   * E.g. Enable `prospecting`, `cold-email`, `sales-enablement` on `sales-leads`.
2. **Create New Dedicated Profiles**:
   * E.g. `cro-specialist`, `growth-marketer`, or specialized SDK engineering agents.
3. **Triage / Organize Collected Files**:
   * Filter the 5,603 files in `C:\Users\jerem\Agents\found-agents-skills-plans` into curated agent bundles.
