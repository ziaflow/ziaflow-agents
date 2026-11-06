# Production status verification

## Read-only sequence

1. Extract the repository, Vercel scope/project and live domain from the supplied URLs. Do not infer that a repository commit is deployed merely because timestamps are close.
2. Check GitHub authentication with `gh auth status`, then inspect the exact repository:
   - `gh repo view OWNER/REPO --json nameWithOwner,url,defaultBranchRef,isPrivate`
   - `gh api repos/OWNER/REPO/commits/BRANCH --jq '{sha: .sha, date: .commit.committer.date, url: .html_url}'`
   - When comparing the local workspace, use `git -C WORKSPACE ls-remote origin HEAD`; this verifies remote reachability and remote HEAD, not local cleanliness or deployment provenance.
3. If the Vercel dashboard redirects to login, check an already authenticated CLI rather than treating dashboard login as proof that all access is blocked:
   - `vercel whoami`
   - `vercel project inspect PROJECT --scope SCOPE`
   - `vercel inspect https://DOMAIN --scope SCOPE`
   Record the exact deployment ID, target, status, creation time and aliases. These commands inspect existing state; do not run a deployment command for a status request.
4. Probe each supplied hostname with `curl -sS -I --max-time 25 https://DOMAIN/`. Record redirect status and Location separately from the destination's availability. A redirecting hostname may not resolve directly through Vercel deployment inspection; do not describe that alone as a broken site.
5. Check connector status, then perform a minimal authorized read against the relevant service. An active Supabase connector is not proof of project permissions or database health. Stop that authentication path on a hard permission denial; report the missing permission without exposing tokens or recommending broad credential replacement as an automatic fix.
6. Verify source-to-deployment provenance from explicit provider metadata when available. If the exact deployed SHA has not been read, state that the link remains unverified rather than substituting the latest branch SHA.
7. Report access, deployed state and functional tests separately. Vercel Ready and a reachable homepage do not verify form delivery, Supabase writes, CRM routing or analytics events. Any write-producing live test needs its own approved scope.

## Interpretation pitfalls

- Treat extracted loading labels, animated counters and dashboard-like text as page content, not measured analytics; static extraction cannot establish whether those labels persist in the rendered browser.
- Distinguish no traffic from missing collection: analytics results need a named source, reporting period and verified collection coverage.
- Preserve full IDs in evidence, but use short SHAs for conversational summaries only when linked to the exact commit.
