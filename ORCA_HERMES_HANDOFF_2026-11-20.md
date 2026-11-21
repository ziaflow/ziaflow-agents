# Orca ↔ Hermes ACP startup failure — handoff (2026-11-20)

Status: **NOT FIXED YET.** Diagnosis advanced; fix not applied/verified. (Companion to SESSION_HANDOFF.md; does not replace it.)

## Verified (real tool output)
- Orca: "Hermes never finished starting, so Orca stopped it." Trace `provider-open` outcome `startup_timeout`, ceiling **600000 ms (10 min)**; retried once, timed out again.
- Orca runtime cmd: `…\hermes-agent\venv\Scripts\hermes.exe acp`, env `HERMES_HOME=C:\Users\jerem\.hermes`.
- ACP stdio probe under that home: `initialize` OK in **3.3 s**; `session/new` → **no response in 68 s** (reproduced twice) = Orca's failure point.
- Probe auto-started `~/.hermes` gateway (pid 56064, `gateway run --quiet --idle-exit`); gateway.log shows ready but **NO `ws accepted`/`session created`** for the probe (Orca's 13:28 attempt DID connect). ⇒ hang in ACP viewer gateway attach/discovery, before session.create reaches gateway.
- errors.log recurring: main runtime multiplexer (pid 22868, home AppData/Local/hermes, profiles default+4) owns host; `~/.hermes` gateway starts "beside it". Historical `control-pipe timed out after 2.0s`; null-model receipt `local-6a90…` → invalid policy → storage_unavailable (older, separate).
- `~/.hermes/config.yaml` already repaired (UTF-8 no BOM, ollama-launch, qwen3.5:4b). Ollama live.

## Code path
- acp_adapter/gateway_server.py:271 new_session → _client()(connect_gateway+runtime.describe+profile check) → session.create RPC (30s timeout) → _session_fields.
- hermes_cli/gateway_client.py:319 connect_gateway → ensure_gateway_runtime in thread (no outer timeout) → discover → ws dial + _session_ticket.
- hermes_cli/gateway_runtime.py:414 ensure_gateway_runtime multiplexer logic; suspect discovery/control-socket never reports ready for second home while main multiplexer owns host (Windows control-pipe / WinError 10106 history).

## Next step (ready to run)
Probe: C:/Users/jerem/AppData/Local/hermes/cache/scratch/probe_gw.py
Run: HERMES_HOME=C:/Users/jerem/.hermes "C:/Users/jerem/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" "C:/Users/jerem/AppData/Local/hermes/cache/scratch/probe_gw.py" (timeout ~120s). Prints DISCOVER/CONNECT/RPC timings → exact hanging call.

## Candidate fixes (unverified; choose after probe)
1. Discovery hang on second home → set `gateway.standalone: true` in ~/.hermes/config.yaml, or pre-start `hermes gateway run` for ~/.hermes before Orca launches.
2. Control-pipe/Winsock → address WinError 10106 (hermes-agent references/windows-quirks.md).
3. Bad null-model receipt only if it blocks (DB read-only so far; no writes).

## Safety / outstanding
- SECURITY: an Orca runtime auth token was accidentally printed earlier this session — treat as exposed; rotate/revoke via Orca's supported procedure. Not reproduced here.
- No DB writes, no config changes, no repo edits this phase; only local probe processes spawned/killed.
- Do NOT claim fixed until a real Orca chat round-trip is observed + gateway.log shows ws accepted + session created + a prompt turn.
