# Fix SEO Dashboard Configuration

## Goal Description

Resolve the "Setup Required" error on the SEO Dashboard by correcting the environment variable configuration and replacing hardcoded placeholders with environment variables.

## Proposed Changes

### Configuration

#### [MODIFY] [.env](file:///c:/Users/jerem/marketing-lens/.env)

- Fix `GOOGLE_APPLICATION_CREDENTIALS_JSON` format (remove extra braces).
- Add `GA4_PROPERTY_ID`.
- Add `NEXT_PUBLIC_SITE_URL`.

### Codebase

#### [MODIFY] [page.tsx](file:///c:/Users/jerem/marketing-lens/src/app/dashboard/seo/page.tsx)

- Replace `'https://example.com'` with `process.env.NEXT_PUBLIC_SITE_URL`.
- Replace `'YOUR_PROPERTY_ID'` with `process.env.GA4_PROPERTY_ID`.

## Verification Plan

### Automated Verification

- Use `browser_subagent` to visit `/dashboard/seo` and verify the error message is gone (or at least changed to "No data" if credentials are valid but data is empty).
