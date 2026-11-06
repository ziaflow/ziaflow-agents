# Specification Mining & Architecture Survey Report

**Agent:** `spec_miner_survey_3`  
**Working Directory:** `c:\Users\jerem\Agents\.agents\teamwork\spec_miner_survey_3`  
**Date:** 2026-10-29  
**Target:** Microsoft 365 Agents SDK Workspace (`c:\Users\jerem\Agents`)

---

## 1. Observation

Direct investigation of the codebase, specifications, error catalogs, documentation, plugins, and reference samples in `c:\Users\jerem\Agents` revealed the following exact files, specifications, structures, and evidence:

### 1.1 Core Specifications & Schemas
- **Activity Protocol Specification (`specs/activity/protocol-activity.md`)**:
  - Version: Provisional 3.4 (Lines 1–10).
  - Activity Types enumerated in spec (Lines 1490–1509 in `specs/typespec/activity.tsp`, Lines 11–39 in `protocol-activity.md`): `message`, `contactRelationUpdate`, `conversationUpdate`, `typing`, `endOfConversation`, `event`, `invoke`, `deleteUserData`, `messageUpdate`, `messageDelete`, `installationUpdate`, `messageReaction`, `suggestion`, `trace`, `handoff`, `invokeResponse`, `command`, `commandResult`.
  - Handoff Activity: Defined in lines 1046–1053 (`A6200`: channels SHOULD drop handoff activities if not supported; intended for internal state/focus shifts).
  - Command Activity & Command Results: Lines 1054–1100 (`A6300`–`A6322`), using MIME format in `application/*` namespace, responding via `commandResult`.
  - Multimodal Real-Time Streaming & Voice Protocol: Lines 2400–2553. Defines session lifecycle commands (`session.init`, `session.update`, `session.end`), states (`listening`, `thinking`, `speaking`, `idle`, `error`), barge-in signaling (`signal: "bargeIn"`, `origin: "user" | "system"` returning server to `listening`), chunked media streaming (`Media.Start`, `Media.Chunk`, `Media.End`), and voice activity payload `valueType: "application/vnd.microsoft.activity.voice+json"`.
  - Suggestion Activities: Lines 960–985 (`replyToId`, `textHighlights`, target user filtering).
  - Typing Indicator: Lines 1030–1045 (3-second persistence, thinking indicator).

- **Cards Specification (`specs/activity/protocol-cards.md`)**:
  - Version: Provisional 3.2 (Lines 1–10).
  - Card Types: `HeroCard`, `ThumbnailCard`, `BasicCard`, `MediaCard`, `AnimationCard`, `AudioCard`, `VideoCard`, `ReceiptCard`, `SigninCard`.
  - Relationship to Adaptive Cards: Lines 35–43 mandate Adaptive Cards as the primary recommended standard for all new interactive UI.

- **Bot & Skill Manifest Schemas (`specs/manifest/bot-manifest.md` & `specs/manifest/schemas/v2.2/skill-manifest.json`)**:
  - Version: Schema 2.2.0 (Lines 1–15 in `v2.2/skill-manifest.json`).
  - Defines formal contract for skills: endpoints (`msAppId`, `protocol: BotFrameworkV3`, `endpointUrl`), activities accepted/emitted (`eventActivity`, `invokeActivity`, `messageActivity`), definitions, intents, and language models.

- **Transcript Schema (`specs/transcript/transcript.md`)**:
  - Defines `.transcript` file format (JSON flat array or object with `transcript` field, UTF-8 encoding, lines 109–124) capturing transmitted and metadata activities for debugging, auditing, compliance, and latency tracking.

- **TypeSpec REST Definitions (`specs/typespec/`)**:
  - `channelapi.tsp` (v3.1.12): REST endpoints for conversation lifecycle: `Conversations_CreateConversation` (`POST /v3/conversations`), `Conversations_SendToConversation` (`POST /v3/conversations/{conversationId}/activities`), `Conversations_ReplyToActivity` (`POST /v3/conversations/{conversationId}/activities/{activityId}`), `Conversations_UpdateActivity` (`PUT /v3/conversations/{conversationId}/activities/{activityId}`), `Conversations_DeleteActivity` (`DELETE /v3/conversations/{conversationId}/activities/{activityId}`), `Conversations_GetConversationMembers`, `Conversations_GetConversationPagedMembers`, `Conversations_UploadAttachment`.
  - `tokenservice.tsp` (v3.1.12): Token Service REST operations: `UserToken_GetToken` (`GET api/usertoken/token`), `UserToken_GetAadTokens` (`POST api/usertoken/aadtoken`), `UserToken_SignOut` (`GET api/usertoken/signout`), `UserToken_GetTokenStatus` (`GET api/usertoken/tokenstatus`), `UserToken_Exchange` (`POST api/usertoken/exchange`), `BotSignIn_GetSignInResource` (`GET api/botsignin/getsigninresource`), `BotSignIn_GetSignInUrl` (`GET api/botsignin/getsigninurl`).
  - `activity.tsp`: Models `ChannelAccount` with autonomous agent extensions (`agenticUserId`, `agenticAppId`, `tenantId`), `RoleTypes` (`user`, `agent`, `skill`, `connectoruser`, `agenticAppInstance`, `agenticUser`), and `DeliveryModes` (`normal`, `expectReplies`, `stream`).

