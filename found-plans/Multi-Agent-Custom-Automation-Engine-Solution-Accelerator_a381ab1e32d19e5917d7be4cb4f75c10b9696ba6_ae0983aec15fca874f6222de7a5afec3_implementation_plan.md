Þ# Implementation Plan - SEO Tool Migration

## Goal Description

Migrate the mock TypeScript tools from `seo-agent-export` to functional Python tools for the Azure AI Agent Service. This involves implementing real API connections for Google Analytics 4 (GA4) and Google Search Console (GSC), and creating a web scraper for SEO analysis.

## User Review Required

> [!IMPORTANT] > **API Keys Required**: The user must configure `GOOGLE_APPLICATION_CREDENTIALS_JSON` and `GOOGLE_ANALYTICS_PROPERTY_ID` in their `.env` file for these tools to work.

## Proposed Changes

### Backend Tools (`src/backend/kernel_tools`)

#### [NEW] [google_analytics_tool.py](file:///c:/Users/jerem/Multi-Agent-Custom-Automation-Engine-Solution-Accelerator/src/backend/kernel_tools/google_analytics_tool.py)

- Implement `fetch_analytics_data` using `google-analytics-data` library.
- **Inputs**: `property_id`, `start_date`, `end_date`, `metrics` (sessions, bounce rate, etc.).
- **Output**: JSON string of analytics data.

#### [NEW] [google_search_console_tool.py](file:///c:/Users/jerem/Multi-Agent-Custom-Automation-Engine-Solution-Accelerator/src/backend/kernel_tools/google_search_console_tool.py)

- Implement `fetch_search_performance` using `google-api-python-client`.
- **Inputs**: `site_url`, `start_date`, `end_date`.
- **Output**: JSON string of clicks, impressions, CTR, and position.

#### [NEW] [seo_scraper_tool.py](file:///c:/Users/jerem/Multi-Agent-Custom-Automation-Engine-Solution-Accelerator/src/backend/kernel_tools/seo_scraper_tool.py)

- Implement `analyze_page` using `beautifulsoup4` and `requests`.
- **Checks**:
  - Missing Meta Description
  - Multiple H1 tags
  - Missing Alt text
  - Broken links (basic check)

#### [MODIFY] [seo_tools.py](file:///c:/Users/jerem/Multi-Agent-Custom-Automation-Engine-Solution-Accelerator/src/backend/kernel_tools/seo_tools.py)

- Remove placeholder methods and import/register the new specialized tool classes.

## Verification Plan

### Automated Tests

We will create a new test file `src/backend/tests/test_seo_tools.py` to verify the tools.

1.  **Mock Test**: Verify that the tools handle missing credentials gracefully (returning a clear error or mock data if configured).
2.  **Integration Test (Manual Trigger)**:
    - Run a script that calls `fetch_analytics_data` with the user's credentials.
    - **Command**: `python src/backend/tests/manual_test_seo.py`

### Manual Verification

1.  Configure `.env` with valid Google Cloud credentials.
2.  Run the manual test script.
3.  Verify that real data (not hardcoded 1000 sessions) is returned.
Þ*cascade08"(a381ab1e32d19e5917d7be4cb4f75c10b9696ba62gfile:///c:/Users/jerem/Multi-Agent-Custom-Automation-Engine-Solution-Accelerator/implementation_plan.md:Pfile:///c:/Users/jerem/Multi-Agent-Custom-Automation-Engine-Solution-Accelerator