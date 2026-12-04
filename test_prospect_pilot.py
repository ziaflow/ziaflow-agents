"""Tests for the offline prospect-intake fixture demonstration."""
import unittest
from unittest import mock
import socket

import prospect_pilot


class ProspectPilotTests(unittest.TestCase):
    def test_all_cases_stop_for_human_approval_without_actions(self):
        with mock.patch.object(socket.socket, "connect", side_effect=AssertionError("network forbidden")):
            packages = [prospect_pilot.prepare(name) for name in prospect_pilot.FIXTURES]
        for package in packages:
            with self.subTest(event_id=package["event_id"]):
                self.assertTrue(package["synthetic"])
                self.assertEqual("not_reviewed", package["review_status"])
                self.assertEqual("pending_human_approval", package["approval_status"])
                self.assertEqual([], package["business_actions"])
                self.assertEqual("bundled synthetic fixture", package["source"])

    def test_duplicates_and_missing_service_are_flagged(self):
        self.assertTrue(prospect_pilot.prepare("duplicate")["concerns"])
        self.assertTrue(prospect_pilot.prepare("missing")["concerns"])
        self.assertEqual([], prospect_pilot.prepare("new")["concerns"])

    def test_repeated_input_is_deterministic(self):
        self.assertEqual(prospect_pilot.prepare("new"), prospect_pilot.prepare("new"))

    def test_unknown_input_is_rejected(self):
        with self.assertRaises(ValueError):
            prospect_pilot.prepare("real-prospect")


if __name__ == "__main__":
    unittest.main()