### 1.2 Enterprise Integration & Architecture Docs
- **Copilot Studio S2S Client Direct-to-Engine (`docs/copilot-studio-client-s2s-doc.md`)**:
  - Direct-to-Engine (D2E) API enables programmatic invocation of Copilot Studio custom-engine agents via Power Platform API (PPAPI) Gateway, bypassing Azure Bot Service / DirectLine (Lines 15–24, 41–55).
  - Authentication modes: True S2S (App-only token via client credentials, requires anonymous agent with 'No Authentication' mode, Lines 27–31) vs Delegated S2S (OBO token via user delegation, requires integrated auth mode, Lines 30–35).
  - Security Guardrails: App identity consistency (`CallerIdentityMismatch`), user identity consistency (`CallerIdentityMismatch`), identity type consistency (`CallerIdentityTypeMismatch`), and immutable `ConversationInfo` (Lines 80–91).
  - Protocol: Supports Server-Sent Events (SSE) streaming (`Accept: text/event-stream`, Line 65).
  - DLP Controls: Recommend restricting non-S2S channels (Line 208).

- **Enhanced Task Completion (`docs/enhanced-task-completion.md`)**:
  - Dynamic planning and generative orchestration vs upfront static tool selection (Lines 7–24).
  - Capabilities: Asking clarifying questions before acting, adaptive plan execution, sequential and parallel tool chaining, graceful error recovery and intelligent retries.
  - Unsupported Features in experimental mode: Topics/triggers, Knowledge orchestration, Child agents, External agents (Foundry, M365 SDK, A2A protocol), Message passthrough, Analytics, Activity history, Evaluation, Content moderation (Lines 39–61).
  - Threat Modeling / Security: Increased vulnerability to Cross-Prompt Injection Attacks (XPIA) when untrusted document content executes tools (Lines 77–83).

- **Entra Agent ID & Sidecar Architecture (`AgentErrorCodes.md` Lines 47–66, `samples/dotnet/entra-agent-id-sidecar/README.md`)**:
  - Agentic User (AU): Autonomous agent identity behaving as a full user account with mailbox and chat capabilities.
  - Agent ID Blueprint (AB): Application containing business logic and orchestration, managing child Agent Identities via Federated Identity Credentials (FIC) impersonation.
  - Sidecar Pattern: Agent process delegates token acquisition to local sidecar at `http://localhost:5000` via `Microsoft.Agents.Authentication.EntraAuthSidecar.SidecarAuth`; the application process carries zero credentials.

### 1.3 Error Code Catalogs (`AgentErrorCodes.md` & `AgentErrorCodesJS.md`)
- **Python SDK Error Ranges (`AgentErrorCodes.md`)**:
  - `-60000 to -60999`: Authentication (e.g., `-60012` Token acquisition failed, `-60013` Invalid instance URL, `-60014` OBO not supported with Managed Identity).
  - `-61000 to -61999`: Cosmos DB Storage (configuration, partition keys).
  - `-61100 to -61199`: Azure Blob Storage (container access, connection).
  - `-62000 to -62999`: Teams Context & Messaging (`-62007` Activity required, `-62008` Channel ID required, `-62009` Conversation ID required).
  - `-63000 to -63999`: Hosting & Adapter (`-63000` Adapter required, `-63001` Agent application required, `-63002` Request required, `-63003` Agent required, `-63004` Stream already ended).
  - `-64000 to -64999`: Activity Validation (`-64002` Channel ID value conflict, `-64003` Empty channel ID, `-64004` Invalid From property type, `-64005` Invalid Recipient type).
  - `-65000 to -65999`: Copilot Studio Connection (`-65000` Cloud base address required, `-65001` Environment ID required, `-65002` Agent identifier required, `-65004` Invalid connection settings type, `-65006` Access token provider required).
  - `-66000 to -66999`: General / Validation (`-66000` Invalid configuration, `-66001` Required parameter missing, `-66002` Invalid parameter value, `-66003` Operation not supported, `-66004` Resource not found, `-66005` Unexpected error, `-66006` Invalid state object, `-66007` Serialization error, `-66008` Deserialization error, `-66011` Invalid logging level).

