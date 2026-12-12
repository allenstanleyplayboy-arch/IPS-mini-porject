"""Unit and API integration tests for Campus Transit Flow."""

import unittest

from app import create_app
from campus_crowd_engine import assess_crowd_situation, parse_non_negative_int


class TestCrowdAssessmentEngine(unittest.TestCase):
    """Verify parity with `ips mini project 1.py` rules and web enrichments."""

    def test_parse_non_negative_int_valid(self):
        self.assertIsNone(parse_non_negative_int("", "Student count", allow_blank=True))
        self.assertEqual(parse_non_negative_int("90", "Student count"), 90)
        self.assertEqual(parse_non_negative_int("100.0", "Capacity"), 100)

    def test_parse_non_negative_int_invalid(self):
        with self.assertRaises(ValueError):
            parse_non_negative_int("-5", "Student count")
        with self.assertRaises(ValueError):
            parse_non_negative_int("12.5", "Student count")
        with self.assertRaises(ValueError):
            parse_non_negative_int("abc", "Vehicle count")

    def test_zero_capacity_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            assess_crowd_situation(20, 0, 2, False)
        self.assertIn("greater than zero", str(ctx.exception))

    def test_unknown_students_status(self):
        res = assess_crowd_situation("", 100, 0, False)
        self.assertIsNone(res.students)
        self.assertIsNone(res.occupancy)
        self.assertEqual(res.crowd_level, "UNKNOWN")
        self.assertEqual(res.status, "OBSERVATION INCOMPLETE")
        self.assertEqual(res.status_color, "#946200")

    def test_low_moderate_high_thresholds(self):
        low = assess_crowd_situation(40, 100, 0, False)
        self.assertEqual(low.crowd_level, "LOW CROWDING")
        self.assertEqual(low.status, "LOW CROWDING")
        self.assertEqual(low.safety_tier, "Safe")

        mod = assess_crowd_situation(80, 100, 2, False)
        self.assertEqual(mod.crowd_level, "MODERATE CROWDING")
        self.assertEqual(mod.status, "MODERATE CROWDING")
        self.assertEqual(mod.safety_tier, "Moderate")

        high = assess_crowd_situation(85, 100, 0, False)
        self.assertEqual(high.crowd_level, "HIGH CROWDING")
        self.assertEqual(high.status, "ATTENTION REQUIRED")
        self.assertIn("Waiting area occupancy is above 80%.", high.alerts)

    def test_sample_preset_matches_original_logic(self):
        res = assess_crowd_situation(90, 100, 6, True)
        self.assertEqual(res.occupancy, 90.0)
        self.assertEqual(res.status, "ATTENTION REQUIRED")
        self.assertEqual(len(res.alerts), 2)
        self.assertIn("Students are crossing while vehicles are passing.", res.alerts)


class TestFlaskRoutes(unittest.TestCase):
    """Verify Flask HTTP routes and interactive state updates."""

    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_home_page_renders(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("Campus Transit Flow", html)
        self.assertIn("Safe-Crossing &amp; Bus Bay Zone Map", html)

    def test_assess_endpoint_validation_and_success(self):
        bad = self.client.post(
            "/api/assess",
            json={"students": "-1", "capacity": "100", "vehicles": "2", "crossing": False},
        )
        self.assertEqual(bad.status_code, 400)
        self.assertFalse(bad.get_json()["ok"])

        good = self.client.post(
            "/api/assess",
            json={"students": "35", "capacity": "100", "vehicles": "1", "crossing": False},
        )
        self.assertEqual(good.status_code, 200)
        data = good.get_json()["data"]
        self.assertEqual(data["assessment"]["status"], "LOW CROWDING")

    def test_presets_and_quick_reports(self):
        sample = self.client.post("/api/preset/sample").get_json()["data"]
        self.assertEqual(sample["assessment"]["students"], 90)
        self.assertTrue(sample["assessment"]["crossing"])

        cleared = self.client.post("/api/preset/clear").get_json()["data"]
        self.assertIsNone(cleared["assessment"]["students"])
        self.assertEqual(cleared["assessment"]["status"], "OBSERVATION INCOMPLETE")

        reported = self.client.post(
            "/api/report",
            json={"report_type": "driveway_blocked", "route_id": "B-101"},
        ).get_json()["data"]
        self.assertTrue(reported["assessment"]["crossing"])
        self.assertGreater(reported["gamification"]["points"], 40)

    def test_wave_pass_endpoint(self):
        resp = self.client.get("/api/wave-pass/B-305")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()["data"]
        self.assertEqual(data["route"]["route_id"], "B-305")
        self.assertEqual(data["wave"]["wave_id"], "Wave 2")


if __name__ == "__main__":
    unittest.main()
