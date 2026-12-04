# December 1 law-firm demo — fictional rehearsal

Use this as the fallback alongside the existing [Legal Workspace — Case & Firm Pilot](https://docs.superhuman.com/d/_db1C5iNhPH3). The existing Docs document and its views have not been rechecked in this session. This is a manual storyboard, not an automated Mail-to-Docs-to-Go integration. Do not use real client data or send an email.

## Four-minute walkthrough

1. **Mail / inquiry capture:** Present this fictional email as a pasted sample, not an actual sent message: “From: Alex Example. Subject: Contract consultation. Please contact me about a fictional contract question.” In the existing local Client Operations MVP, select Manual, paste the text and use source `Fictional Superhuman Mail example`. Generate proposal. The app records a local proposal and draft; it does not read Mail or send the draft.
2. **Human assignment and deadline:** In the storyboard or on screen, present the fictional review record: inquiry `DEMO-001`; owner `Jordan Example, intake attorney` (fictional); next action `Review inquiry and prepare a response`; response due `November 30, 2026, 5:00 PM America/Phoenix`; state `Open`. A human assigns the owner; the app itself leaves the owner unassigned. The date is a response target, not a court deadline.
3. **Overdue:** For the fixed rehearsal clock `December 1, 2026, 4:00 PM America/Phoenix`, the open inquiry is overdue. Contrast a second open fictional inquiry due December 2 at 5:00 PM: not overdue. Run `node work/superhuman-december-1-rehearsal/rehearsal.mjs` from `C:\Users\jerem\ziaflow-agents` for a deterministic local display. The reused MVP assessment compares calendar dates only; it does not verify same-day time boundaries or automatically update Docs.
4. **Docs and Go:** Show the existing Docs storyboard if accessible. Describe the fictional record and ask a human to review the proposed next step and draft. Go access, Mail-to-Docs capture, automatic assignment and overdue alerts are unverified; describe them as future integration steps, not demoed automation. If Docs or Go is unavailable, present this page and the local output as the fallback.

To start the existing local MVP: in `C:\Users\jerem\ziaflow superhuman platform`, run `npm start` and open `http://127.0.0.1:4173`. It saves manual-mode runs in browser localStorage. Use only the fictional sample. Approve locally records a browser-only decision; it does not assign a person or send a reply.

The existing local SDK import and six test cases passed on November 29. The Docs API tests use mocks. Current authenticated Mail/Docs API and Go execution are not verified; the browser access host was unavailable. No extra SDK, agent, infrastructure, deployment, or production data is needed for this fallback.
