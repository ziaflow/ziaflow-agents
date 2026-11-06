# Astro Analytics & MCP Integration Plan

## Step 1: Repo Analysis & File-Level Plan

### 1. src/components/common/Analytics.astro
- Refactor to use Astro’s env utilities for CLARITY_PROJECT_ID and GA_MEASUREMENT_ID.
- Ensure both Clarity and GA4 scripts are injected, with async/defer and no duplicates.
- Add clear TODOs for where to set IDs.

### 2. src/layouts/Layout.astro
- Confirm <Analytics /> is included in <head>.
- Ensure no duplicate analytics scripts elsewhere.

### 3. src/utils/analytics-loader.ts
- Update to support env-based IDs and browser-only execution.

### 4. .env.example
- Add placeholders for CLARITY_PROJECT_ID and GA_MEASUREMENT_ID.

### 5. .vscode/mcp.json (or similar)
- Prepare for Clarity MCP server config (reference env variable for API token).

---

**Next:** Proceed to Step 2 (Astro instrumentation) after review.
