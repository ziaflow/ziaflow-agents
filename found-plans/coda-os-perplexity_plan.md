# ZiaFlow Agency OS - Architecture & Execution Plan

## Executive Summary
The ZiaFlow Agency OS is a fully custom, developer-owned operating system built to automate the web development and SEO/PPC client lifecycle. It bypasses expensive, limiting no-code platforms (like Make.com) in favor of a Python/FastAPI backend, leveraging Model Context Protocol (MCP) servers and GitHub Copilot agents. Coda serves as the relational database and frontend client portal.

## Core Tech Stack
*   **Backend:** Python 3.12, FastAPI, Docker
*   **Database / UI:** Coda (REST API v1)
*   **AI Engine:** Google Gemini 1.5 Pro (or OpenAI GPT-4o) via API
*   **Analytics APIs:** Microsoft Clarity (Data Export API), Bing Webmaster, MS Ads
*   **Infrastructure:** GitHub Enterprise, GitHub Codespaces, Azure Container Apps
*   **Developer Tooling:** Awesome Copilot Plugins, MCP Servers

---

## System Architecture: The 3 Phases

### Phase 1: The Coda Brain (Relational Database)
Coda acts as the Single Source of Truth, utilizing 5 core tables. No complex business logic lives in Coda formulas; logic is executed in Python and pushed to Coda.
1.  `[DB] Clients & Prospects` (Lead tracking, Audit Scores)
2.  `[DB] Projects & Retainers` (Active builds, repo/Figma links)
3.  `[DB] Tasks & Deliverables` (Synced with GitHub Issues)
4.  `[DB] Analytics Snapshots` (Weekly API metric dumps + AI summaries)
5.  `[DB] Communication Log` (Email/Slack ingestion via Coda Packs)

### Phase 2: The Prospecting Engine (Event-Driven)
**Trigger:** Website form submission (`POST /prospect`).
**Workflow:**
1. FastAPI receives `{name, email, url}`.
2. Python scraper extracts site metadata, H1s, and tech stack.
3. API Plugins fetch Bing Webmaster indexation data.
4. AI Agent generates a customized "Growth Gap" analysis and sales pitch.
5. Coda API `POST /rows` creates the CRM entry.
6. Coda API `POST /docs` clones the Master Audit Template and injects the AI summary.

### Phase 3: The Retainer Engine (Scheduled/Cron)
**Trigger:** Daily/Weekly cron job.
**Workflow:**
1. Python script queries Coda for active retainer clients.
2. Script fetches behavioral data from MS Clarity. *(Note: Clarity limits data to the last 1-3 days and 1,000 rows, so ingestion runs daily and caches locally).*
3. Weekly, the AI Agent reads the 7-day cached data.
4. AI generates a 3-paragraph executive summary (Wins, Losses, Next Steps).
5. Data and summary are upserted to `[DB] Analytics Snapshots` via Coda API.

---

## Development & Deployment Strategy

### 1. Modular Plugin Architecture (Hexagonal)
To ensure the OS is future-proof, all external APIs (Clarity, Bing, Semrush) are built as isolated plugins.
*   New tools can be added via `src/plugins/{new_tool}.py`.
*   Feature flags (via Azure App Configuration) control which plugins execute per client.

### 2. Development Environment (Codespaces + MCP)
*   The repo uses a `.devcontainer` to standardize the environment.
*   **Model Context Protocol (MCP):** The environment spins up MCP servers for Coda and Clarity, allowing Copilot agents to directly interact with our live APIs during development.

### 3. Production Deployment
*   **Containerization:** The FastAPI app is containerized using `docker-compose`.
*   **CI/CD:** GitHub Actions automatically tests the webhook and deploys the Docker container to **Azure Container Apps** upon merge to the `main` branch.