- **C# SDK Error Ranges (`AgentErrorCodes.md`)**:
  - `-40000 to -40100`: Authentication Configuration (`-40000` Missing auth config in `Connections`, `-40001` Named connection not found, `-40002` to `-40004` Auth provider reflection instantiation failure, `-40005`/`-40006` Config section missing).
  - `-50000 to -50100`: Builder / Hosting (`-50000` IAccessTokenProvider not found, `-50001` User token provider not found, `-50002` Route selector not found, `-50003` Route selector signature invalid, `-50004` Route handler signature invalid, `-50005` Route missing arguments, `-50006` Streaming response ended, `-50008` User authorization not configured, `-50009` User authorization requires adapter).
  - `-50500 to -50600`: Connector / Channel & Token Service (`-50515` Attachment error, `-50516` Attachment info error, `-50517` Token service exchange failed, `-50518` Unexpected exchange response, `-50519` Get token failed, `-50520` Get AAD token failed, `-50521` Sign out failed, `-50522` Get token status failed, `-50523` Get token or signin resource failed, `-50524` Get sign-in URL failed, `-50525` Get sign-in resource failed, `-50526` Token service exchange error response).
  - `-90000 to -90100`: Agent-to-Agent (A2A) Client & Agent Host (`-90000` AgentHost missing `DefaultResponseEndpoint` or `HostClientId`, `-90001` Agent missing `Name`, `-90002` Agent not found in host registry, `-90003` SendToAgent network transport failed, `-90004` SendToAgent unsuccessful HTTP status, `-90005` SendToAgent 403 Unauthorized / `AllowedCallers` mismatch, `-90006` Agent token provider not found).

- **JavaScript SDK Error Ranges (`AgentErrorCodesJS.md`)**:
  - `-100000 to -100999`: Cosmos DB Storage (20 errors; constructor options, endpoints, credentials).
  - `-110000 to -110999`: Activity Errors (9 errors).
  - `-120000 to -120999`: Hosting & Proactive Messaging (94 errors; `-120747` Proactive callback not invoked, `-120748` Missing conversation ID, `-120749` Missing service URL, `-120750` Missing audience claim, `-120751` Missing members).
  - `-130000 to -130999`: Dialog Management (29 errors).
  - `-150000 to -150999`: Teams Context (19 errors).
  - `-160000 to -160999`: Blob Storage (`-160000` Timestamp date format, `-160001` Empty blob key, `-160002` ETag conflict / optimistic concurrency collision HTTP 412).
  - `-170000 to -170999`: Slack API & streaming (4 errors).

### 1.4 Reference Implementations & Production Hardening Details
- **Multi-Agent Host (`samples/dotnet/multiagent/README.md`)**: Demonstrates co-hosting multiple `AgentApplication` instances (`Agent1`, `Agent2`) in a single ASP.NET Core service with distinct routing endpoints (`/api/1/messages`, `/api/2/messages`) mapped via `MapAgentApplicationEndpoints`.
- **Live Contact Center Escalation (`samples/dotnet/genesys-handoff/README.md`)**:
  - Captures `GenesysHandoff` event containing an AI-generated `EscalationSummary` from Copilot Studio.
  - Relays bidirectional messages via Genesys Open Messaging API v2 (`/api/outbound`).
  - Webhook security: HMAC-SHA256 signature verification using `WebhookSignatureSecret` on `X-Hub-Signature-256` in constant time.
  - Disconnect detection: Subscribes to Genesys Notification Service WebSocket topic `v2.detail.events.conversation.{id}.user.end`.
  - Production Hardening Caveats:
    1. Intermediary SSE Reset: SNAT, nginx, and cloud gateway timeouts (~10s silence) sever SSE streaming; requires HTTP/2 keep-alive pings and retry-with-backoff (`GenesysHandoffAgent.Streaming.cs`).
    2. RBAC Failures: `Azure.RequestFailedException 403 AuthorizationFailure` on blob storage occurs if Managed Identity lacks `Storage Blob Data Contributor`, triggering WebSocket reconnect storms.
    3. Distributed Token Caching: Default in-memory MSAL cache causes Azure AD throttling under horizontal scaling; requires Redis distributed cache.
    4. Durable State: `MemoryStorage` in samples causes total loss of conversation mappings on process restart; requires Azure Cosmos DB partitioned storage.
