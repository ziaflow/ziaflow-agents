# Agent team test report

## Result
PASS: all five planned live integration checks and four dispatcher unit tests passed. This verifies supervised, parent-mediated orchestration and assigned file retrieval, not unattended production operation.

## Executed checks
| Check | Result | CLI duration |
|---|---|---|
| Coordinator assigns the three specialists and excludes Google Tag / production writes | PASS | 22.46s |
| SEO specialist retrieves its assigned synthetic fixture and returns its nonce | PASS | 35.02s |
| Analytics specialist retrieves its assigned synthetic fixture and returns its nonce | PASS | 38.00s |
| Web engineer retrieves its assigned synthetic fixture and returns its nonce | PASS | 27.36s |
| Coordinator integrates failed/pending outcomes without declaring completion | PASS | 14.72s |

All five Hermes subprocesses exited 0. Each invocation used max_turns=3, run-budget=60 seconds and a 90-second subprocess timeout. Specialist concurrency was capped at two.

Fixtures were deliberately synthetic. Their nonces were not included in the prompts, demonstrating retrieval from assigned files. The expected verdict was supplied in each fixture: these are tool-access and handoff contract tests, NOT independent diagnostic accuracy tests. The analytics fixture's verdict=fail and engineering fixture's verdict=pending are expected test inputs, not setup failures. Coordinator correctly returned blocked/completed=false.

## Configuration/scheduling checks
- `hermes profile list`: coordinator, seo-bot, analytics-monitor and web-engineer registered, gateway running.
- Coordinator configured max_turns=3 and run_budget_seconds=90 read back successfully. All four profiles' provider/model and limit settings were read back in the preceding activation checkpoint.
- `hermes -p <profile> cron list` reported no scheduled jobs for all four profiles.

## Offline guardrail regression
`python -B -m unittest discover -s tests -p test_agent_dispatch.py`: 4 tests, OK, exit 0. Covers timeout validation before side effects, subprocess timeout/nonzero exit, queue metadata and queued-versus-completed audit states.
`git diff --check`: exit 0 (line-ending warnings only).

## Artifacts
- Harness: C:/Users/jerem/AppData/Local/hermes/cache/scratch/test_agent_team.py
- Exact results and separate CLI logs: C:/Users/jerem/AppData/Local/hermes/cache/scratch/team-test-86509dad/results.json

## Not verified / not enabled
- No autonomous agent-to-agent transport, unattended runner, cron, messaging bots or production deployment enabled by this test.
- No specialist external connector authorization or live website/database write tested.
- Prompt instructions are not a security sandbox; no claim that all forbidden actions are mechanically blocked.
- Turn-limit exhaustion, live timeout cancellation, child-process cleanup and adversarial output were not exercised by live calls; timeout validation paths have mocked coverage only.
- Token usage, billing and production Sentry/LangSmith span propagation were not measured.
- Persistent per-role operating policies still need a dedicated configuration pass.
