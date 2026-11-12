# Ziaflow Multi-Agent Architecture & Operating Guide

Welcome to the unified multi-agent operating environment. This guide explains how to manage, edit, and orchestrate all agents across **Hermes**, **Antigravity**, **Atomic Agents**, **Orca**, **ChatGPT**, and **Superhuman Go**.

---

## 1. System Topology & Zero-Copy Architecture

All source definitions, prompts, configs, and shared resources live inside the core workspace:
`C:\Users\jerem\Agents`

Hermes Gateway (`C:\Users\jerem\AppData\Local\hermes`) accesses these profiles directly via **NTFS Directory Junctions** (`mklink /J`). When you edit any file in this workspace, the change is reflected **instantly** in the running agent runtime with zero file duplication.

```
C:\Users\jerem\Agents\
├── shared\                           <-- Shared ecosystem folder (Junctioned to Hermes shared)
│   ├── plans\                        <-- Architecture blueprints, sprint goals, PRDs
│   ├── skills\                       <-- Universal SKILL.md packages loaded by all agents
│   ├── plugins\                      <-- MCP manifests, API configurations, tool specs
│   ├── reports\                      <-- Shared deliverables, SEO/traffic audits, logs
│   ├── handoffs\                     <-- Structured JSON data passed between agents
│   └── scripts\                      <-- Shared utilities (e.g. composio_mcp_bridge.py)
│
├── ziaflow-hermes\profiles\          <-- Single source of truth for agent profiles
│   ├── coordinator\                  <-- Master Hermes Gateway dispatcher & router
│   ├── antigravity\                  <-- Antigravity Architect & Fleet Manager
│   ├── atomic-agent\                 <-- High-speed, deterministic micro-task agent
│   ├── orca\                         <-- Desktop GUI & Playwright browser automation
│   ├── chatgpt\                      <-- Advanced OpenAI Codex reasoning engine
│   ├── inbox-superhuman\             <-- Superhuman Go executive triage & VIP communications
│   ├── web-engineer\                 <-- Full-stack AstroWind & Supabase specialist
│   ├── analytics-monitor\            <-- SEO & Google Search Console watchdog
│   ├── sales-leads\                  <-- Close CRM & Customer.io pipeline agent
│   └── triage\                       <-- Local Ollama front-line dispatcher
│
└── scripts\
    ├── setup_agent_fleet.py          <-- Generates/updates profile configurations & MCP configs
    └── link_hermes_fleet.ps1         <-- Links profiles & shared directories via NTFS junctions
```

---

## 2. Managing & Editing Agents "All At Once"

Because all agent profiles are in `ziaflow-hermes\profiles\`, you can instruct Antigravity to adjust multiple agents simultaneously.

Each profile folder contains three key files:
1. **`profile.yaml`**: The description and user-facing identity.
2. **`SOUL.md`**: The system instructions, domain responsibilities, boundaries, and shared folder paths.
3. **`config.yaml`**: Model selection (Ollama, Codex, Gemini, Claude), temperature, safety limits, and MCP connections.

### Common Modification Workflows:
- **Change Model Routing for Any Agent**:
  Update `model.default` or `model.aliases` in `ziaflow-hermes\profiles\<agent_name>\config.yaml`.
- **Add or Remove Tools/Skills**:
  Add skills to `skills.auto_load` or adjust `agent.disabled_toolsets`.
- **Update Behavior & Guardrails**:
  Edit `SOUL.md` to refine instructions, enforce human-in-the-loop review, or add role boundaries.

---

## 3. Composio & Universal MCP Integration

Every agent profile is wired to Composio and other MCP servers in its `config.yaml`:

```yaml
mcp_servers:
  composio:
    url: https://connect.composio.dev/mcp
    headers:
      x-consumer-api-key: ck_nzeAvXdKJ984QWoDfkZf
    enabled: true
  context7:
    url: https://mcp.context7.com/mcp
    enabled: true
```

### Available Integrations via Composio:
- **Gmail & Outlook**: Email search, draft creation, and label management.
- **Google Calendar**: Event lookup, scheduling, availability checking.
- **Slack & Discord**: Notifications, channel monitoring, message posting.
- **GitHub**: Issues, pull requests, repository searches.
- **Close CRM & Customer.io**: Lead intake, customer stage enrichment.

### Using Composio from Python / Atomic Agents:
Run the shared helper script:
```bash
# List all active tools available through Composio
python shared/scripts/composio_mcp_bridge.py list

# Call a tool directly
python shared/scripts/composio_mcp_bridge.py call GMAIL_CREATE_DRAFT '{"recipient": "partner@example.com", "subject": "Update", "body": "Hello"}'
```

---

## 4. Multi-Agent Collaboration Workflow

When a complex task arrives (e.g. a new feature sprint):

1. **`coordinator`** breaks down the task and writes an implementation plan into [`shared\plans\`](file:///c:/Users/jerem/Agents/shared/plans).
2. **`antigravity`** or **`chatgpt`** (`web-engineer`) inspects the plan and writes code in `astro-wind-zf-test`.
3. **`orca`** uses Playwright / Browser tools to load `localhost:4321`, test the UI, take screenshots, and save reports into [`shared\reports\`](file:///c:/Users/jerem/Agents/shared/reports).
4. **`atomic-agent`** sanitizes and formats test data into [`shared\handoffs\`](file:///c:/Users/jerem/Agents/shared/handoffs).
5. **`inbox-superhuman`** prepares email drafts for executive partners regarding the launch.

---

## 5. Maintenance & Fleet Synchronization

To regenerate configs or add new agents to the fleet:
```powershell
python scripts/setup_agent_fleet.py
```

To refresh NTFS Junction links between Antigravity and Hermes:
```powershell
powershell -ExecutionPolicy Bypass -File scripts/link_hermes_fleet.ps1
```
*(Note: If Hermes is running as a daemon, stop Hermes before running the link script so locked SQLite database files can be cleanly mapped).*

