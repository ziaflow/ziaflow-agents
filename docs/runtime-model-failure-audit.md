# Historical LangSmith model failures

Read-only API inspection of project `ziaflow-fleet` (`ff356a48-1b5f-415d-8301-6507d233fbb4`) found these four failed standalone LLM runs in the queried November 10–12, 2026 UTC window. No prompts, responses, or raw exception payloads are included here.

| UTC start | Run ID | Requested model |
| --- | --- | --- |
| 2026-11-10T05:53:53.297782 | `01a1c405-2291-711e-8745-c6d49efcb9e4` | `gemini-2.0-flash` |
| 2026-11-10T05:53:54.019879 | `01a1c405-2564-774c-acfc-f8d37e27abd1` | `gemini-2.0-flash-exp` |
| 2026-11-10T05:53:54.452420 | `01a1c405-2714-7181-b15f-1ffff7ecbc06` | `gemini-1.5-flash` |
| 2026-11-10T05:53:54.694729 | `01a1c405-2806-76c7-aeb6-bcc58df79951` | `gemini-2.5-flash` |

Each run is named `ChatGoogleGenerativeAI`, has type `llm`, provider `google_genai`, no parent run, and a model-not-found/404 indication. Requested model names agree between invocation parameters and model metadata. The exception text for the `gemini-2.0-flash` and `gemini-2.5-flash` runs also mentions `models/gemini-3.8-flash`; that alone does not establish why the provider resolved the request that way.

The traces do not identify a source script or LangGraph node. Searches of currently visible tracked Python source found no occurrence of the four requested IDs. Git history searches for these IDs in Python source also returned no matching commit. Consequently no specific background job can be identified or safely repaired from this evidence.

`langgraph_server/src/agents.py` separately contains `gemini-3.5-flash-lite`. It does not match these four requested IDs. This audit does not validate that model or attribute these failures to it. No model substitution was made; doing so requires identifying the actual caller and validating an available model against its provider/account.

Historic failed runs are not evidence that the active Hermes/Codex profiles are failing. Local runtime telemetry must observe their actual inference attempts independently.
