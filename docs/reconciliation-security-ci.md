# Security and CI reconciliation

Base: `010f19e52f4ac55cb9a5b8cca2c2094c15e8d203`.

- Security workflow: PR #3, `b45a756774c0ad3585d4c58bcc46e0565004a858`.
  Push and pull-request jobs scan incoming commits; manual dispatch selects the
  separate full-history job. A passing incoming scan does not clear history.
- Regression workflow: runs offline Python unit tests that exist on the checked
  out branch, using mocked resources. It does not enable services or schedules.
- Historical credentials: PR #1 documents a previously committed LangSmith
  credential. Removal from a current file does not revoke it or remove history.
  Do not record secret values. Owner-directed credential investigation and any
  rotation remain separate operations.
- The full-history job should be manually run and its redacted results reviewed
  by an authorized owner. Historical findings are not a routine PR baseline.

Recommended after owner review: protect `main`, require pull requests and the
`scan` and `offline-tests` checks, prevent force pushes and deletions, and require
review from an appropriate independent maintainer where available. Confirm check
names and repository ruleset compatibility before making settings mandatory.
No protection settings are changed by this branch.
