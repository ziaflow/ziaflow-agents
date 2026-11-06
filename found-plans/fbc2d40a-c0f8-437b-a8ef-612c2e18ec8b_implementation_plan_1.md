- **Design**: Enhance form styling and `HeroText`.
- **Schema**: Add `ContactPage` JSON-LD schema.

## Verification Plan

### Automated Verification

- **Build Check**: Run `npm run build` to ensure no errors with new config or deleted files.
- **Sitemap Check**: Inspect `dist/sitemap-0.xml` (after build) to verify:
  - `https://www.ziaflow.com/` is present.
  - Deleted pages (`/homes/...`) are NOT present.
- **Robots.txt Check**: Inspect `dist/robots.txt` (after build) to verify it exists and points to sitemap.

### Manual Verification

- **Browser Preview**:
  - Open Home, About, Contact pages.
  - Verify layout, spacing, and responsiveness.
  - Check Page Source to verify JSON-LD schema is present in `<head>`.
  - Verify `http://localhost:4321/llms.txt` is accessible.
