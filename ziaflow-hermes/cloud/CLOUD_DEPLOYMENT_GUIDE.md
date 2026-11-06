# Ziaflow Hermes Cloud Deployment Guide (24/7 Mobile Operation)

This guide walks you through deploying Hermes in the cloud so you can **chat, triage leads, review emails, and manage tasks from your phone via Telegram 24/7 without keeping your laptop awake**.

---

## Architecture Overview

```
                      ┌───────────────────────────────────────┐
                      │             Your Phone                │
                      │         (Telegram / Mobile)           │
                      └──────────────────┬────────────────────┘
                                         │  (Encrypted Long-Polling)
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                       Cloud Runner (VPS or Docker)                          │
│                                                                             │
│   ┌─────────────────────────────────────────────────────────────────────┐   │
│   │                         hermes gateway                              │   │
│   │         (Runs 24/7 via systemd or Docker container)                 │   │
│   └──────┬───────────────────────┬───────────────────────────────┬──────┘   │
│          │                       │                               │          │
│          ▼                       ▼                               ▼          │
│   ┌──────────────┐       ┌────────────────┐             ┌────────────────┐  │
│   │ Google Gemini│       │ ChatGPT Codex  │             │ Partner APIs   │  │
│   │ (Pro / Flash)│       │ (gpt-6.1-sol)  │             │ Close, C.io,   │  │
│   │              │       │                │             │ Superhuman     │  │
│   └──────────────┘       └────────────────┘             └────────────────┘  │
│                                                                             │
│   Persistent Volume: /root/.hermes (memories, state.db, profiles, skills)   │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Security Note:**
The Telegram Gateway uses **outbound long-polling**. This means:
* **NO open incoming ports** are required on your server.
* **NO public IP or domain** needs to be exposed.
* Firewall (UFW) can keep all inbound ports closed except SSH (or even SSH via Tailscale).

---

## Option 1: Lightweight Linux VPS (Recommended — Simple & Reliable)
* **Cost:** ~$4–$6/month (Hetzner, DigitalOcean, Linode, or AWS Lightsail).
* **OS:** Ubuntu 24.04 LTS.

### Step 1: Provision your VPS
Create a basic 1 vCPU / 1GB–2GB RAM instance on your preferred cloud provider.

### Step 2: Run the 1-Command Setup Script
SSH into your server and run:
```bash
curl -fsSL https://raw.githubusercontent.com/.../setup-cloud-vps.sh | bash
```
*(Or scp `c:\Users\jerem\Agents\ziaflow-hermes\cloud\setup-cloud-vps.sh` to the server and run `bash setup-cloud-vps.sh`)*.

### Step 3: Upload Your Profiles, Skills & Secrets
From your laptop, copy the Ziaflow configs:
```powershell
# From your Windows PowerShell:
scp -r c:\Users\jerem\Agents\ziaflow-hermes\profiles root@<YOUR_VPS_IP>:/root/.hermes/
scp -r c:\Users\jerem\Agents\ziaflow-hermes\skills root@<YOUR_VPS_IP>:/root/.hermes/
scp c:\Users\jerem\Agents\ziaflow-hermes\memory\MEMORY.md root@<YOUR_VPS_IP>:/root/.hermes/
```

### Step 4: Configure Secrets (`/root/.hermes/.env`)
On the server, edit `/root/.hermes/.env`:
```env
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHI...
TELEGRAM_CHAT_ID=your_numeric_telegram_user_id

# Cloud Models (Subscriptions)
GEMINI_API_KEY=AIzaSy...
OPENAI_API_KEY=sk-proj-...

# Partner Subscriptions
CLOSE_API_KEY=api_...
CUSTOMER_IO_SITE_ID=...
CUSTOMER_IO_API_KEY=...
SUPERHUMAN_API_TOKEN=...
```

### Step 5: Start & Enable the 24/7 Service
```bash
systemctl enable --now hermes-gateway
```
To check live logs:
```bash
journalctl -u hermes-gateway -f
```

---

## Option 2: Docker Container (Fly.io / Railway / Render)

If you prefer a PaaS deployment without managing a Linux OS:

1. Navigate to `c:\Users\jerem\Agents\ziaflow-hermes\cloud`.
2. Deploy using Docker Compose:
   ```bash
   docker compose up -d
   ```
3. Or deploy to **Railway** / **Fly.io**:
   * Connect your Git repository.
   * Attach a **Persistent Volume** mounted at `/root/.hermes`.
   * Add your environment variables in the provider dashboard.
   * Start command: `hermes gateway`.

---

## How it Works from Your Phone

1. Open Telegram on your phone.
2. Message your bot:
   * *"Triage my unread emails in Superhuman and summarize action items."*
   * *"Are there any new qualified leads in Close CRM today?"*
   * *"Draft an onboarding nurture message in Customer.io for Ziaflow."*
3. The cloud gateway picks up the message, invokes Gemini/Codex with your `SOUL.md` rules, executes the skill, and responds within seconds directly in your chat.
4. **Laptop status:** Can be completely turned off, asleep, or running local tasks without interrupting your assistant.