- **Client-Side WebChat Integration (`samples/nodejs/copilotstudio-webchat-react` & `copilotstudio-webclient`)**:
  - Integrates `@microsoft/agents-copilotstudio-client` with `botframework-webchat` and Fluent UI theming.
  - Connects directly to Copilot Studio D2E with MSAL browser token acquisition.
- **Proactive Notifications (`samples/dotnet/proactive/README.md`)**:
  - Persists `ConversationReference` via `-s` command.
  - Triggers background/webhook proactive turns via `POST /proactive/sendActivity/{conversationId}` and `POST /proactive/continue`.
  - Enforces `TokenValidation:AllowedCallers` by application ID outside Development mode.
- **Enterprise Retrieval Agent (`samples/dotnet/retrieval-agent/README.md`)**:
  - Grounds conversations in SharePoint/OneDrive using delegated Microsoft Graph tokens via `POST /v1.0/copilot/retrieval`.
  - Respects per-user permission trimming; formats citations into deterministic Adaptive Cards.

---

## 2. Specification Miner Discovery Tables

### Features Discovered
| # | Category | Feature | Description | Inputs | Outputs | Error Behavior | Discovered Via |
|---|----------|---------|-------------|--------|---------|----------------|----------------|
| 1 | Communication | Activity Protocol | Core messaging, events, and lifecycle action protocol | Activity JSON object (`type`, `text`, `from`, `recipient`, `channelData`) | Activity JSON or HTTP status | HTTP 400/404/500, rejected on malformed schema (`A2003`) | `specs/activity/protocol-activity.md:1` |
| 2 | Communication | Multimodal Voice Streaming | Bidirectional real-time voice streaming and session management | `session.init`, `Media.Chunk` (audio/webm), `signal: "bargeIn"` | `session.update`, voice activities (`application/vnd.microsoft.activity.voice+json`) | Rejected commandResult (`code: 'NotSupported'`) | `specs/activity/protocol-activity.md:2400` |
| 3 | Extensibility | Cards & Adaptive Cards | Visual interactive card schema for structured responses and forms | Card JSON, Adaptive Card schema, Action.Execute triggers | Rendered cards, invoke activity triggers | Fallback to text summary if card unsupported | `specs/activity/protocol-cards.md:1` |
| 4 | Discovery | Skill/Bot Manifest v2.2 | Metadata manifest declaring bot endpoints, capabilities, and activities | Manifest JSON/`.man` file | Bot/skill registration metadata | Validation error on missing required fields (`$schema`, `endpoints`, `msAppId`) | `specs/manifest/schemas/v2.2/skill-manifest.json:1` |
| 5 | Auditing | Transcript Format | Standardized logging format for conversation activities & traces | Activity array or JSON object with `transcript` field | `.transcript` file or custom store | Rejected if missing `type` field (`T2008`) | `specs/transcript/transcript.md:1` |
| 6 | Gateway | Direct-to-Engine (D2E) | Low-latency S2S programmatic invocation of Copilot Studio | Entra JWT, TenantId, EnvironmentId, SchemaName | Activity stream or JSON turn response | `CallerIdentityMismatch`, `CallerIdentityTypeMismatch`, `S2SDirectEngineRequiresNoAuthentication` | `docs/copilot-studio-client-s2s-doc.md:15` |
| 7 | Orchestration | Enhanced Task Completion | Dynamic planning, clarifying questions, and intelligent tool chaining | User prompt, multi-turn context, registered tools | Sequential/parallel tool calls, activity map trace | XPIA vulnerability risk, graceful tool retry on error | `docs/enhanced-task-completion.md:7` |
| 8 | Identity | Entra Agent ID & Sidecar | Autonomous Agentic User identity with segregated credentials | Blueprint token, FIC impersonation, sidecar on `localhost:5000` | Downstream tokens for `agenticblueprint` and `botframework` | 401 Unauthorized if missing BlueprintPrincipal or invalid FIC | `AgentErrorCodes.md:47`, `samples/dotnet/entra-agent-id-sidecar/README.md:1` |
| 9 | Multi-Agent | Agent Host & A2A Client | Inter-agent communication routing across autonomous agents | `Agent:Host` configuration, `HttpAgentClient.SendAsync` | Forwarded Activity response | `-90000` to `-90006` (`SendToAgent Unauthorized`, `Agent Not Found`) | `AgentErrorCodes.md:1907` |
| 10 | Customer Care | Live Agent Handoff | Escalation from bot to live contact center agents (Genesys Cloud) | `GenesysHandoff` event, `EscalationSummary` | Open Messaging API turn relay, outbound webhooks | Webhook signature rejection (401), SSE stream reset | `samples/dotnet/genesys-handoff/README.md:1` |
| 11 | Engagement | Proactive Messaging | Unsolicited outbound activities triggered by background jobs/webhooks | `ConversationReference`, `POST /proactive/sendActivity` | Delivered activity in client channel | `-120748` (Invalid conversation ID), 403 Forbidden (caller ID not in `AllowedCallers`) | `samples/dotnet/proactive/README.md:1` |
| 12 | Grounding | Copilot Retrieval API | Enterprise search grounded in SharePoint/OneDrive with permission trimming | User question, SharePoint site URL, delegated Graph token | Grounded text extracts with Adaptive Card citations | Startup failure on non-root URL, empty results if not indexed | `samples/dotnet/retrieval-agent/README.md:1` |
| 13 | Telemetry | OpenTelemetry Instrumentation | Distributed tracing, metrics, and logging across turn lifecycle | SDK internal diagnostics (`Microsoft.Agents.Core`) | OTLP traces (`agents.adapter.process`, `agents.turn.duration`), Aspire dashboard | Marked spans on error with exception events | `agent-plugins/agents-for-net/skills/agents-sdk-dotnet-otel/references/sdk-signals.md:1` |

