---
name: customer-io-journeys
description: Trigger customer lifecycle events, update user attributes, and manage campaign enrollments in Customer.io.
---

# Customer.io Journeys Skill

This skill allows agents to interface with Customer.io's Track API (`https://track.customer.io/api/v1/`) and App API.

## Capabilities
- Identify customers by unique ID / email and attach profile attributes (plan, role, signup_date).
- Send custom behavioral events (e.g. `completed_demo_request`, `viewed_pricing`, `initiated_checkout`).
- Manage segment assignments and trigger transactional workflows.

## Usage Guidelines & Safeguards
1. **Authentication:** Uses `CUSTOMER_IO_SITE_ID` and `CUSTOMER_IO_API_KEY`.
2. **Safety:** Never trigger bulk marketing campaigns without explicit confirmation.
3. **Circuit Breaker:** Wrap all event pushes in circuit breaker logic. On failure, queue events locally in `data/event_queue.jsonl` rather than infinitely retrying against the network.
