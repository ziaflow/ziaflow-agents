#!/usr/bin/env python3
"""ZIA-13: isolated important-mail route pilot.

Run: python3 docs/pilots/zia13_important_mail_fixture.py
Uses Python's standard library. No network, credentials, real inbox or side effects.
The synthetic label classifier is shared by both arms; it does NOT validate
production importance rules. Count only replayed pre-classifier tool payload
bytes, not provider tokens, cache behavior, costs, or model calls.
"""
from __future__ import annotations

import json
import unittest

FIELDS = ("id", "subject", "labels")
PAGE_SIZE = 2
MAX_PAGES = 4
ROUTE = "mail.list_unread_metadata"  # fixture name, not a verified MCP action ID
SIGNALS = frozenset({"vip", "security", "urgent"})

MAIL = (
    {"id": "m1", "unread": True, "subject": "Security notice", "labels": ["security"]},
    {"id": "m2", "unread": True, "subject": "Weekly newsletter", "labels": ["bulk"]},
    {"id": "m3", "unread": True, "subject": "Partner reply", "labels": ["vip"]},
    {"id": "m1", "unread": True, "subject": "Security notice", "labels": ["security"]},
    {"id": "m4", "unread": False, "subject": "Old security notice", "labels": ["security"]},
    {"id": "m5", "unread": True, "subject": "Urgent account question", "labels": ["urgent"]},
)

def byte_count(value):
    return len(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode())

class FixtureMailbox:
    def __init__(self, *, deny=False, rows=MAIL):
        self.deny = deny
        self.rows = rows
        self.trace = []
        self.payload_bytes = 0

    def record(self, call, result):
        self.trace.append(call)
        self.payload_bytes += byte_count(result)
        return result

    def discover(self):
        # Deliberately uses simple illustrative schemas, not sampled production data.
        return self.record("discover", [{"name": ROUTE}] + [
            {"name": f"unrelated.tool.{n}", "description": "Synthetic discovery entry",
             "arguments": {"query": "string", "options": "object"}} for n in range(12)
        ])

    def read_page(self, offset, *, fields):
        if self.deny:
            self.trace.append("read-denied")
            raise PermissionError("fixture route unavailable or unauthorized")
        unread = [r for r in self.rows if r["unread"]]
        page = unread[offset:offset + PAGE_SIZE]
        if fields:
            page = [{k: r[k] for k in fields} for r in page]
        else:
            page = [dict(r, body="Synthetic irrelevant body content. " * 24) for r in page]
        end = offset + len(page)
        return self.record("read_page", {"items": page, "next": end if end < len(unread) else None})

def monitor(box, *, known_route, seen=frozenset(), route_available=True):
    # Return proposals only. No alert, durable write or mail mutation.
    # Keep the checkpoint unchanged on incomplete/unauthorized reads.
    if known_route and not route_available:
        return "route_unavailable", (), seen
    if not known_route:
        box.discover()
    found = {}
    offset = 0
    for _ in range(MAX_PAGES):
        try:
            page = box.read_page(offset, fields=FIELDS if known_route else ())
        except PermissionError:
            return "route_unavailable", (), seen
        for row in page["items"]:
            if SIGNALS.intersection(row["labels"]) and row["id"] not in seen:
                found.setdefault(row["id"], row["subject"])
        next_offset = page["next"]
        if next_offset is None:
            return "ok", tuple(found.items()), frozenset(seen).union(found)
        # The fixture uses integer offsets, not provider-defined opaque cursors.
        # A gap, replay or stall cannot certify complete coverage.
        if type(next_offset) is not int or not page["items"] or next_offset != offset + len(page["items"]):
            return "invalid_page", (), seen
        offset = next_offset
    return "incomplete_page_budget", (), seen

class Pilot(unittest.TestCase):
    def test_same_important_messages_and_no_duplicates(self):
        broad, narrow = FixtureMailbox(), FixtureMailbox()
        original = monitor(broad, known_route=False)
        variant = monitor(narrow, known_route=True)
        self.assertEqual(original, variant)
        self.assertEqual([i for i, _ in variant[1]], ["m1", "m3", "m5"])
        self.assertEqual(monitor(FixtureMailbox(), known_route=True, seen=variant[2])[1], ())

    def test_no_events_for_empty_mailbox(self):
        self.assertEqual(monitor(FixtureMailbox(rows=[]), known_route=True), ("ok", (), frozenset()))

    def test_denied_route_stops_without_discovery_or_checkpoint_changes(self):
        prior = frozenset({"already-seen"})
        denied = FixtureMailbox(deny=True)
        self.assertEqual(monitor(denied, known_route=True, seen=prior), ("route_unavailable", (), prior))
        self.assertEqual(denied.trace, ["read-denied"])
        missing = FixtureMailbox()
        self.assertEqual(monitor(missing, known_route=True, route_available=False, seen=prior),
                         ("route_unavailable", (), prior))
        self.assertEqual(missing.trace, [])

    def test_page_budget_does_not_claim_complete_or_advance_checkpoint(self):
        prior = frozenset({"already-seen"})
        box = FixtureMailbox(rows=MAIL * 3)
        self.assertEqual(monitor(box, known_route=True, seen=prior), ("incomplete_page_budget", (), prior))
        self.assertEqual(box.trace, ["read_page"] * MAX_PAGES)

    def test_noncontiguous_offsets_never_advance_checkpoint(self):
        prior = frozenset({"already-seen"})

        class BrokenCursor(FixtureMailbox):
            def __init__(self, cursor):
                super().__init__()
                self.cursor = cursor

            def read_page(self, offset, *, fields):
                result = super().read_page(offset, fields=fields)
                if offset == 0:
                    result["next"] = self.cursor
                return result

        for cursor in (4, 0, "2"):
            with self.subTest(cursor=cursor):
                box = BrokenCursor(cursor)
                self.assertEqual(monitor(box, known_route=True, seen=prior), ("invalid_page", (), prior))
                self.assertEqual(box.trace, ["read_page"])

    def test_fixture_payload_and_read_count(self):
        broad, narrow = FixtureMailbox(), FixtureMailbox()
        monitor(broad, known_route=False)
        monitor(narrow, known_route=True)
        self.assertEqual(broad.trace, ["discover", "read_page", "read_page", "read_page"])
        self.assertEqual(narrow.trace, ["read_page", "read_page", "read_page"])
        self.assertLess(narrow.payload_bytes, broad.payload_bytes)
        print(f"Fixture only: {broad.payload_bytes} -> {narrow.payload_bytes} serialized tool response bytes;"
              f" {len(broad.trace)} -> {len(narrow.trace)} mocked tool calls; zero model/mail calls.")

if __name__ == "__main__":
    unittest.main(verbosity=2)
