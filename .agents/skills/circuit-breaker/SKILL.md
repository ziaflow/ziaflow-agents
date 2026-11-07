---
name: circuit-breaker
description: Operational rules and safeguards to prevent infinite retry loops, tool spamming, and cascade failures across agents.
---

# Agent Circuit Breaker Skill

This skill enforces deterministic termination rules on error states across all Hermes agents and subagents.

## Core Rules
1. **Rule of 2 (Retry Cap):**
   - Any external API call, shell command, or subagent invocation that fails must NOT be retried more than twice.
   - 1st failure: Check arguments, wait backoff (2s), retry once if transient.
   - 2nd failure: Immediately abort the operation.
2. **Immediate Halts (Zero Retries)**:
   - HTTP 400 (Bad Request / Schema validation)
   - HTTP 401 / 403 (Authentication or Permissions)
   - File Not Found / Path Denied
   - Syntax Errors in Code / Missing Module
   - **HTTP 429 Rate Limit:** If primary provider is exhausted, immediately activate configured fallback chain rather than retrying. Fallback order: Free Gemini (Flash-Lite) → ChatGPT subscription tier → Groq/OpenRouter free tiers → Local Ollama/vLLM → Paid Gemini flagship
3. **Escalation Protocol:**
   - Format error as a clean diagnostic block:
     ```
     [CIRCUIT BREAKER TRIGGERED]
     Agent: <profile_name>
     Action: <action_attempted>
     Status: FAILED after <count> attempts
     Root Cause: <exact_error_message>
     Suggested Fix: <remedy>
     ```
   - Request human direction via chat/Telegram.