### Edge Cases
| # | Feature | Input | Observed Behavior |
|---|---------|-------|-------------------|
| 1 | S2S Copilot Studio | Swapping app token mid-conversation | Rejected with `CallerIdentityMismatch` to prevent conversation hijacking (`docs/copilot-studio-client-s2s-doc.md:85`). |
| 2 | S2S Copilot Studio | App-only client credentials token against an authenticated agent | Rejected with `S2SDirectEngineRequiresNoAuthentication` (`docs/copilot-studio-client-s2s-doc.md:186`). |
| 3 | State Storage | Concurrent writes to the same Blob storage key without locking | Fails with error `-160002` (ETag conflict / HTTP 412 Precondition Failed) (`AgentErrorCodesJS.md:543`). |
| 4 | Process Restart | Stored conversations using default `MemoryStorage` | Complete loss of conversation references; proactive routes return 404 and handoffs fail (`samples/dotnet/proactive/README.md:125`). |
| 5 | Long Generative Turns | SSE streaming over idle-sensitive intermediaries (SNAT / nginx > 10s silence) | Stream reset on wire; requires HTTP/2 keep-alive pings and exponential backoff retry (`samples/dotnet/genesys-handoff/README.md:693`). |
| 6 | A2A Client Routing | Remote agent AppId omitted from `AllowedCallers` | Fails with error `-90005` (Send To Agent Unauthorized / 403 Forbidden) (`AgentErrorCodes.md:1978`). |
| 7 | Webhook Ingestion | Inbound webhook from contact center lacking valid HMAC signature | Immediate HTTP 401 Unauthorized rejection; protects unauthenticated endpoints (`samples/dotnet/genesys-handoff/README.md:234`). |
| 8 | Proactive HTTP Endpoints | Unauthenticated caller outside Development mode | HTTP 401 Unauthorized; caller application ID must be explicitly whitelisted in `TokenValidation:AllowedCallers` (`samples/dotnet/proactive/README.md:118`). |
| 9 | SharePoint Retrieval | File URL passed instead of SharePoint site root | Startup validation exception; requires absolute site root to construct KQL filter (`samples/dotnet/retrieval-agent/README.md:71`). |
| 10 | Agent Identity Token | Inbound mock activities sent from local Agents Playground | Rejection with HTTP 401 Unauthorized; Playground cannot mint instance tokens (`samples/dotnet/entra-agent-id-sidecar/README.md:72`). |

---

## 3. Logic Chain

1. **Premise 1 (Platform Scope)**: Investigation of `README.md` (Lines 1–82) and `MCSandAgentsEcosystemLinks.md` establishes that this repository is the official Microsoft 365 Agents SDK foundation. It standardizes conversational AI, multi-channel deployment (Teams, WebChat, Copilot Studio), authentication, storage, and agentic workflows.
2. **Premise 2 (Operational Failure Modes & Risks)**: Probing `AgentErrorCodes.md`, `AgentErrorCodesJS.md`, and sample documentation proves that real-world agent deployments face severe vulnerabilities if configured with default settings:
   - In-memory storage (`MemoryStorage`) results in catastrophic state and conversation loss upon service restart (`samples/dotnet/proactive/README.md:125`).
   - Unhandled optimistic concurrency generates `-160002` ETag collisions under real multi-user load (`AgentErrorCodesJS.md:543`).
   - Unprotected proactive endpoints risk unauthorized message injection without strict `AllowedCallers` validation (`samples/dotnet/proactive/README.md:118`).
   - Long generative streaming turns trigger intermediary timeouts unless mitigated by HTTP/2 keep-alive pings (`samples/dotnet/genesys-handoff/README.md:693`).
   - Untrusted tool inputs under dynamic orchestration risk Cross-Prompt Injection Attacks (XPIA) (`docs/enhanced-task-completion.md:79`).
