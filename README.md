# Campus Transit Flow — Pedestrian & Bus Boarding Management Web App

A modular Python & Flask web application designed to solve peak-hour campus bus boarding crowding and pedestrian–vehicle driveway conflicts.

## Project Structure
- `app.py` — Flask server entry point and JSON API endpoints (`/api/assess`, `/api/preset/*`, `/api/report`, `/api/wave-pass/<route_id>`).
- `campus_crowd_engine.py` — Backend crowd assessment engine integrating and extending the validation, occupancy, and safety recommendation rules from `ips mini project 1.py`, along with staggered boarding wave scheduling, bus bay definitions, and gamified reporting state.
- `ips mini project 1.py` — Original Tkinter desktop prototype (preserved intact).
- `templates/index.html` — Responsive single-page academic interface across 5 modules.
- `static/css/styles.css` — Custom Royal Cream (`#FDFBF7`), Deep Maroon (`#7A1C1C`), Classic Navy (`#1E3A8A`), and Warm Orange (`#F97316`) theme styling.
- `static/js/app.js` — Interactive dashboard sync, SVG crossing & bus bay route filtering, live countdown timers, and gamified reporter.
- `tests/test_engine.py` — Unit and API integration tests.

## Running Locally
```powershell
pip install -r requirements.txt
python app.py
```
Then open `http://127.0.0.1:5000` in your browser.

## Running Tests
```powershell
python -m unittest discover -s tests -v
```
