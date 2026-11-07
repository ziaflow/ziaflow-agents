# Setting Up Hermes on Google Cloud Platform (GCP) for $0/Month

This guide explains how to host Hermes on **Google Cloud Compute Engine** using the **GCP Always Free Tier**. This keeps your Hermes Telegram Gateway running 24/7 so you can interact with it from your phone at any time without keeping your laptop awake.

---

## 1. Why Google Compute Engine `e2-micro`?
* **100% Free Forever:** Google Cloud grants **1 non-preemptible `e2-micro` VM per month** for free (in US regions).
* **30 GB Free Disk:** Free standard persistent disk.
* **Zero Firewall Configuration:** Because the Telegram gateway connects outbound to Telegram's servers via long polling, **you do not need to open any incoming HTTP/HTTPS ports or assign an external static IP**.

---

## Method A: 3-Minute Setup via Google Cloud Console (Browser)

### Step 1: Open Google Cloud Console
1. Go to [console.cloud.google.com](https://console.cloud.google.com/).
2. Select or create your project (e.g. `ziaflow-production` or `ziaflow-agents`).

### Step 2: Create the Free `e2-micro` VM Instance
1. In the search bar at the top, type **VM instances** and select it (or go to **Compute Engine** > **VM instances**).
2. Click **Create Instance**.
3. Configure the following required settings to ensure it qualifies for the **Free Tier**:
   * **Name:** `hermes-gateway`
   * **Region:** `us-central1` (Iowa), `us-west1` (Oregon), or `us-east1` (South Carolina) *(Crucial for Free Tier)*.
   * **Zone:** Any zone in that region (e.g. `us-central1-a`).
   * **Machine configuration:**
     * Series: **E2**
     * Machine type: **e2-micro** (2 vCPU, 1 GB memory).
   * **Boot disk:**
     * Click **Change**.
     * Operating system: **Ubuntu**
     * Version: **Ubuntu 24.04 LTS x86/64**
     * Boot disk type: **Standard persistent disk** *(Do NOT select SSD)*.
     * Size: **30 GB** *(The maximum free tier limit)*.
     * Click **Select**.
   * **Firewall:** Leave both "Allow HTTP" and "Allow HTTPS" **unchecked** (not needed!).
4. Expand **Advanced options** at the bottom > **Management** > **Automation**:
   * Under **Startup script**, copy and paste the contents of [`gcp-startup-script.sh`](./gcp-startup-script.sh).
5. Click **Create**.

---

## Method B: 1-Click Setup via Google Cloud Shell

If you prefer using the command line without clicking through menus:

1. Open [Google Cloud Shell](https://shell.cloud.google.com/) in your browser.
2. Run this single command:

```bash
gcloud compute instances create hermes-gateway \
    --project=$(gcloud config get-value project) \
    --zone=us-central1-a \
    --machine-type=e2-micro \
    --image-family=ubuntu-2404-lts-amd64 \
    --image-project=ubuntu-os-cloud \
    --boot-disk-size=30GB \
    --boot-disk-type=pd-standard \
    --metadata-from-file=startup-script=<(curl -s https://raw.githubusercontent.com/.../gcp-startup-script.sh)
```

---

## Step 3: Connect & Add Your Secrets

1. In the Google Cloud Console VM list, click the **SSH** button next to `hermes-gateway`. A browser terminal will open.
2. Verify the startup script has finished installing Hermes:
   ```bash
   hermes --version
   ```
3. Create your secret file:
   ```bash
   nano /root/.hermes/.env
   ```
4. Paste your configuration:
   ```env
   # Telegram Gateway
   TELEGRAM_BOT_TOKEN=your_bot_token_from_botfather
   TELEGRAM_CHAT_ID=your_telegram_numeric_id

   # Cloud Subscriptions
   GEMINI_API_KEY=your_gemini_api_key
   OPENAI_API_KEY=your_openai_api_key

   # Partner Subscriptions
   CLOSE_API_KEY=your_close_crm_key
   CUSTOMER_IO_SITE_ID=your_site_id
   CUSTOMER_IO_API_KEY=your_api_key
   SUPERHUMAN_API_TOKEN=your_token
   ```
   *Press `Ctrl + O` and `Enter` to save, then `Ctrl + X` to exit.*

5. Upload the Ziaflow profiles and memory from your laptop to the VM:
   ```powershell
   # Run from your laptop terminal (using gcloud compute scp):
   gcloud compute scp --recurse c:\Users\jerem\Agents\ziaflow-hermes\profiles hermes-gateway:/root/.hermes/ --zone=us-central1-a
   gcloud compute scp --recurse c:\Users\jerem\Agents\ziaflow-hermes\skills hermes-gateway:/root/.hermes/ --zone=us-central1-a
   gcloud compute scp c:\Users\jerem\Agents\ziaflow-hermes\memory\MEMORY.md hermes-gateway:/root/.hermes/ --zone=us-central1-a
   ```
   *(Or simply copy-paste the text of `MEMORY.md` and profile YAMLs via `nano` directly in the browser SSH).*

---

## Step 4: Enable & Start the 24/7 Gateway

In the SSH window on the VM, start the systemd service:

```bash
systemctl enable --now hermes-gateway
```

Check that it's running:
```bash
systemctl status hermes-gateway
```

Follow the real-time logs:
```bash
journalctl -u hermes-gateway -f
```

---

## Step 5: Test from Your Phone

1. Open Telegram on your smartphone.
2. Send a message to your bot:
   * *"Hello! Give me a quick status check."*
   * *"Summarize today's pipeline from Close CRM."*
3. The GCP `e2-micro` instance will receive your message, query Gemini/Codex with your curated memory, and respond in under 2 seconds.
4. **Your laptop can now be closed, asleep, or disconnected.**