3. **Premise 3 (Domain Capabilities Alignment)**: The workspace possesses tested, pro-code reference implementations for every strategic objective:
   - WebChat React integration (`samples/nodejs/copilotstudio-webchat-react`) directly enables modern website experiences.
   - Live agent handoff (`samples/dotnet/genesys-handoff`) directly solves customer service escalation.
   - Proactive messaging (`samples/dotnet/proactive`) directly enables automated sales engagement and abandoned-cart re-engagement.
   - SharePoint Retrieval API (`samples/dotnet/retrieval-agent`) directly automates knowledge extraction and internal process support.
   - MultiAgent hosting (`samples/dotnet/multiagent`), Agent Host client (`AgentErrorCodes.md:1907`), and Entra Agent ID sidecars (`samples/dotnet/entra-agent-id-sidecar`) directly provide the blueprint for enterprise multi-agent collaboration.
4. **Deductive Conclusion**: To achieve the user's 5 business objectives, the workspace must not merely run isolated samples; it must unify these components into a hardened, production-grade agentic architecture that eliminates default in-memory storage, implements distributed caching, enforces zero-trust identity guardrails, and links autonomous agents through an Agent Host gateway.

---

## 4. Strategic Gap Analysis & Recommendations Mapped to the 5 Objectives

### Objective 1: Improving the Website
- **Current Workspace State**:
  - Contains client-side SPA WebChat samples (`samples/nodejs/copilotstudio-webchat-react` and `samples/nodejs/copilotstudio-webclient`).
  - WebChat uses client-side MSAL browser popups and direct calls to Copilot Studio.
- **Identified Gaps**:
  - No embeddable, lightweight customer-facing widget for high-conversion public web pages (current samples are standalone demo pages).
  - Lack of server-side session brokering: forcing anonymous visitors to authenticate via Azure AD popup limits public engagement.
  - Missing dynamic Adaptive Card catalog renderers for direct e-commerce product viewing.
- **Actionable Recommendations**:
  1. **Deploy Headless WebChat Widget**: Embed a branded WebChat widget using `@microsoft/agents-copilotstudio-client` with Direct-to-Engine (D2E) low-latency connectivity (`docs/copilot-studio-client-s2s-doc.md`).
  2. **Implement Anonymous S2S Gateway**: Use True S2S application-only credentials on the backend for public website visitors, preserving user-delegated auth for logged-in portal users (`docs/copilot-studio-client-s2s-doc.md:27`).
  3. **Rich Card Catalog Search**: Register `AdaptiveCards.OnSearch("catalog", handler)` using `specs/typespec/activity.tsp:1428` (`SearchInvokeValue`) to deliver real-time interactive product cards with images, prices, and direct links.

### Objective 2: Improving Customer Experience
- **Current Workspace State**:
  - Reference implementation for live agent handoff (`samples/dotnet/genesys-handoff`) connects Copilot Studio to Genesys Cloud CX.
  - Multimodal streaming protocol specified in `specs/activity/protocol-activity.md:2400`.
- **Identified Gaps**:
  - Sample defaults to `MemoryStorage`, meaning active customer escalation sessions drop if the container or app service restarts.
  - Streaming responses fail intermittently on cloud gateways due to idle timeout resets (~10s).
  - Lack of voice/multimodal interactions despite full protocol availability in specifications.
- **Actionable Recommendations**:
  1. **Harden Escalation Persistence**: Replace `MemoryStorage` with `CosmosDbPartitionedStorage` (`samples/dotnet/genesys-handoff/README.md:584`) to persist conversation mappings and state across instances.
  2. **Enable Disconnect Detection & Keep-Alives**: Activate `EnableNotifications: true` with WebSocket subscription to Genesys topic `v2.detail.events.conversation.{id}.user.end`, and enforce HTTP/2 keep-alive pings on downstream connections.
  3. **Implement Real-Time Voice/Audio Agent**: Utilize the specification in `specs/activity/protocol-activity.md:2460` (`session.init`, `Media.Chunk`, `bargeIn`) to offer customers voice-enabled support with natural interruption handling.

