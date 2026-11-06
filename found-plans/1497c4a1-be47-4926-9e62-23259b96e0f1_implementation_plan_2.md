# Project Antigravity: Omnichannel Real-Time AI Voice Agent

An omnichannel, real-time AI voice and text agent built on Azure using GPT-4o Realtime API for low-latency WebSocket-based voice interactions.

## Architecture Overview

```mermaid
flowchart TB
    subgraph Client Layer
        WEB["React/TS Frontend<br/>(ACS UI Library)"]
        PHONE["PSTN/Phone"]
    end

    subgraph Azure Communication Services
        ACS["ACS Call Automation"]
        EVENTGRID["Event Grid<br/>(IncomingCall Webhook)"]
    end

    subgraph Backend["Node.js/TypeScript Backend"]
        EXPRESS["Express Server"]
        WSBRIDGE["WebSocket Bridge"]
        REALTIME["GPT-4o Realtime<br/>WebSocket Client"]
    end

    subgraph AI["Azure AI Foundry"]
        GPT4O["GPT-4o Realtime API<br/>(wss://...)"]
    end

    subgraph Storage
        COSMOS["Cosmos DB<br/>(Session State/Logs)"]
        BLOB["Blob Storage<br/>(Call Recordings)"]
    end

    subgraph Async
        LOGIC["Logic Apps<br/>(SMS/Email)"]
    end

    WEB -->|WebSocket| EXPRESS
    PHONE --> ACS
    ACS --> EVENTGRID
    EVENTGRID -->|Webhook| EXPRESS
    ACS -->|Media Streaming| WSBRIDGE
    WSBRIDGE <-->|Audio| REALTIME
    REALTIME <-->|WebSocket| GPT4O
    EXPRESS --> COSMOS
    EXPRESS --> BLOB
    EXPRESS --> LOGIC
```

---

## User Review Required

> [!IMPORTANT]  
> **Tech Stack Confirmation**: This plan uses Node.js/TypeScript (Express) for the backend instead of modifying the existing Python/Quart implementation. Please confirm this is the desired approach before proceeding.

> [!WARNING]  
> **GPT-4o Realtime vs Voice Live API**: The existing accelerator uses Azure Voice Live API. This plan switches to GPT-4o Realtime API per your requirements. Note that the audio format handling may differ.

---

## Proposed Changes

### Project Structure

The new scaffold will be created within the existing repository under a new `antigravity/` directory:

```
call-center-voice-agent-accelerator/
├── antigravity/                    # NEW - Project Antigravity
│   ├── packages/
│   │   ├── backend/               # Node.js/TypeScript API
│   │   │   ├── src/
│   │   │   │   ├── server.ts
│   │   │   │   ├── config/
│   │   │   │   ├── handlers/
│   │   │   │   │   ├── acs-event-handler.ts
│   │   │   │   │   └── realtime-media-handler.ts
│   │   │   │   ├── services/
│   │   │   │   │   ├── cosmos-service.ts
│   │   │   │   │   ├── blob-service.ts
│   │   │   │   │   └── gpt-realtime-service.ts
│   │   │   │   └── types/
│   │   │   ├── package.json
│   │   │   └── tsconfig.json
│   │   └── frontend/              # React/TypeScript UI
│   │       ├── src/
│   │       │   ├── App.tsx
│   │       │   ├── components/
│   │       │   │   ├── VoiceChat.tsx
│   │       │   │   └── TextChat.tsx
│   │       │   └── hooks/
│   │       ├── package.json
│   │       └── vite.config.ts
│   └── infra/                     # Extended Bicep modules
│       ├── modules/
│       │   ├── cosmosdb.bicep
│       │   ├── blobstorage.bicep
│       │   ├── eventgrid.bicep
│       │   └── logicapps.bicep
│       └── main.bicep
├── server/                        # Existing Python implementation
├── infra/                         # Existing infrastructure
└── ...
```

---

### Infrastructure Modules

#### [NEW] [cosmosdb.bicep](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/infra/modules/cosmosdb.bicep)

Cosmos DB NoSQL account for session state and conversation logs:

- Container: `sessions` (partition key: `/sessionId`)
- Container: `logs` (partition key: `/callId`)
- Serverless capacity for cost optimization

#### [NEW] [blobstorage.bicep](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/infra/modules/blobstorage.bicep)

Azure Blob Storage for call recordings:

- Container: `recordings`
- Hot tier with lifecycle management to archive

#### [NEW] [eventgrid.bicep](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/infra/modules/eventgrid.bicep)

