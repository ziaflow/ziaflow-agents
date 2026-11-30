#!/usr/bin/env node
/**
 * ZiaFlow Hermes-to-Antigravity Task Queue Bridge
 * Provides queueing, status checking, and task dispatching between Cloud Hermes and Local Antigravity.
 */

// Load Sentry instrumentation if available
try {
  await import('../instrument.js');
} catch {
  // Instrumentation is optional.
}

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..', '..');

// Local Queue Fallback directory
const LOCAL_QUEUE_DIR = path.join(
  process.env.LOCALAPPDATA || path.join(process.env.USERPROFILE || '.', 'AppData', 'Local'),
  'hermes',
  'data'
);
const LOCAL_QUEUE_FILE = path.join(LOCAL_QUEUE_DIR, 'antigravity_queue.jsonl');

function getSupabaseConfig() {
  let url = process.env.SUPABASE_URL;
  let key = process.env.SUPABASE_SERVICE_ROLE_KEY || process.env.SUPABASE_KEY;

  if (!url || !key) {
    const envPath = path.join(REPO_ROOT, '.env');
    if (fs.existsSync(envPath)) {
      const content = fs.readFileSync(envPath, 'utf8');
      for (const line of content.split('\n')) {
        const trimmed = line.trim();
        if (trimmed.startsWith('SUPABASE_URL=')) {
          url = trimmed.split('=', 2)[1].replace(/["']/g, '');
        } else if (trimmed.startsWith('SUPABASE_SERVICE_ROLE_KEY=') || trimmed.startsWith('SUPABASE_KEY=')) {
          key = trimmed.split('=', 2)[1].replace(/["']/g, '');
        }
      }
    }
  }
  return { url, key };
}

async function enqueueTask({ title, prompt, model = 'flash', priority = 'normal', category = 'web-engineer' }) {
  const taskId = `task-${Date.now().toString(36)}`;
  const idempotencyKey = `${taskId}:${Date.now()}`;
  const envelope = {
    task_id: taskId,
    idempotency_key: idempotencyKey,
    target: 'antigravity',
    task_type: category,
    state: 'pending',
    attempt: 0,
    max_attempts: 2,
    payload: {
      title,
      instruction: prompt,
      model,
      priority,
      category
    },
    created_at: new Date().toISOString()
  };

  const { url, key } = getSupabaseConfig();
  if (url && key) {
    try {
      const endpoint = `${url.replace(/\/$/, '')}/rest/v1/agent_tasks`;
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'apikey': key,
          'Authorization': `Bearer ${key}`,
          'Content-Type': 'application/json',
          'Prefer': 'return=representation'
        },
        body: JSON.stringify(envelope)
      });
      if (res.ok) {
        const data = await res.json();
        console.log(`[OK] Enqueued task to Supabase: ${taskId} (${title})`);
        return data[0];
      }
    } catch (err) {
      console.warn(`[WARN] Supabase enqueue failed (${err.message}). Storing locally.`);
    }
  }

  // Local fallback
  fs.mkdirSync(LOCAL_QUEUE_DIR, { recursive: true });
  fs.appendFileSync(LOCAL_QUEUE_FILE, JSON.stringify(envelope) + '\n', 'utf8');
  console.log(`[OK] Enqueued task locally to ${LOCAL_QUEUE_FILE}: ${taskId} (${title})`);
  return envelope;
}

async function checkStatus(asJson = false) {
  let tasks = [];
  const { url, key } = getSupabaseConfig();
  if (url && key) {
    try {
      const endpoint = `${url.replace(/\/$/, '')}/rest/v1/agent_tasks?select=*&order=created_at.desc&limit=10`;
      const res = await fetch(endpoint, {
        headers: {
          'apikey': key,
          'Authorization': `Bearer ${key}`
        }
      });
      if (res.ok) {
        tasks = await res.json();
      }
    } catch {
      // fallback
    }
  }

  if (tasks.length === 0 && fs.existsSync(LOCAL_QUEUE_FILE)) {
    const lines = fs.readFileSync(LOCAL_QUEUE_FILE, 'utf8').trim().split('\n');
    tasks = lines.map(line => {
      try { return JSON.parse(line); } catch { return null; }
    }).filter(Boolean);
  }

  if (asJson) {
    console.log(JSON.stringify(tasks, null, 2));
  } else {
    console.log(`\n--- Ziaflow Agent Task Queue (${tasks.length} recent tasks) ---`);
    for (const t of tasks.slice(0, 5)) {
      console.log(`• [${t.state.toUpperCase()}] ${t.task_id} (${t.target}): ${t.payload?.title || t.payload?.instruction?.slice(0, 60)}`);
    }
  }
}

async function main() {
  const args = process.argv.slice(2);
  const command = args[0];

  if (command === 'enqueue') {
    let title = 'Untitled Task';
    let prompt = '';
    let model = 'flash';
    let priority = 'normal';
    let category = 'web-engineer';

    for (let i = 1; i < args.length; i++) {
      if (args[i] === '--title' && args[i + 1]) title = args[++i];
      else if (args[i] === '--prompt' && args[i + 1]) prompt = args[++i];
      else if (args[i] === '--model' && args[i + 1]) model = args[++i];
      else if (args[i] === '--priority' && args[i + 1]) priority = args[++i];
      else if (args[i] === '--category' && args[i + 1]) category = args[++i];
    }

    if (!prompt) {
      console.error('Error: --prompt is required for enqueue.');
      process.exit(1);
    }

    await enqueueTask({ title, prompt, model, priority, category });
  } else if (command === 'status') {
    const asJson = args.includes('--json');
    await checkStatus(asJson);
  } else if (command === 'dispatch') {
    console.log('[*] Polling next pending task for local execution...');
    await checkStatus(false);
  } else {
    console.log('Usage: node scripts/hermes-bridge.mjs {enqueue|status|dispatch} [options]');
    console.log('Options for enqueue:');
    console.log('  --title <title>       Short task title');
    console.log('  --prompt <prompt>     Detailed task instruction');
    console.log('  --model <model>       Target inference model (default: flash)');
    console.log('  --priority <level>    Task priority (normal/high)');
    console.log('  --category <name>     Target specialist domain (default: web-engineer)');
  }
}

main().catch(err => {
  console.error('[FATAL]', err);
  process.exit(1);
});