### Objective 3: Generating More Sales
- **Current Workspace State**:
  - Proactive messaging sample (`samples/dotnet/proactive`) shows how to store `ConversationReference` and trigger outbound activities.
  - Activity Protocol supports `ReceiptCard` (`specs/activity/protocol-cards.md:20`) and `Action.Execute`.
- **Identified Gaps**:
  - Agents are 100% reactive; there is no scheduled or event-driven worker triggering sales prompts, lead nurturing, or checkout assistance.
  - Cart abandonment and user browse events on the website do not feed into agent channels.
- **Actionable Recommendations**:
  1. **Deploy Proactive Sales Assistant Worker**: Implement background workers that trigger `POST /proactive/sendActivity/{conversationId}` (`samples/dotnet/proactive/README.md:87`) when users abandon checkout or request pricing quotes.
  2. **Interactive In-Chat Checkout Cards**: Deliver Adaptive Cards containing `ReceiptCard` summaries and `Action.Execute` buttons (`verb: "checkout"`) that trigger single-click purchase confirmation directly inside chat.
  3. **Token-Exchange SSO**: Implement `TokenService_Exchange` (`specs/typespec/tokenservice.tsp:52`) to seamlessly link customer CRM records with chat sessions without repeated logins.

### Objective 4: Automating More Processes
- **Current Workspace State**:
  - Enhanced Task Completion (`docs/enhanced-task-completion.md`) provides dynamic generative tool orchestration.
  - Retrieval Agent sample (`samples/dotnet/retrieval-agent`) demonstrates delegated SharePoint retrieval (`POST /v1.0/copilot/retrieval`).
  - Bicep and PowerShell provisioning scripts in `experimental/` automate Azure Bot and OAuth setup.
- **Identified Gaps**:
  - Internal users manually search documents; enterprise knowledge is disconnected from conversational tools.
  - Rigid topics frequently fail when enterprise tasks require multi-step reasoning across disparate backends.
  - XPIA security risks exist if tool chaining is permitted on untrusted document inputs without validation.
- **Actionable Recommendations**:
  1. **Deploy Copilot Retrieval Engine**: Connect internal agents to SharePoint/OneDrive data sources via `POST /v1.0/copilot/retrieval` (`samples/dotnet/retrieval-agent/README.md:10`), ensuring automatic compliance with user permission trimming.
  2. **Leverage Enhanced Task Completion**: Activate dynamic orchestration for complex workflows (gathering requirements, sequential tool execution, intelligent error retry) while implementing strict input sanitization to guard against XPIA (`docs/enhanced-task-completion.md:81`).
  3. **Infrastructure Automation**: Standardize automated deployment using the repository's Bicep templates (`agent-plugins/agents-sdk-common/skills/agents-sdk-provision/assets/`) for zero-touch CI/CD provisioning.

### Objective 5: Enabling Multi-Agent Collaboration
- **Current Workspace State**:
  - MultiAgent sample (`samples/dotnet/multiagent`) demonstrates co-hosting multiple `AgentApplication` instances in a single process.
  - Client/Agent errors (`-90000` to `-90006` in `AgentErrorCodes.md`) document the `ConfigurationAgentHost` and `HttpAgentClient` A2A subsystem.
  - Entra Agent ID sidecar (`samples/dotnet/entra-agent-id-sidecar`) demonstrates autonomous Agentic User credential delegation.
- **Identified Gaps**:
  - Current agents operate as isolated silos without peer-to-peer delegation or shared context.
  - No central Agent Host gateway configured to route specialized tasks (e.g. Sales vs Support vs Retrieval) between agents.
  - Missing standardized inter-agent token exchange and caller whitelist governance.
- **Actionable Recommendations**:
  1. **Deploy Unified Agent Host Gateway**: Implement `ConfigurationAgentHost` (`AgentErrorCodes.md:1913`) registering specialized agents (`SalesAgent`, `SupportAgent`, `RetrievalAgent`) under `Agent:Host:Agents`, exposing unique endpoints (`/api/sales/messages`, `/api/support/messages`, etc.) via `MapAgentApplicationEndpoints`.
  2. **Inter-Agent Calling & Security**: Configure `HttpAgentClient` for A2A invocations, enforcing mutual authentication via Entra ID tokens and populating `AllowedCallers` on every target agent to prevent unauthorized inter-agent invocation (`-90005`).
  3. **Adopt Entra Agent ID Sidecars**: Deploy autonomous agents using the sidecar pattern (`http://localhost:5000`) so agents operate with dedicated Agentic User identities (AU) and mailboxes, segregating credentials from application code.

---

## 5. Caveats & Uncertainties

