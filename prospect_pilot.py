"""Offline, fixture-only prospect intake demonstration; not a production worker.

No external input, network access, persistence, agent calls, or business actions.
The generated package is an example for human review, not an actual review.
"""
import json


FIXTURES = {
    "new": {"event_id": "synthetic-001", "company": "Example North", "service": "website"},
    "duplicate": {"event_id": "synthetic-002", "company": "Example Existing", "service": "website"},
    "missing": {"event_id": "synthetic-003", "company": "Example South", "service": ""},
}
EXISTING_COMPANIES = frozenset({"Example Existing"})


def prepare(fixture_name):
    """Prepare a deterministic package solely from the bundled synthetic cases."""
    if fixture_name not in FIXTURES:
        raise ValueError("Unknown synthetic fixture")
    case = FIXTURES[fixture_name]
    duplicate = case["company"] in EXISTING_COMPANIES
    missing = not case["service"]
    concerns = []
    if duplicate:
        concerns.append("Possible duplicate in synthetic fixture data")
    if missing:
        concerns.append("Requested service is missing")
    return {
        "synthetic": True,
        "event_id": case["event_id"],
        "company": case["company"],
        "service": case["service"] or None,
        "source": "bundled synthetic fixture",
        "concerns": concerns,
        "recommendation": "Resolve concerns before considering follow-up" if concerns else "Review inquiry",
        "review_status": "not_reviewed",
        "approval_status": "pending_human_approval",
        "business_actions": [],
    }


def main():
    for name in FIXTURES:
        print(json.dumps(prepare(name), sort_keys=True))


if __name__ == "__main__":
    main()
