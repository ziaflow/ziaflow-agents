# AI Visibility and SEO Optimization

Address the "AI Bot Blocking" issue and improve search engine signals to ensure ZiaFlow is correctly cited and ranked.

## Proposed Changes

### 1. Unblock AI Bots & Configure Robots.txt

Explicitly allow AI search crawlers and manage indexing rules.

#### [MODIFY] [astro.config.ts](file:///c:/Users/jerem/astro-wind-zf-test/astro.config.ts)

- Configure `robotsTxt` integration with explicit `allow` rules for:
  - `GPTBot`, `ChatGPT-User`, `OAI-SearchBot`
  - `Google-Extended` (for Gemini)
  - `Bingbot`, `Claude-Web`
- Ensure sitemap is correctly linked.

#### [DELETE] [robots.txt](file:///c:/Users/jerem/astro-wind-zf-test/public/robots.txt)

- Remove the static `public/robots.txt` to avoid conflicts with the `astro-robots-txt` integration.

### 2. Manage Indexing for Blog Utilities

#### [MODIFY] [config.yaml](file:///c:/Users/jerem/astro-wind-zf-test/src/config.yaml)

- Change `apps.blog.category.robots.index` to `false`.
- Ensure `apps.blog.tag.robots.index` remains `false`.

### 3. Strengthen Brand Entity Signals & Schema

#### [MODIFY] [Seo.astro](file:///c:/Users/jerem/astro-wind-zf-test/src/components/Seo.astro)

- Add "ZiaFlow" and "Phoenix, Arizona" to more OpenGraph and Schema fields.
- Use `nosnippet` tags selectively if needed (as per recommendation).

### 4. Canonical Tags & Redirects

#### [MODIFY] [astro.config.ts](file:///c:/Users/jerem/astro-wind-zf-test/astro.config.ts)

- Add redirects for known broken blog URLs or set up a pattern for common legacy paths.

## Verification Plan

### Automated Tests

- Run `npm run check` to verify build integrity.
- Use a local `robots.txt` checker to verify the output.

### Manual Verification

- Inspect the `<head>` of generated pages for correct `canonical` and `robots` meta tags.
- Verify `robots.txt` output after build.