1. **Private Preview Status of S2S D2E**: Direct-to-Engine S2S programmatic invocation is in Private Preview (`docs/copilot-studio-client-s2s-doc.md:3`). It requires tenant allowlisting and agreement to preview terms; cross-tenant calling is not yet supported.
2. **Experimental Preview Status of Enhanced Task Completion**: As documented in `docs/enhanced-task-completion.md:3`, this orchestration mode disables standard topics, knowledge orchestration, child agents, and external agents, and increases vulnerability to Cross-Prompt Injection Attacks (XPIA). It should not be deployed directly into untrusted production environments without strict guardrails.
3. **Repository Scope & Dependencies**: This repository serves as the architectural core, protocol specification, and sample hub. The core SDK source code for C#, JS, and Python is mastered across language-specific repositories (`Agents-for-net`, `Agents-for-js`, `Agents-for-python`), though complete TypeSpec definitions, manifests, error catalogs, and runnable samples reside locally.
4. **Platform Cloud Environment Dependencies**: Power Platform cloud routing requires careful environment ID and schema configuration (`-65000` to `-65005`); misconfigurations between commercial cloud and sovereign clouds (USGov, Preprod) will trigger immediate initialization failures.

---

## 6. Conclusion

The `c:\Users\jerem\Agents` workspace contains a complete, enterprise-grade specification and reference ecosystem for building, deploying, and orchestrating autonomous and multi-agent systems. The specifications provide full wire protocols for activity exchange, multimodal voice streaming, adaptive cards, transcript logging, and OAuth token service management.

Crucially, the survey identified that the primary barriers to business success across the 5 objectives are not missing features, but **architectural hardening gaps** in existing implementations:
1. Transitioning from volatile in-memory storage (`MemoryStorage`) to durable `CosmosDbPartitionedStorage` to prevent data loss.
2. Moving from reactive chat to proactive customer retargeting via `/proactive/sendActivity`.
3. Hardening live escalation via HMAC-validated webhooks and disconnect detection WebSockets.
4. Enabling secure multi-agent collaboration by deploying the `ConfigurationAgentHost` gateway, Entra Agent ID sidecars, and enforcing `AllowedCallers` authorization.

---

## 7. Verification Method

To independently reproduce, inspect, and verify the evidence gathered in this report:

1. **Inspect Core Protocol Specifications**:
   - Activity Protocol: `view_file` at `c:\Users\jerem\Agents\specs\activity\protocol-activity.md` (Lines 1–40, 1046–1100, 2400–2553).
   - TypeSpec REST & Models: `view_file` at `c:\Users\jerem\Agents\specs\typespec\activity.tsp` (Lines 1490–1509), `channelapi.tsp` (Lines 1–50, 420–560), and `tokenservice.tsp` (Lines 1–95).
   - Skill Manifest: `view_file` at `c:\Users\jerem\Agents\specs\manifest\schemas\v2.2\skill-manifest.json` (Lines 1–40).

2. **Inspect Error Code Catalogs**:
   - Python & C# Error Catalogs: `view_file` at `c:\Users\jerem\Agents\AgentErrorCodes.md` (Lines 23–45, 47–66 for Agentic Users, 1087–1300 for C# Builder, 1907–2003 for Agent Host/A2A).
   - JavaScript Error Catalogs: `view_file` at `c:\Users\jerem\Agents\AgentErrorCodesJS.md` (Lines 26–36, 540–575 for ETag conflicts, 2515–2595 for Proactive messaging errors).

3. **Inspect Architecture & Feature Documents**:
   - Copilot Studio S2S: `view_file` at `c:\Users\jerem\Agents\docs\copilot-studio-client-s2s-doc.md` (Lines 15–35, 80–91).
   - Enhanced Task Completion: `view_file` at `c:\Users\jerem\Agents\docs\enhanced-task-completion.md` (Lines 7–25, 39–61, 75–83).
   - Genesys Cloud Handoff: `view_file` at `c:\Users\jerem\Agents\samples\dotnet\genesys-handoff\README.md` (Lines 15–20, 233–247, 544–556, 689–729).
   - Proactive Messaging: `view_file` at `c:\Users\jerem\Agents\samples\dotnet\proactive\README.md` (Lines 1–16, 82–128).
   - MultiAgent Hosting: `view_file` at `c:\Users\jerem\Agents\samples\dotnet\multiagent\README.md` (Lines 1–18, 45–85).

4. **Verify Linting & Plugin Tooling**:
   - Run in pwsh: `npm run lint` in `c:\Users\jerem\Agents` to verify repository toolchain integrity.
