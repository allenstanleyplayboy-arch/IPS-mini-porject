"""
Campus Transit Flow — Flask Web Application
===========================================
Entry point for the Campus Pedestrian & Bus Boarding Congestion Management System.

Run locally:
    python app.py
"""

from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from campus_crowd_engine import CampusLiveHub


def create_app() -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    hub = CampusLiveHub()

    @app.get("/")
    def index():
        snapshot = hub.get_snapshot()
        default_pass = hub.build_wave_pass("B-101")
        return render_template(
            "index.html",
            initial_state=snapshot,
            default_pass=default_pass,
        )

    @app.get("/api/state")
    def api_state():
        return jsonify({"ok": True, "data": hub.get_snapshot()})

    @app.post("/api/assess")
    def api_assess():
        payload = request.get_json(silent=True) or {}
        try:
            snapshot = hub.apply_assessment(
                students_raw=payload.get("students", ""),
                capacity_raw=payload.get("capacity", 100),
                vehicles_raw=payload.get("vehicles", 0),
                crossing=bool(payload.get("crossing", False)),
            )
            return jsonify({"ok": True, "data": snapshot})
        except ValueError as err:
            return jsonify({"ok": False, "error": str(err)}), 400

    @app.post("/api/preset/<preset_name>")
    def api_preset(preset_name: str):
        if preset_name == "sample":
            return jsonify({"ok": True, "data": hub.load_sample_preset()})
        if preset_name == "clear":
            return jsonify({"ok": True, "data": hub.clear_preset()})
        if preset_name == "demo":
            return jsonify({"ok": True, "data": hub.reset_demo()})
        return jsonify({"ok": False, "error": f"Unknown preset: {preset_name}"}), 404

    @app.post("/api/report")
    def api_report():
        payload = request.get_json(silent=True) or {}
        report_type = payload.get("report_type", "")
        route_id = payload.get("route_id")
        try:
            snapshot = hub.submit_quick_report(report_type, route_id=route_id)
            return jsonify({"ok": True, "data": snapshot})
        except ValueError as err:
            return jsonify({"ok": False, "error": str(err)}), 400

    @app.get("/api/wave-pass/<route_id>")
    def api_wave_pass(route_id: str):
        wave_pass = hub.build_wave_pass(route_id)
        return jsonify({"ok": True, "data": wave_pass})

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
