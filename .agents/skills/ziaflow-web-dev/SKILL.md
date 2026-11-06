---
name: ziaflow-web-dev
description: Technical development, Supabase management, and testing workflows for the Ziaflow website (AstroWind stack).
---

# Ziaflow Web Development Skill

This skill governs development and automated testing for `C:\Users\jerem\astro-wind-zf-test`.

## Technical Stack
- **Framework:** Astro 4+ with TypeScript
- **Styling:** Tailwind CSS
- **Database & Auth:** Supabase (PostgreSQL)
- **Testing:** Playwright E2E
- **Deployment:** Vercel & Netlify

## Website status and connection checks

- Treat supplied GitHub, Vercel and live-site URLs as verification targets, not permission to edit or deploy. Use GitHub for source evidence, Vercel for deployment evidence and live tests for production behavior.
- Perform available read-only checks before handing verification to a teammate. Distinguish authenticated access, resource permissions, deployment readiness and end-to-end behavior; none proves the next layer.
- Report only new evidence in shared discussion updates; do not repeat established status or expose private conversation content.
- Follow [Production status verification](references/production-status.md) for the command sequence and evidence boundaries.

## Standard Operating Procedures
1. **Component Modification:**
   - Follow AstroWind component paradigms under `src/components/widgets/`.
   - Ensure responsive design classes and dark/light mode compatibility.
2. **Supabase Schemas:**
   - Write declarative SQL migrations in `supabase/migrations/`.
   - Never run raw destructive SQL without staging verification.
3. **Quality Gate:**
   - Run `npm run check` and `npx playwright test` before committing changes.
   - Limit test runs to 1 attempt per failure diagnosis. Never loop failed test suites.

## Multi-Agent Delegation & Bridge (Cloud/Mobile to Local Antigravity)

When operating from a mobile client (Telegram/Slack) or on a resource-constrained host (e.g. GCP `e2-micro` with 1GB RAM), do NOT run heavy CPU/memory workloads such as full Astro builds or Playwright browser suites directly on the gateway VM.

Instead, dispatch heavy tasks to Antigravity's local task queue:

```bash
node scripts/hermes-bridge.mjs enqueue \
  --title "Audit and repair broken links" \
  --prompt "Run 'npm run check:links', inspect broken-links.log, and apply fixes to affected routes." \
  --model flash \
  --priority normal \
  --category web-engineer
```

To inspect pending tasks or poll progress:
```bash
node scripts/hermes-bridge.mjs status --json
```

To trigger the next pending task locally:
```bash
node scripts/hermes-bridge.mjs dispatch
```