Event Grid subscription for ACS incoming calls:

- System topic for ACS events
- Webhook endpoint to `/acs/incomingcall`

#### [NEW] [logicapps.bicep](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/infra/modules/logicapps.bicep)

Logic Apps for async follow-up workflows:

- SMS nurturing via ACS SMS
- Email follow-ups via SendGrid/Office 365

---

### Backend Package

#### [NEW] [server.ts](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/backend/src/server.ts)

Express server with:

- WebSocket server (`ws` package) for client and ACS connections
- HTTP endpoints for Event Grid webhooks
- Health check endpoint

#### [NEW] [gpt-realtime-service.ts](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/backend/src/services/gpt-realtime-service.ts)

GPT-4o Realtime API WebSocket client:

```typescript
// WebSocket connection to Azure OpenAI Realtime endpoint
// wss://{endpoint}/openai/realtime?api-version=2024-10-01-preview&deployment={model}
// Handles: session.update, input_audio_buffer.append, response.create
// Receives: response.audio.delta, conversation.item.input_audio_transcription.completed
```

#### [NEW] [acs-event-handler.ts](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/backend/src/handlers/acs-event-handler.ts)

ACS Call Automation event processing:

- Event Grid subscription validation
- IncomingCall handling → answer with media streaming
- Callback events (CallConnected, MediaStreamingStarted, etc.)

#### [NEW] [realtime-media-handler.ts](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/backend/src/handlers/realtime-media-handler.ts)

Bridges ACS media streaming with GPT-4o Realtime:

- Receives PCM audio from ACS WebSocket
- Encodes to base64 and sends via `input_audio_buffer.append`
- Receives `response.audio.delta` and forwards to ACS

#### [NEW] [cosmos-service.ts](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/backend/src/services/cosmos-service.ts)

Cosmos DB operations:

- Create/update session state
- Log conversation events

#### [NEW] [blob-service.ts](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/backend/src/services/blob-service.ts)

Blob Storage operations:

- Upload call recordings
- Generate SAS URLs for playback

---

### Frontend Package

#### [NEW] [App.tsx](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/frontend/src/App.tsx)

Main React application with ACS UI Library integration

#### [NEW] [VoiceChat.tsx](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/frontend/src/components/VoiceChat.tsx)

Voice chat component:

- Microphone capture using Web Audio API
- WebSocket connection to backend
- Real-time audio playback

#### [NEW] [TextChat.tsx](file:///c:/Users/jerem/call-center-voice-agent-accelerator/antigravity/packages/frontend/src/components/TextChat.tsx)

Text chat fallback component:

- Message input/display
- Integration with GPT-4o text responses

---

## Verification Plan

### Automated Tests

1. **Backend Unit Tests**:

   ```bash
   cd antigravity/packages/backend
   npm test
   ```

   - Test GPT Realtime service WebSocket message formatting
   - Test ACS event handler routing logic
   - Test Cosmos/Blob service operations (mocked)

2. **Frontend Component Tests**:
   ```bash
   cd antigravity/packages/frontend
   npm test
   ```
   - Test VoiceChat component rendering
   - Test WebSocket hook behavior

### Manual Verification

1. **Local Development**:

   - Start backend: `npm run dev` in `antigravity/packages/backend`
   - Start frontend: `npm run dev` in `antigravity/packages/frontend`
   - Open browser to frontend URL and test microphone permissions
   - Verify WebSocket connection establishes

2. **Azure Integration**:
   - Deploy infrastructure with `azd up`
   - Configure Event Grid subscription for ACS
   - Make test call to ACS phone number
   - Verify call connects and audio flows through GPT-4o Realtime

> [!NOTE]
> Full telephony testing requires an ACS phone number and Event Grid subscription configured. I recommend initial testing with the web client before PSTN integration.

---

## Environment Variables

### Backend (`.env`)

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://your-openai.openai.azure.com
AZURE_OPENAI_API_KEY=your-key
AZURE_OPENAI_DEPLOYMENT=gpt-4o-realtime-preview

# Azure Communication Services
ACS_CONNECTION_STRING=endpoint=https://...
ACS_DEV_TUNNEL=https://your-tunnel.devtunnels.ms

# Azure Cosmos DB
COSMOS_ENDPOINT=https://your-cosmos.documents.azure.com
COSMOS_KEY=your-key

# Azure Blob Storage
BLOB_CONNECTION_STRING=DefaultEndpointsProtocol=https;...

# Server
PORT=8000
```
