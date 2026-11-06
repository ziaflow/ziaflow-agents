# Real Client Data Implementation Plan

## Goal Description

Enable the dashboard to display real data from Google Search Console and Analytics for specific clients, instead of mock data.

## Proposed Changes

### Data Layer

#### [MODIFY] [data.ts](file:///C:/Users/jerem/marketing-lens/src/lib/data.ts)

- Update `Client` type:
  ```typescript
  type Client = {
    // ... existing fields
    siteUrl?: string; // For GSC and PSI
    ga4PropertyId?: string; // For GA4
  };
  ```
- Add a template "My Website" client to the `clients` array.

### UI Components

#### [MODIFY] [page.tsx](file:///C:/Users/jerem/marketing-lens/src/app/dashboard/clients/[clientId]/page.tsx)

- Check if the client has `siteUrl` and `ga4PropertyId`.
- If yes:
  - Call `getSearchConsoleData`, `getAnalyticsData`, and `getPageSpeedData`.
  - Transform the real data to match the `KpiCard` and `PerformanceChart` formats.
- If no:
  - Use existing `getClientData` mock logic.

## Verification Plan

### Manual Verification

- **Edit Code**: User will update `src/lib/data.ts` with their actual URL and Property ID.
- **Navigate**: Go to `/dashboard/clients/my-website`.
- **Verify**: Check that the numbers match their actual Google Analytics/Search Console data (or at least look "real" and not random).
