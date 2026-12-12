"""
Campus Pedestrian & Bus Boarding Congestion Engine
==================================================
Core backend logic for the Campus Transit Flow web application.

This module directly integrates and extends the validation, occupancy,
pedestrian-vehicle conflict detection, and safety recommendation rules from
`ips mini project 1.py` (`CampusCrowdManager`).
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from threading import Lock
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Constants & Domain Data
# ---------------------------------------------------------------------------

BUS_ROUTES: List[Dict[str, Any]] = [
    {
        "route_id": "B-101",
        "name": "North Campus Express",
        "bay": "Bay 1",
        "zone_id": "zone-a",
        "zone_name": "Zone A (Brown Canopy)",
        "zone_color": "#8B5A2B",
        "crosswalk_id": "crosswalk-north",
        "crosswalk_name": "North Signal Crosswalk",
        "path_id": "path-b101",
        "departure_offset_min": 6,
        "wave": "Wave 1",
        "destination": "North Gate & Science Park",
        "capacity": 50,
    },
    {
        "route_id": "B-204",
        "name": "Engineering & Hostels",
        "bay": "Bay 2",
        "zone_id": "zone-a",
        "zone_name": "Zone A (Brown Canopy)",
        "zone_color": "#8B5A2B",
        "crosswalk_id": "crosswalk-north",
        "crosswalk_name": "North Signal Crosswalk",
        "path_id": "path-b204",
        "departure_offset_min": 11,
        "wave": "Wave 2",
        "destination": "East Hostels & Engg. Block",
        "capacity": 55,
    },
    {
        "route_id": "B-305",
        "name": "City Metro Shuttle",
        "bay": "Bay 3",
        "zone_id": "zone-b",
        "zone_name": "Zone B (Blue Pavilion)",
        "zone_color": "#2563EB",
        "crosswalk_id": "crosswalk-south",
        "crosswalk_name": "South Signal Crosswalk",
        "path_id": "path-b305",
        "departure_offset_min": 15,
        "wave": "Wave 2",
        "destination": "Central Metro Station",
        "capacity": 60,
    },
    {
        "route_id": "B-408",
        "name": "South Gate Loop",
        "bay": "Bay 4",
        "zone_id": "zone-b",
        "zone_name": "Zone B (Blue Pavilion)",
        "zone_color": "#2563EB",
        "crosswalk_id": "crosswalk-south",
        "crosswalk_name": "South Signal Crosswalk",
        "path_id": "path-b408",
        "departure_offset_min": 21,
        "wave": "Wave 3",
        "destination": "South Gate & Medical Wing",
        "capacity": 45,
    },
    {
        "route_id": "B-512",
        "name": "Library & Sports Complex",
        "bay": "Bay 5",
        "zone_id": "zone-c",
        "zone_name": "Zone C (Warm Amber Deck)",
        "zone_color": "#F97316",
        "crosswalk_id": "crosswalk-south",
        "crosswalk_name": "South Signal Crosswalk",
        "path_id": "path-b512",
        "departure_offset_min": 26,
        "wave": "Wave 3",
        "destination": "Main Library & Stadium",
        "capacity": 40,
    },
]

BOARDING_WAVES: List[Dict[str, Any]] = [
    {
        "wave_id": "Wave 1",
        "label": "Wave 1 — Early Priority",
        "window": "Departs in 0–8 mins",
        "walk_rule": "Proceed to your designated crosswalk and waiting zone now.",
        "routes": ["B-101"],
        "badge_color": "#18794E",
    },
    {
        "wave_id": "Wave 2",
        "label": "Wave 2 — Mid-Peak Group",
        "window": "Departs in 9–18 mins",
        "walk_rule": "Hold in the Academic Quad staging plaza until T-6 mins.",
        "routes": ["B-204", "B-305"],
        "badge_color": "#2563EB",
    },
    {
        "wave_id": "Wave 3",
        "label": "Wave 3 — Next Departure",
        "window": "Departs in 19–30 mins",
        "walk_rule": "Stay clear of the driveway; walk to the crossing only when your countdown turns orange.",
        "routes": ["B-408", "B-512"],
        "badge_color": "#8B5A2B",
    },
]

GAMIFICATION_BADGES: List[Dict[str, Any]] = [
    {
        "id": "first_scout",
        "name": "Campus Flow Scout",
        "threshold": 1,
        "icon": "🧭",
        "description": "Submitted your first live crowding or traffic pulse.",
    },
    {
        "id": "crosswalk_guardian",
        "name": "Crosswalk Guardian",
        "threshold": 3,
        "icon": "🦺",
        "description": "3 helpful updates keeping student crossings safe!",
    },
    {
        "id": "peak_hero",
        "name": "Peak Hour Hero",
        "threshold": 5,
        "icon": "🏆",
        "description": "5 reports logged — guiding hundreds past rush-hour bottlenecks.",
    },
    {
        "id": "transit_legend",
        "name": "Campus Transit Legend",
        "threshold": 8,
        "icon": "🎓",
        "description": "8+ verified campus commuter pulses!",
    },
]

IMPACT_METRICS: Dict[str, Any] = {
    "before": {
        "avg_crossing_wait_sec": 145,
        "peak_zone_occupancy_pct": 118,
        "pedestrian_vehicle_conflicts_per_hour": 19,
        "avg_boarding_time_min": 14.5,
        "student_safety_score": 44,
    },
    "after": {
        "avg_crossing_wait_sec": 38,
        "peak_zone_occupancy_pct": 64,
        "pedestrian_vehicle_conflicts_per_hour": 2,
        "avg_boarding_time_min": 5.2,
        "student_safety_score": 93,
    },
}


# ---------------------------------------------------------------------------
# Core Logic Ported & Preserved from `ips mini project 1.py`
# ---------------------------------------------------------------------------


def parse_non_negative_int(
    value: Any,
    name: str,
    allow_blank: bool = False,
) -> Optional[int]:
    """
    Validate and parse a non-negative whole number.

    Mirrors `CampusCrowdManager.get_number` from `ips mini project 1.py`
    so validation behavior is 100% consistent across desktop and web.
    """
    if value is None:
        text = ""
    else:
        text = str(value).strip()

    if allow_blank and text == "":
        return None

    try:
        number = float(text)
        if number < 0 or not number.is_integer():
            raise ValueError
        return int(number)
    except ValueError as exc:
        raise ValueError(f"{name} must be a non-negative whole number.") from exc


@dataclass
class CrowdAssessmentResult:
    """Structured result returned by `assess_crowd_situation`."""

    students: Optional[int]
    capacity: int
    vehicles: int
    crossing: bool
    occupancy: Optional[float]
    progress_percent: float
    crowd_level: str
    status: str
    status_color: str
    safety_tier: str
    friendly_copy: str
    estimated_wait_sec: int
    driveway_flow_label: str
    alerts: List[str]
    recommendations: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def _compute_crossing_wait(
    vehicles: int,
    crossing: bool,
    occupancy: Optional[float],
) -> int:
    """Estimate safe pedestrian crossing wait time in seconds."""
    base_wait = 12 if vehicles == 0 else min(160, 18 + vehicles * 11)
    if crossing and vehicles > 0:
        base_wait += 25
    if occupancy is not None and occupancy > 80:
        base_wait += 15
    return int(base_wait)


def _classify_driveway_flow(vehicles: int) -> str:
    """Human-friendly label for driveway traffic flow."""
    if vehicles == 0:
        return "Clear (0 veh/min)"
    if vehicles <= 3:
        return f"Light ({vehicles} veh/min)"
    if vehicles <= 6:
        return f"Steady ({vehicles} veh/min)"
    return f"Heavy ({vehicles} veh/min)"


def assess_crowd_situation(
    students_raw: Any,
    capacity_raw: Any,
    vehicles_raw: Any,
    crossing: bool,
) -> CrowdAssessmentResult:
    """
    Run the exact crowd and traffic assessment logic from `ips mini project 1.py`
    and enrich it with web dashboard indicators (safety tier, friendly micro-copy,
    and estimated safe crossing wait times).
    """
    students = parse_non_negative_int(
        students_raw,
        "Student count",
        allow_blank=True,
    )
    capacity = parse_non_negative_int(
        capacity_raw,
        "Waiting area capacity",
    )
    vehicles = parse_non_negative_int(
        vehicles_raw,
        "Vehicle count",
    )

    if capacity is None or capacity == 0:
        raise ValueError("Waiting area capacity must be greater than zero.")
    if vehicles is None:
        vehicles = 0

    crossing_flag = bool(crossing)
    recommendations: List[str] = []
    alerts: List[str] = []

    if students is None:
        occupancy: Optional[float] = None
        crowd_level = "UNKNOWN"
        recommendations.append(
            "Student count is unknown. Observe or estimate "
            "the number of waiting students."
        )
        progress_percent = 0.0
    else:
        occupancy = round((students / capacity) * 100.0, 1)
        progress_percent = min(occupancy, 100.0)

        if occupancy < 50:
            crowd_level = "LOW CROWDING"
            recommendations.append("Continue monitoring the waiting area.")
            recommendations.append("Keep the pedestrian pathway clear.")
        elif occupancy <= 80:
            crowd_level = "MODERATE CROWDING"
            recommendations.append("Organize students into orderly boarding groups.")
            recommendations.append(
                "Prevent students from spreading into the vehicle lane."
            )
        else:
            crowd_level = "HIGH CROWDING"
            alerts.append("Waiting area occupancy is above 80%.")
            recommendations.append(
                "Control additional gathering in the crowded waiting area."
            )
            recommendations.append("Organize boarding in smaller groups.")

    # Pedestrian and vehicle interaction check (matches `ips mini project 1.py`)
    if crossing_flag and vehicles > 0:
        alerts.append("Students are crossing while vehicles are passing.")
        recommendations.append("Arrange supervised pedestrian crossing.")
        recommendations.append(
            "Coordinate vehicle movement to avoid pedestrian conflicts."
        )
    elif crossing_flag:
        recommendations.append("Ensure vehicles are stopped before students cross.")
    elif vehicles > 0:
        recommendations.append("Keep students away from the vehicle driveway.")

    if vehicles == 0:
        recommendations.append("Continue monitoring vehicle movement during boarding.")

    # Determine final status & color (matches `ips mini project 1.py`)
    if alerts:
        status = "ATTENTION REQUIRED"
        status_color = "#b42318"
        safety_tier = "High Congestion"
        friendly_copy = (
            "Whoa, peak rush alert! Hold at the Quad staging plaza, "
            "wait for the marshaled crosswalk signal, and board in your Wave group."
        )
    elif students is None:
        status = "OBSERVATION INCOMPLETE"
        status_color = "#946200"
        safety_tier = "Observation Incomplete"
        friendly_copy = (
            "Need eyes on the boarding zone! Tap a quick estimate or report "
            "so fellow commuters know when it's safe to cross."
        )
    elif crowd_level == "HIGH CROWDING":
        status = "HIGH CROWDING"
        status_color = "#b42318"
        safety_tier = "High Congestion"
        friendly_copy = (
            "Waiting canopies are packed! Hang back near the library steps "
            "until Wave 1 buses clear Bay 1 and Bay 2."
        )
    elif crowd_level == "MODERATE CROWDING":
        status = "MODERATE CROWDING"
        status_color = "#946200"
        safety_tier = "Moderate"
        friendly_copy = (
            "Campus is buzzing! Stick to your color-coded lane and use the "
            "marked crosswalk—no dashing across the driveway."
        )
    else:
        status = "LOW CROWDING"
        status_color = "#18794e"
        safety_tier = "Safe"
        friendly_copy = (
            "Smooth sailing! Plenty of room in the canopies—stroll over via "
            "your route's safe crosswalk."
        )

    return CrowdAssessmentResult(
        students=students,
        capacity=capacity,
        vehicles=vehicles,
        crossing=crossing_flag,
        occupancy=occupancy,
        progress_percent=progress_percent,
        crowd_level=crowd_level,
        status=status,
        status_color=status_color,
        safety_tier=safety_tier,
        friendly_copy=friendly_copy,
        estimated_wait_sec=_compute_crossing_wait(vehicles, crossing_flag, occupancy),
        driveway_flow_label=_classify_driveway_flow(vehicles),
        alerts=alerts,
        recommendations=recommendations,
    )


# ---------------------------------------------------------------------------
# Stateful Campus Live Simulation & Gamified Reporter Store
# ---------------------------------------------------------------------------


class CampusLiveHub:
    """
    Thread-safe in-memory hub powering the live dashboard, gamified reporter,
    and staggered boarding wave pass generator for demos.
    """

    def __init__(self) -> None:
        self._lock = Lock()
        self.reset_demo()

    def reset_demo(self) -> Dict[str, Any]:
        """Reset state to a realistic active mid-rush campus snapshot."""
        with self._lock:
            self._students: Optional[int] = 68
            self._capacity: int = 100
            self._vehicles: int = 4
            self._crossing: bool = False
            self._arrived_buses: List[str] = ["B-101"]
            self._reports_count: int = 2
            self._points: int = 40
            self._streak: int = 2
            self._report_feed: List[Dict[str, str]] = [
                {
                    "time": self._now_str(-4),
                    "tag": "Bus Arrived",
                    "message": "B-101 North Campus Express docked at Bay 1 (Zone A).",
                    "impact": "Wave 1 boarding active",
                },
                {
                    "time": self._now_str(-1),
                    "tag": "Crosswalk Clear",
                    "message": "North Signal Crosswalk flow steady; marshals guiding Wave 1.",
                    "impact": "Safe crossing window open",
                },
            ]
            return self._build_snapshot_unlocked()

    def apply_assessment(
        self,
        students_raw: Any,
        capacity_raw: Any,
        vehicles_raw: Any,
        crossing: bool,
    ) -> Dict[str, Any]:
        """Validate inputs with `assess_crowd_situation` and persist them."""
        result = assess_crowd_situation(
            students_raw=students_raw,
            capacity_raw=capacity_raw,
            vehicles_raw=vehicles_raw,
            crossing=crossing,
        )
        with self._lock:
            self._students = result.students
            self._capacity = result.capacity
            self._vehicles = result.vehicles
            self._crossing = result.crossing
            return self._build_snapshot_unlocked(precomputed=result)

    def load_sample_preset(self) -> Dict[str, Any]:
        """
        Apply the exact sample preset from `ips mini project 1.py`:
        students=90, capacity=100, vehicles=6, crossing=True.
        """
        return self.apply_assessment(90, 100, 6, True)

    def clear_preset(self) -> Dict[str, Any]:
        """
        Apply the exact clear/reset observation preset from `ips mini project 1.py`:
        students='', capacity=100, vehicles=0, crossing=False.
        """
        return self.apply_assessment("", 100, 0, False)

    def submit_quick_report(
        self,
        report_type: str,
        route_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Handle one-tap gamified student reports and update live metrics.

        Supported report types:
        - 'driveway_blocked'
        - 'waiting_zone_full'
        - 'bus_arrived'
        - 'crosswalk_clear'
        """
        with self._lock:
            current_students = 50 if self._students is None else self._students
            selected_route = route_id or "B-101"

            if report_type == "driveway_blocked":
                self._vehicles = min(20, self._vehicles + 4)
                self._crossing = True
                tag = "Driveway Blocked"
                msg = (
                    "Student report: vehicles queuing across driveway entrance near "
                    "North Crosswalk."
                )
                impact = "+4 veh/min & crossing alert raised"
                points_earned = 25
            elif report_type == "waiting_zone_full":
                self._students = max(current_students + 20, int(self._capacity * 0.92))
                tag = "Waiting Zone Full"
                msg = (
                    "Student report: waiting canopies nearing spillover — holding "
                    "Wave 2/3 in the Quad."
                )
                impact = "Occupancy pushed above 90%"
                points_earned = 25
            elif report_type == "bus_arrived":
                if selected_route not in self._arrived_buses:
                    self._arrived_buses.append(selected_route)
                self._students = max(0, current_students - 18)
                tag = "Bus Arrived"
                msg = (
                    f"Bus {selected_route} docked cleanly! Boarding current wave "
                    "and easing canopy density."
                )
                impact = "-18 waiting students"
                points_earned = 20
            elif report_type == "crosswalk_clear":
                self._crossing = False
                self._vehicles = max(0, self._vehicles - 2)
                tag = "Crosswalk Clear"
                msg = (
                    "All clear! Vehicles paused behind stop line and crosswalks "
                    "flowing smoothly."
                )
                impact = "Crossing conflict cleared"
                points_earned = 20
            else:
                raise ValueError(f"Unsupported report type: {report_type}")

            self._reports_count += 1
            self._streak += 1
            self._points += points_earned
            self._report_feed.insert(
                0,
                {
                    "time": self._now_str(0),
                    "tag": tag,
                    "message": msg,
                    "impact": f"+{points_earned} pts · {impact}",
                },
            )
            self._report_feed = self._report_feed[:8]

            return self._build_snapshot_unlocked()

    def build_wave_pass(self, route_id: str) -> Dict[str, Any]:
        """Generate a staggered boarding wave pass & walk schedule for a route."""
        route = next((r for r in BUS_ROUTES if r["route_id"] == route_id), BUS_ROUTES[0])
        wave = next(
            (w for w in BOARDING_WAVES if w["wave_id"] == route["wave"]),
            BOARDING_WAVES[0],
        )

        now = datetime.now()
        depart_dt = now + timedelta(minutes=route["departure_offset_min"])
        # Students should begin walking 5 minutes before departure (or now if <= 6 min)
        walk_lead_min = max(0, route["departure_offset_min"] - 5)
        walk_dt = now + timedelta(minutes=walk_lead_min)

        return {
            "route": route,
            "wave": wave,
            "departure_time_iso": depart_dt.isoformat(),
            "departure_time_label": depart_dt.strftime("%I:%M %p"),
            "walk_start_iso": walk_dt.isoformat(),
            "walk_start_label": "NOW" if walk_lead_min == 0 else walk_dt.strftime("%I:%M %p"),
            "walk_countdown_sec": walk_lead_min * 60,
            "departure_countdown_sec": route["departure_offset_min"] * 60,
            "pass_code": f"CAMPUS-{route['route_id']}-{wave['wave_id'].replace(' ', '').upper()}",
        }

    def get_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            return self._build_snapshot_unlocked()

    def _build_snapshot_unlocked(
        self,
        precomputed: Optional[CrowdAssessmentResult] = None,
    ) -> Dict[str, Any]:
        assessment = precomputed or assess_crowd_situation(
            students_raw="" if self._students is None else self._students,
            capacity_raw=self._capacity,
            vehicles_raw=self._vehicles,
            crossing=self._crossing,
        )

        unlocked_badges = [
            {
                **badge,
                "unlocked": self._reports_count >= badge["threshold"],
            }
            for badge in GAMIFICATION_BADGES
        ]

        return {
            "assessment": assessment.to_dict(),
            "routes": BUS_ROUTES,
            "waves": BOARDING_WAVES,
            "arrived_buses": list(self._arrived_buses),
            "gamification": {
                "reports_count": self._reports_count,
                "points": self._points,
                "streak": self._streak,
                "badges": unlocked_badges,
                "feed": list(self._report_feed),
            },
            "impact": IMPACT_METRICS,
        }

    @staticmethod
    def _now_str(offset_minutes: int) -> str:
        ts = datetime.now() + timedelta(minutes=offset_minutes)
        return ts.strftime("%I:%M %p")
