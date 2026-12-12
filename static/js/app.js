/**
 * Campus Transit Flow — Frontend Interactive Controller
 * Handles live dashboard updates, interactive crossing map filtering,
 * staggered wave countdowns, gamified crowd reporting, and impact metrics.
 */

(function () {
  "use strict";

  const initialStateEl = document.getElementById("initial-state-data");
  const initialPassEl = document.getElementById("initial-pass-data");

  let appState = JSON.parse(initialStateEl.textContent);
  let activePass = JSON.parse(initialPassEl.textContent);
  let selectedRouteId = appState.routes[0].route_id;
  let remainingWalkSec = activePass.walk_countdown_sec || 0;
  let countdownHandle = null;

  // -------------------------------------------------------------------------
  // Tab Navigation
  // -------------------------------------------------------------------------
  const tabButtons = document.querySelectorAll(".nav-tab");
  const tabPanels = document.querySelectorAll(".tab-panel");

  function switchTab(tabName) {
    tabButtons.forEach((btn) => {
      const isActive = btn.dataset.tab === tabName;
      btn.classList.toggle("active", isActive);
      btn.setAttribute("aria-selected", String(isActive));
    });
    tabPanels.forEach((panel) => {
      panel.classList.toggle("active", panel.id === `tab-${tabName}`);
    });
  }

  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.tab));
  });

  document.querySelectorAll("[data-jump-tab]").forEach((btn) => {
    btn.addEventListener("click", () => switchTab(btn.dataset.jumpTab));
  });

  // -------------------------------------------------------------------------
  // API Helpers
  // -------------------------------------------------------------------------
  async function postJson(url, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload || {}),
    });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      throw new Error(data.error || "Request failed");
    }
    return data.data;
  }

  // -------------------------------------------------------------------------
  // Render: Dashboard & Header Status
  // -------------------------------------------------------------------------
  function renderDashboard() {
    const a = appState.assessment;

    // Header pill
    const headerPillText = document.getElementById("header-safety-text");
    const headerDot = document.getElementById("header-pulse-dot");
    headerPillText.textContent = `${a.safety_tier} · ${a.status}`;
    if (a.safety_tier === "Safe") {
      headerDot.style.background = "#22c55e";
    } else if (a.safety_tier === "Moderate" || a.safety_tier === "Observation Incomplete") {
      headerDot.style.background = "#f59e0b";
    } else {
      headerDot.style.background = "#ef4444";
    }

    document.getElementById("header-points").textContent = appState.gamification.points;
    document.getElementById("header-streak").textContent = appState.gamification.streak;

    // Banner styling
    const banner = document.getElementById("safety-banner");
    banner.classList.remove("tier-safe", "tier-moderate", "tier-high");
    if (a.safety_tier === "Safe") {
      banner.classList.add("tier-safe");
    } else if (a.safety_tier === "High Congestion") {
      banner.classList.add("tier-high");
    } else {
      banner.classList.add("tier-moderate");
    }

    document.getElementById("safety-tier-badge").textContent = a.safety_tier;
    document.getElementById("assessment-status").textContent = a.status;
    document.getElementById("friendly-copy").textContent = a.friendly_copy;

    // KPI Cards
    const occText = a.occupancy === null ? "Unknown" : `${a.occupancy.toFixed(1)}%`;
    document.getElementById("kpi-occupancy").textContent = occText;
    const bar = document.getElementById("occupancy-bar");
    bar.style.width = `${a.progress_percent}%`;
    bar.style.background =
      a.progress_percent > 80
        ? "linear-gradient(90deg, #8b5a2b, #f97316)"
        : a.progress_percent >= 50
        ? "linear-gradient(90deg, #2563eb, #f97316)"
        : "linear-gradient(90deg, #22c55e, #2563eb)";

    const studentLabel = a.students === null ? "Unknown" : a.students;
    document.getElementById("kpi-students-meta").textContent = `${studentLabel} of ${a.capacity} waiting zone capacity`;

    document.getElementById("kpi-flow").textContent = a.driveway_flow_label;
    document.getElementById("kpi-crossing-meta").textContent = a.crossing
      ? "Active pedestrian crossing detected!"
      : "Pedestrians holding clear of driveway";

    document.getElementById("kpi-wait").textContent = `${a.estimated_wait_sec} sec`;
    document.getElementById("kpi-crowd-level").textContent = `Assessment: ${a.crowd_level}`;

    // Sync form inputs to match state
    document.getElementById("input-students").value = a.students === null ? "" : String(a.students);
    document.getElementById("input-capacity").value = String(a.capacity);
    document.getElementById("input-vehicles").value = String(a.vehicles);
    document.getElementById("input-crossing").checked = Boolean(a.crossing);

    // Alerts
    const alertChip = document.getElementById("alert-count-chip");
    alertChip.textContent = `${a.alerts.length} ${a.alerts.length === 1 ? "Alert" : "Alerts"}`;

    const alertsContainer = document.getElementById("alerts-container");
    alertsContainer.innerHTML = "";
    if (a.alerts.length === 0) {
      const okBox = document.createElement("div");
      okBox.className = "alert-item alert-ok";
      okBox.textContent = "✓ No active pedestrian–vehicle safety alerts.";
      alertsContainer.appendChild(okBox);
    } else {
      a.alerts.forEach((msg) => {
        const box = document.createElement("div");
        box.className = "alert-item alert-danger";
        box.textContent = `⚠ ${msg}`;
        alertsContainer.appendChild(box);
      });
    }

    // Recommendations
    const recList = document.getElementById("recommendations-list");
    recList.innerHTML = "";
    a.recommendations.forEach((rec) => {
      const li = document.createElement("li");
      li.textContent = rec;
      recList.appendChild(li);
    });
  }

  // -------------------------------------------------------------------------
  // Observation Form & Presets
  // -------------------------------------------------------------------------
  const form = document.getElementById("assessment-form");
  const errorBox = document.getElementById("form-error-box");

  function showFormError(msg) {
    errorBox.textContent = msg;
    errorBox.classList.remove("hidden");
  }

  function clearFormError() {
    errorBox.textContent = "";
    errorBox.classList.add("hidden");
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFormError();
    try {
      const nextState = await postJson("/api/assess", {
        students: document.getElementById("input-students").value,
        capacity: document.getElementById("input-capacity").value,
        vehicles: document.getElementById("input-vehicles").value,
        crossing: document.getElementById("input-crossing").checked,
      });
      appState = nextState;
      renderAll();
    } catch (err) {
      showFormError(err.message);
    }
  });

  document.getElementById("btn-load-sample").addEventListener("click", async () => {
    clearFormError();
    appState = await postJson("/api/preset/sample");
    renderAll();
  });

  document.getElementById("btn-clear-obs").addEventListener("click", async () => {
    clearFormError();
    appState = await postJson("/api/preset/clear");
    renderAll();
  });

  document.getElementById("btn-reset-demo").addEventListener("click", async () => {
    clearFormError();
    appState = await postJson("/api/preset/demo");
    renderAll();
  });

  // -------------------------------------------------------------------------
  // Render: Interactive Safe-Crossing & Bus Bay Map
  // -------------------------------------------------------------------------
  function renderMap() {
    const filterBar = document.getElementById("map-route-filters");
    filterBar.innerHTML = "";

    appState.routes.forEach((route) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `route-pill ${route.route_id === selectedRouteId ? "active" : ""}`;
      btn.textContent = `${route.route_id} · ${route.bay}`;
      btn.addEventListener("click", () => {
        selectedRouteId = route.route_id;
        renderMap();
      });
      filterBar.appendChild(btn);
    });

    const activeRoute =
      appState.routes.find((r) => r.route_id === selectedRouteId) || appState.routes[0];

    // Highlight active safe path
    document.querySelectorAll(".safe-path").forEach((p) => {
      p.classList.toggle("active-path", p.id === activeRoute.path_id);
    });

    // Highlight active zone and dim others
    document.querySelectorAll(".map-zone").forEach((zoneEl) => {
      zoneEl.classList.toggle("dimmed", zoneEl.id !== activeRoute.zone_id);
    });

    // Highlight active bay and show arrived status dots
    document.querySelectorAll(".map-bay").forEach((bayEl) => {
      const routeId = bayEl.dataset.route;
      const isSelected = routeId === activeRoute.route_id;
      bayEl.classList.toggle("highlighted", isSelected);
      bayEl.classList.toggle("dimmed", !isSelected);

      const dot = bayEl.querySelector(".bay-status-dot");
      if (dot) {
        const hasArrived = appState.arrived_buses.includes(routeId);
        dot.setAttribute("fill", hasArrived ? "#22C55E" : "#334155");
      }
    });

    // Sidebar Details
    document.getElementById("map-detail-wave").textContent = activeRoute.wave;
    document.getElementById("map-detail-title").textContent = `${activeRoute.route_id} · ${activeRoute.name}`;
    document.getElementById("map-detail-dest").textContent = `Destination: ${activeRoute.destination}`;
    document.getElementById("map-detail-bay").textContent = activeRoute.bay;
    document.getElementById("map-detail-zone").textContent = activeRoute.zone_name;
    document.getElementById("map-detail-crosswalk").textContent = activeRoute.crosswalk_name;

    const a = appState.assessment;
    document.getElementById("map-detail-alert").textContent =
      a.crossing && a.vehicles > 0
        ? "CAUTION: Wait for marshal stop signal!"
        : `Est. crossing wait: ${a.estimated_wait_sec} sec`;
  }

  // Allow clicking directly on SVG bus bays
  document.querySelectorAll(".map-bay").forEach((bayEl) => {
    bayEl.style.cursor = "pointer";
    bayEl.addEventListener("click", () => {
      selectedRouteId = bayEl.dataset.route;
      renderMap();
    });
  });

  // -------------------------------------------------------------------------
  // Render: Smart Boarding Wave Scheduler & Countdown Timer
  // -------------------------------------------------------------------------
  function populateRouteSelects() {
    const waveSelect = document.getElementById("wave-route-select");
    const reportSelect = document.getElementById("report-route-select");
    const prevWaveVal = waveSelect.value || selectedRouteId;
    const prevRepVal = reportSelect.value || selectedRouteId;

    waveSelect.innerHTML = "";
    reportSelect.innerHTML = "";

    appState.routes.forEach((route) => {
      const opt1 = document.createElement("option");
      opt1.value = route.route_id;
      opt1.textContent = `${route.route_id} — ${route.name} (${route.wave}, in ${route.departure_offset_min} min)`;
      waveSelect.appendChild(opt1);

      const opt2 = document.createElement("option");
      opt2.value = route.route_id;
      opt2.textContent = `${route.route_id} — ${route.name} (${route.bay})`;
      reportSelect.appendChild(opt2);
    });

    waveSelect.value = prevWaveVal;
    reportSelect.value = prevRepVal;
  }

  function renderWavesList() {
    const container = document.getElementById("wave-cards-container");
    container.innerHTML = "";

    appState.waves.forEach((wave) => {
      const isSelectedWave = activePass.wave.wave_id === wave.wave_id;
      const div = document.createElement("div");
      div.className = `wave-item ${isSelectedWave ? "active-wave" : ""}`;
      div.innerHTML = `
        <div class="wave-item-top">
          <h4>${wave.label}</h4>
          <span class="chip ${isSelectedWave ? "chip-orange" : "chip-navy"}">${wave.window}</span>
        </div>
        <p>${wave.walk_rule}</p>
      `;
      container.appendChild(div);
    });
  }

  function formatMMSS(totalSeconds) {
    const sec = Math.max(0, Math.floor(totalSeconds));
    const mins = Math.floor(sec / 60);
    const rem = sec % 60;
    return `${String(mins).padStart(2, "0")}:${String(rem).padStart(2, "0")}`;
  }

  function updateCountdownDisplay() {
    const clockEl = document.getElementById("pass-countdown");
    const statusEl = document.getElementById("pass-walk-instruction");

    if (remainingWalkSec <= 0) {
      clockEl.textContent = "WALK NOW";
      statusEl.textContent = `Your boarding wave is open! Cross via ${activePass.route.crosswalk_name} to ${activePass.route.bay}.`;
    } else {
      clockEl.textContent = formatMMSS(remainingWalkSec);
      statusEl.textContent = `Hold in the Academic Quad until ${activePass.walk_start_label} to avoid crowding the driveway.`;
    }
  }

  function renderWavePass() {
    document.getElementById("pass-route-name").textContent = `${activePass.route.route_id} · ${activePass.route.name}`;
    document.getElementById("pass-wave-badge").textContent = activePass.wave.wave_id;
    document.getElementById("pass-bay").textContent = activePass.route.bay;
    document.getElementById("pass-zone").textContent = activePass.route.zone_name;
    document.getElementById("pass-crosswalk").textContent = activePass.route.crosswalk_name;
    document.getElementById("pass-departure").textContent = activePass.departure_time_label;
    document.getElementById("pass-code").textContent = activePass.pass_code;

    remainingWalkSec = activePass.walk_countdown_sec || 0;
    updateCountdownDisplay();

    if (countdownHandle) {
      clearInterval(countdownHandle);
    }
    countdownHandle = setInterval(() => {
      if (remainingWalkSec > 0) {
        remainingWalkSec -= 1;
        updateCountdownDisplay();
      }
    }, 1000);
  }

  async function loadWavePass(routeId) {
    const res = await fetch(`/api/wave-pass/${encodeURIComponent(routeId)}`);
    const json = await res.json();
    if (json.ok) {
      activePass = json.data;
      renderWavesList();
      renderWavePass();
    }
  }

  document.getElementById("wave-route-select").addEventListener("change", (e) => {
    loadWavePass(e.target.value);
  });

  document.getElementById("btn-refresh-pass").addEventListener("click", () => {
    const routeId = document.getElementById("wave-route-select").value;
    loadWavePass(routeId);
  });

  // -------------------------------------------------------------------------
  // Render: Quick Crowd Reporter & Gamification
  // -------------------------------------------------------------------------
  function renderReporter() {
    const g = appState.gamification;
    document.getElementById("rep-points").textContent = g.points;
    document.getElementById("rep-streak").textContent = g.streak;

    const badgesGrid = document.getElementById("badges-grid");
    badgesGrid.innerHTML = "";
    g.badges.forEach((b) => {
      const card = document.createElement("div");
      card.className = `badge-card ${b.unlocked ? "unlocked" : ""}`;
      card.innerHTML = `
        <span class="badge-icon">${b.icon}</span>
        <div>
          <strong>${b.name}</strong>
          <small>${b.unlocked ? "Unlocked!" : `Requires ${b.threshold} reports`}</small>
        </div>
      `;
      badgesGrid.appendChild(card);
    });

    const feedEl = document.getElementById("pulse-feed");
    feedEl.innerHTML = "";
    g.feed.forEach((item) => {
      const li = document.createElement("li");
      li.className = "pulse-item";
      li.innerHTML = `
        <div class="pulse-item-head">
          <span>${item.tag} · ${item.impact}</span>
          <span>${item.time}</span>
        </div>
        <div>${item.message}</div>
      `;
      feedEl.appendChild(li);
    });
  }

  document.querySelectorAll("[data-report]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const reportType = btn.dataset.report;
      const routeId = document.getElementById("report-route-select").value;
      const toast = document.getElementById("reporter-toast");
      try {
        appState = await postJson("/api/report", {
          report_type: reportType,
          route_id: routeId,
        });
        renderAll();
        toast.textContent = `Report logged! Dashboard updated · Total Score: ${appState.gamification.points} pts.`;
        toast.classList.remove("hidden");
      } catch (err) {
        toast.textContent = err.message;
        toast.classList.remove("hidden");
      }
    });
  });

  // -------------------------------------------------------------------------
  // Render: Before vs. After Impact Comparison
  // -------------------------------------------------------------------------
  function renderImpact() {
    const before = appState.impact.before;
    const after = appState.impact.after;

    const rows = [
      {
        label: "Avg. Safe Crossing Wait Time",
        beforeVal: before.avg_crossing_wait_sec,
        afterVal: after.avg_crossing_wait_sec,
        unit: "sec",
        max: 160,
        delta: "74% Faster Crossing",
      },
      {
        label: "Peak Waiting Zone Occupancy",
        beforeVal: before.peak_zone_occupancy_pct,
        afterVal: after.peak_zone_occupancy_pct,
        unit: "%",
        max: 130,
        delta: "No Curb Spillover",
      },
      {
        label: "Pedestrian–Vehicle Conflicts / Hour",
        beforeVal: before.pedestrian_vehicle_conflicts_per_hour,
        afterVal: after.pedestrian_vehicle_conflicts_per_hour,
        unit: "events",
        max: 22,
        delta: "89% Fewer Near-Misses",
      },
      {
        label: "Average Boarding Time per Bus",
        beforeVal: before.avg_boarding_time_min,
        afterVal: after.avg_boarding_time_min,
        unit: "min",
        max: 16,
        delta: "64% Quicker Turnaround",
      },
      {
        label: "Campus Commuter Safety Index",
        beforeVal: before.student_safety_score,
        afterVal: after.student_safety_score,
        unit: "/100",
        max: 100,
        delta: "+49 Safety Score Boost",
      },
    ];

    const list = document.getElementById("impact-comparison-list");
    list.innerHTML = "";

    rows.forEach((r) => {
      const beforePct = Math.min(100, (r.beforeVal / r.max) * 100);
      const afterPct = Math.min(100, (r.afterVal / r.max) * 100);
      const row = document.createElement("div");
      row.className = "metric-compare-row";
      row.innerHTML = `
        <div class="metric-compare-head">
          <strong>${r.label}</strong>
          <span class="delta-badge">${r.delta}</span>
        </div>
        <div class="bar-pair">
          <div class="bar-line">
            <span>Before</span>
            <div class="bar-track"><div class="bar-before" style="width:${beforePct}%"></div></div>
            <strong>${r.beforeVal} ${r.unit}</strong>
          </div>
          <div class="bar-line">
            <span>After</span>
            <div class="bar-track"><div class="bar-after" style="width:${afterPct}%"></div></div>
            <strong>${r.afterVal} ${r.unit}</strong>
          </div>
        </div>
      `;
      list.appendChild(row);
    });
  }

  // -------------------------------------------------------------------------
  // Initial Render
  // -------------------------------------------------------------------------
  function renderAll() {
    renderDashboard();
    renderMap();
    renderWavesList();
    renderReporter();
  }

  populateRouteSelects();
  renderAll();
  renderWavePass();
  renderImpact();
})();
