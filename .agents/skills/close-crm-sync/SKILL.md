---
name: close-crm-sync
description: Manage and synchronize Ziaflow leads, contacts, activities, and opportunity pipelines inside Close CRM.
---

# Close CRM Synchronization Skill

This skill allows agents to interface with Close CRM via the Close REST API (`https://api.close.com/api/v1/`).

## Capabilities
- Search leads by email, phone, or company domain.
- Create new leads and associated contacts from website inquiries.
- Log calls, notes, SMS, and emails to a lead's timeline.
- Retrieve pipeline status, stage probabilities, and deal values.

## Usage Guidelines & Safeguards
1. **Authentication:** Uses `CLOSE_API_KEY` from environment variables via Basic Auth (`api_key:`).
2. **Idempotency:** Always search for an existing lead by domain or primary email before creating a new lead to prevent duplicate records.
3. **Guardrail:** Never call `DELETE /api/v1/lead/{id}/` or `DELETE /api/v1/contact/{id}/`.
4. **Circuit Breaker:** Maximum 2 API attempts. If an HTTP 4xx error occurs, do not retry. Report the error immediately.
