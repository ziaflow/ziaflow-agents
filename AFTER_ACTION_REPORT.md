# After-action report: SEO, analytics, lead generation and agent readiness

## Scope
Continue independent verification; park blockers rather than stop the entire effort. Google Tag configuration was handled manually by the user and is excluded from further changes. No new dependencies, production submissions, deployments or scheduled agents were introduced in this review pass.

## Completed and verified

### Historical analytics reconciliation (ZIA-28)
- Aligned date window Oct 14–Nov 11, 2026: final GSC web totals 1 click, 679 impressions, CTR 0.147%, average position 21.088. GA4 google / organic reported 3 sessions on ziaflow.com: 1 on Oct 15, 2 on Nov 2.
- GA4 report timezone America/Los_Angeles; GSC daily dates use Pacific. Clicks and sessions are different definitions; equality is not an acceptance criterion.
- Original spike dates inspected with a single-range GA4 date-filtered report, 5 rows matching rowCount 5:
  - Oct 24: localhost Direct 68 sessions / 5 engaged; ziaflow.com Direct 54 / 1. Localhost represents 55.7% of these reported sessions.
  - Oct 14: localhost Direct 6 / 4; ziaflow.com Direct 8 / 2 and Referral 1 / 1.
- Historical local/QA contamination is evidenced. Remaining production Direct sessions are unexplained, not proven bots. No historical data removed.

### Live SEO and lead-page HTTP checks (ZIA-31)
- 11 URL requests completed with final HTTP 200: homepage, SEO/automation/PPC services, contact, local-visibility-check, website-project-estimator, thank-you, call-booked, legacy article URL and HTTP homepage.
- Checked pages contain titles, descriptions, viewport metadata, one H1 and one canonical. Confirmation pages return noindex,nofollow.
- HTTP homepage resolves to HTTPS. Legacy high-converting-websites article resolves to the conversion-ready-websites canonical.
- Final GSC page data Nov 7–11: PPC 78 impressions / 0 clicks / position 69.51; SEO 1 impression / position 81; automation 1 impression / position 1. These small samples predate Nov 13 updates and do not measure their effect.
- Raw HTTP audit: C:/Users/jerem/AppData/Local/hermes/cache/scratch/seo-live-audit.json. HTTP parsing is not mobile/browser interaction or visual/accessibility QA.

### Offline verification
- `node --test tests/google-metrics-sync.test.mjs tests/sync-all-metrics.test.mjs tests/entity-trust.test.mjs tests/redirects-and-404.test.mjs`: 19 passed, 0 failed, exit 0. Sync tests use injected mock providers; no production-ingestion success claimed.
- Earlier tracking suite: 39 passed, 0 failed. Actual confirmation-page scripts reproduced unverified conversion-labelled events on direct navigation without receipts.
- Agent dispatcher implementation: integer timeout validation 1..90, queue-versus-completion distinction and queue limits added locally. Four mocked tests passed independently. Not committed, pushed or deployed.
- Findings posted to ZIA-28 and ZIA-31 and exact issues read back to verify persistence.

## Deferred snags / revisit queue
1. ZIA-30: Google Tag configuration user-handled; do not repeat that work. Receipt/browser confirmation flow and direct-navigation event semantics remain unverified independently of tag configuration.
2. ZIA-29: refreshed Sentry shows one event, last seen Nov 11; still unresolved. No targeted compatibility fix or reproduction verified; non-recurrence is not a fix.
3. ZIA-28: correlate production Direct traffic with matching-date edge/Clarity evidence; verify production bot/QA gates. Current historical comparison establishes contamination but not bot identity.
4. ZIA-31: wait for enough finalized post-Nov 13 data before evaluating search outcomes; avoid redundant metadata rewrites. Browser mobile/desktop UX, keyboard accessibility, interactive tool behavior, booking verification and form-delivery checks remain separate.
5. ZIA-32/team activation: only default is registered locally; first-wave profiles and providers need validation. Preserve dirty repository profiles, inspect startup/cron behavior, and test without enabling scheduled work. Dispatcher limits in envelopes require downstream worker enforcement.
6. Existing unrelated website changes: package.json and Sanity studio files/untracked content were preserved. Do not overwrite or include them in our commits.

## Closure discipline
ZIA-28/29/30 remain In Review; ZIA-31/32 remain Backlog. No additional issues closed in this pass because full acceptance evidence is incomplete. Earlier broad Done claims were corrected in Linear. Completed checks above can be accepted independently without representing deferred behavior as working.
