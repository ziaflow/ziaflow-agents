# Ziaflow Sales Pipeline Playbook (Close CRM Integration)

## 1. Single Source of Truth
- **Primary CRM:** Close CRM (`close-crm-sync`)
- **Master Records:** `clients.db` / Close Leads & Contacts API
- **Guardrail:** Inbound webhooks parse untrusted payloads into staging tables before sync. Direct write to production customer records requires schema validation.

## 2. Deal Stages & Lifecycle Progression
1. **Stage 1 — Inbound Lead Captured:**
   - Source: Website Contact Form (`generate_lead`), Cal.com booking, or email inquiry.
   - SLA: Automated intake triage within 15 minutes; human review within 4 business hours.
2. **Stage 2 — Qualified Prospect (Discovery):**
   - Criteria: Verified local service pro or SMB in Arizona / Mountain West requiring automated workflows, Astro modern stack, or custom CRM integration.
   - Minimum Monthly Contract Value: $2,500/mo or $7,500 project baseline.
3. **Stage 3 — Technical Proposal / Architecture Review:**
   - Scope: System topology, database schema migration (Supabase), automation design (Hermes/Make/Vercel).
4. **Stage 4 — Contract Negotiation & Outbound Gate:**
   - SOW and contract dispatch staged in `storage/outbox/pending/` for Jeremy's signoff.
5. **Stage 5 — Closed-Won:**
   - Triggers customer onboarding in Customer.io (`customer-io-journeys`) and project creation in Linear.
