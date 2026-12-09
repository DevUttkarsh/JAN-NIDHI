(function (global) {
  "use strict";

  var cfg = global.JanNidhiConfig;
  var api = global.JanNidhiApi;
  var ui = global.JanNidhiUI;
  var toast = global.JanNidhiToast;
  var esc = cfg.escapeHtml;

  var activeCharts = [];
  function clearCharts() {
    activeCharts.forEach(function (c) { try { c.destroy(); } catch (e) {} });
    activeCharts = [];
  }

  function chartColors() {
    var dark = global.JanNidhiTheme.getResolved() === "dark";
    return {
      text: dark ? "#cbd5e1" : "#334155",
      grid: dark ? "rgba(148,163,184,0.12)" : "rgba(15,23,42,0.06)",
      navy: dark ? "#3b82f6" : "#0f2942",
      green: dark ? "#22c55e" : "#15803d",
      saffron: "#ea580c",
    };
  }

  function calcPct(numerator, denominator) {
    var num = Number(numerator || 0);
    var den = Number(denominator || 0);
    if (!Number.isFinite(num) || !Number.isFinite(den) || den <= 0) return 0;
    return Math.min(100, Math.round((num / den) * 100));
  }

  async function renderHome(root) {
    clearCharts();
    root.innerHTML =
      '<section class="hero-section">' +
        '<div class="hero-grid-bg" aria-hidden="true"></div>' +
        '<div class="container hero-grid" style="position:relative;z-index:1;">' +
          '<div>' +
            '<span class="hero-pill"><i data-lucide="shield-check" style="width:14px;height:14px;"></i> Independent Public Transparency Platform · All India</span>' +
            '<h1 class="hero-title">JAN NIDHI</h1>' +
            '<p class="hero-tagline">Every Rupee Accounted For. Every Project Visible.</p>' +
            '<p class="hero-desc">Monitor real-time government allocations, sanctions, fund releases, officially recorded expenditure, contractors, and physical progress across Central, State/UT, Municipal, and Panchayati Raj levels.</p>' +
            '<form id="hero-search-form" class="hero-search">' +
              '<div class="search-input-wrap" style="flex:1;">' +
                '<span class="search-icon" style="color:#64748b;"><i data-lucide="search" style="width:16px;height:16px;"></i></span>' +
                '<input id="hero-search-input" class="input" style="background:#fff;color:#0f172a;border:none;min-height:46px;" placeholder="Search projects, codes (e.g. JN-OD-2025-001), or states..." />' +
              '</div>' +
              '<button type="submit" class="btn btn-secondary btn-lg">Search</button>' +
            '</form>' +
            '<div class="chip-group mt-4">' +
              '<span style="font-size:11.5px;color:#94a3b8;font-weight:600;">Quick search:</span>' +
              ['Maharashtra', 'Odisha', 'Bihar', 'Jal Jeevan', 'Highway'].map(function (term) {
                return '<button type="button" class="hero-chip" data-hero-q="' + esc(term) + '">' + esc(term) + '</button>';
              }).join('') +
            '</div>' +
            '<div class="flex-row mt-6">' +
              '<a href="#/dashboard" class="btn btn-outline" style="background:rgba(255,255,255,0.1);border-color:rgba(255,255,255,0.28);color:#fff;">National Dashboard <i data-lucide="arrow-right" style="width:15px;height:15px;"></i></a>' +
              '<a href="#/map" class="btn btn-outline" style="background:rgba(255,255,255,0.1);border-color:rgba(255,255,255,0.28);color:#fff;"><i data-lucide="map-pin" style="width:15px;height:15px;"></i> India Map</a>' +
              '<a href="#/feedback" class="btn btn-outline" style="background:rgba(255,255,255,0.1);border-color:rgba(255,255,255,0.28);color:#fff;"><i data-lucide="message-square" style="width:15px;height:15px;"></i> Citizen Feedback</a>' +
            '</div>' +
          '</div>' +
          '<div class="hero-glass-card" id="hero-snapshot">' +
            '<div class="skeleton skeleton-line skeleton-line--sm"></div>' +
            '<div class="skeleton skeleton-line skeleton-line--lg" style="margin-top:12px;"></div>' +
            '<div class="skeleton skeleton-line" style="margin-top:12px;"></div>' +
          '</div>' +
        '</div>' +
      '</section>' +
      '<div class="container section-pad stack" id="home-body">' +
        ui.skeletonKpis(4) +
        '<div class="card"><div class="card-body"><div class="skeleton skeleton-chart"></div></div></div>' +
      '</div>';
    ui.refreshIcons(root);

    document.getElementById("hero-search-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var q = document.getElementById("hero-search-input").value.trim();
      global.location.hash = q ? "#/projects?search=" + encodeURIComponent(q) : "#/projects";
    });

    root.querySelectorAll("[data-hero-q]").forEach(function (chip) {
      chip.addEventListener("click", function () {
        global.location.hash = "#/projects?search=" + encodeURIComponent(chip.getAttribute("data-hero-q"));
      });
    });

    try {
      var data = await api.apiFetch("/dashboard/overview");
      var utilPct = calcPct(data.total_recorded_expenditure, data.total_released);
      var snap = document.getElementById("hero-snapshot");
      if (snap) {
        snap.innerHTML =
          '<div class="flex-between">' +
            '<span style="font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:#fcd34d;">Live National Telemetry</span>' +
            '<span class="live-pill"><span class="live-dot"></span> ' + esc(data.data_freshness_label || "Live") + '</span>' +
          '</div>' +
          '<div class="grid grid-2 mt-4" style="gap:10px;">' +
            '<div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.08);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">Total Released</div><div class="mono" style="font-size:18px;font-weight:800;color:#fff;margin-top:2px;">' + esc(cfg.formatINR(data.total_released)) + '</div></div>' +
            '<div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.08);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">Recorded Spend</div><div class="mono" style="font-size:18px;font-weight:800;color:#6ee7b7;margin-top:2px;">' + esc(cfg.formatINR(data.total_recorded_expenditure)) + '</div></div>' +
            '<div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.08);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">Active Projects</div><div class="mono" style="font-size:18px;font-weight:800;color:#fff;margin-top:2px;">' + esc(data.integrated_projects_count) + '</div></div>' +
            '<div style="background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.08);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">States &amp; UTs</div><div class="mono" style="font-size:18px;font-weight:800;color:#fcd34d;margin-top:2px;">' + esc(data.integrated_states_uts_count + " / " + data.total_states_uts_count) + '</div></div>' +
          '</div>' +
          '<div style="margin-top:14px;">' +
            '<div class="flex-between" style="font-size:11.5px;color:#cbd5e1;margin-bottom:6px;"><span>Fund Utilization Ratio</span><strong style="color:#6ee7b7;">' + utilPct + '%</strong></div>' +
            '<div style="height:6px;border-radius:999px;background:rgba(255,255,255,0.12);overflow:hidden;"><div style="height:100%;width:' + utilPct + '%;background:linear-gradient(90deg,#f59e0b,#10b981);border-radius:999px;"></div></div>' +
          '</div>' +
          '<div style="margin-top:12px;font-size:11px;color:#94a3b8;">Last Synced: ' + esc(cfg.formatDateTime(data.last_sync_at)) + '</div>';
      }

      var body = document.getElementById("home-body");
      if (!body) return;

      var modules = [
        { href: "#/fund-tracker", icon: "landmark", title: "Fund Tracker", sub: "Allocations & treasury releases" },
        { href: "#/expenditure-tracker", icon: "receipt", title: "Expenditure Ledger", sub: "Verified vouchers & CSV export" },
        { href: "#/contractors", icon: "hard-hat", title: "Contractors", sub: "Executing agencies & ratings" },
        { href: "#/schemes", icon: "layers", title: "Public Schemes", sub: "Central & State programs" },
        { href: "#/documents", icon: "file-text", title: "Audit Documents", sub: "Reports, tenders & UCs" },
        { href: "#/assistant", icon: "bot", title: "JAN NIDHI AI", sub: "Ask in English or हिंदी" },
      ];

      body.innerHTML =
        '<div class="grid grid-4">' +
          ui.kpiCard({ label: "Total Sanctioned", value: cfg.formatINR(data.total_sanctioned), icon: "landmark", hint: "Approved national outlay" }) +
          ui.kpiCard({ label: "Total Released", value: cfg.formatINR(data.total_released), icon: "banknote", hint: "Disbursed to implementing agencies" }) +
          ui.kpiCard({ label: "Recorded Expenditure", value: cfg.formatINR(data.total_recorded_expenditure), icon: "check-circle-2", variant: "green", hint: utilPct + "% of released funds" }) +
          ui.kpiCard({ label: "Connected Sources", value: data.connected_sources_count + " / " + data.total_sources_count, icon: "database", variant: "saffron", hint: "Authorized live portals" }) +
        '</div>' +
        '<div class="grid grid-2">' +
          '<div class="card">' +
            '<div class="card-header flex-between"><div><h3 class="card-title">State-wise Release vs Expenditure</h3><p class="card-desc">Comparison across top integrated States &amp; UTs</p></div><a href="#/states" class="btn btn-ghost btn-sm">All States</a></div>' +
            '<div class="card-body"><div class="chart-box"><canvas id="home-state-chart"></canvas></div></div>' +
          '</div>' +
          '<div class="card">' +
            '<div class="card-header flex-between"><div><h3 class="card-title">Transparency Modules</h3><p class="card-desc">Jump directly into citizen verification tools</p></div><a href="#/analytics" class="btn btn-ghost btn-sm">Analytics</a></div>' +
            '<div class="card-body grid grid-2" style="gap:10px;">' +
              modules.map(function (m) {
                return '<a href="' + m.href + '" class="module-tile">' +
                  '<span class="module-tile-icon"><i data-lucide="' + m.icon + '" style="width:17px;height:17px;"></i></span>' +
                  '<div style="min-width:0;"><div class="module-tile-title">' + esc(m.title) + '</div><div class="module-tile-sub">' + esc(m.sub) + '</div></div>' +
                '</a>';
              }).join("") +
            '</div>' +
          '</div>' +
        '</div>' +
        '<div class="card">' +
          '<div class="card-header flex-between">' +
            '<div><h3 class="card-title">Recent Tracked Projects</h3><p class="card-desc">Latest projects synced from authorized government portals</p></div>' +
            '<a href="#/projects" class="btn btn-sm btn-outline">View All Projects</a>' +
          '</div>' +
          '<div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Project</th><th>State</th><th>Department</th><th>Released</th><th>Progress</th><th>Status</th></tr></thead><tbody>' +
            (data.recent_projects || []).map(function (p) {
              var pct = p.official_physical_progress_pct != null ? Number(p.official_physical_progress_pct) : 0;
              return '<tr>' +
                '<td class="mono"><a href="#/projects/' + esc(p.id) + '" style="color:var(--text-accent);font-weight:700;">' + esc(p.project_code) + '</a></td>' +
                '<td><a href="#/projects/' + esc(p.id) + '" style="font-weight:600;">' + esc(p.name) + '</a></td>' +
                '<td>' + esc(p.state_name) + '</td>' +
                '<td class="text-secondary">' + esc(p.department_name) + '</td>' +
                '<td class="mono" style="font-weight:600;">' + esc(cfg.formatINR(p.released)) + '</td>' +
                '<td>' + ui.progressBar(pct) + '</td>' +
                '<td>' + ui.badge(cfg.formatStatusLabel(p.status), cfg.statusVariant(p.status)) + '</td>' +
              '</tr>';
            }).join("") +
          '</tbody></table></div>' +
        '</div>';

      ui.refreshIcons(body);
      renderBarChart("home-state-chart", data.state_comparison || []);
    } catch (err) {
      var homeBody = document.getElementById("home-body");
      if (homeBody) homeBody.innerHTML = toast.alert(err.message, "danger", "Unable to load live metrics");
      ui.refreshIcons(root);
    }
  }

  function renderBarChart(canvasId, rows) {
    var canvas = document.getElementById(canvasId);
    if (!canvas || !global.Chart) return;
    var c = chartColors();
    var chart = new global.Chart(canvas, {
      type: "bar",
      data: {
        labels: rows.map(function (r) { return r.state_code || r.state_name; }),
        datasets: [
          { label: "Released (\u20B9)", data: rows.map(function (r) { return Number(r.released || 0); }), backgroundColor: c.navy, borderRadius: 6, barPercentage: 0.72 },
          { label: "Expenditure (\u20B9)", data: rows.map(function (r) { return Number(r.expenditure || 0); }), backgroundColor: c.green, borderRadius: 6, barPercentage: 0.72 },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { labels: { color: c.text, usePointStyle: true, boxWidth: 8 } } },
        scales: {
          x: { ticks: { color: c.text }, grid: { display: false } },
          y: { ticks: { color: c.text, callback: function (v) { return cfg.formatINR(v); } }, grid: { color: c.grid } },
        },
      },
    });
    activeCharts.push(chart);
  }

  async function renderDashboard(root) {
    clearCharts();
    root.innerHTML = ui.pageHeader({
      badge: "National Dashboard",
      title: "All-India Government Fund & Project Overview",
      subtitle: "Real-time financial flows, department & scheme coverage, project status distribution, and synchronization freshness.",
      actions:
        '<select id="dash-fy" class="select" style="width:175px;" aria-label="Filter by financial year"><option value="">All Financial Years</option><option value="2025-26">FY 2025-26</option><option value="2024-25">FY 2024-25</option><option value="2023-24">FY 2023-24</option></select>' +
        '<button type="button" id="dash-refresh-btn" class="btn btn-outline"><i data-lucide="refresh-cw" style="width:15px;height:15px;"></i> Refresh</button>',
    }) + '<div class="container section-pad stack" id="dash-content">' + ui.skeletonKpis(8) + '</div>';
    ui.refreshIcons(root);

    async function load() {
      var fy = document.getElementById("dash-fy").value;
      var content = document.getElementById("dash-content");
      content.innerHTML = ui.skeletonKpis(8) + '<div class="card"><div class="card-body"><div class="skeleton skeleton-chart"></div></div></div>';
      try {
        var d = await api.apiFetch("/dashboard/overview" + (fy ? "?financial_year=" + encodeURIComponent(fy) : ""));
        var utilPct = calcPct(d.total_recorded_expenditure, d.total_released);
        clearCharts();
        content.innerHTML =
          '<div class="grid grid-4">' +
            ui.kpiCard({ label: "Total Sanctioned", value: cfg.formatINR(d.total_sanctioned), icon: "landmark" }) +
            ui.kpiCard({ label: "Total Released", value: cfg.formatINR(d.total_released), icon: "banknote" }) +
            ui.kpiCard({ label: "Recorded Expenditure", value: cfg.formatINR(d.total_recorded_expenditure), icon: "check-circle-2", variant: "green", hint: utilPct + "% utilization of released funds" }) +
            ui.kpiCard({ label: "Unspent Released", value: d.unspent_calculable ? cfg.formatINR(d.unspent_released_funds) : "Not calculable", icon: "wallet", variant: "saffron", hint: d.unspent_note }) +
          '</div>' +
          '<div class="grid grid-4">' +
            ui.kpiCard({ label: "Integrated Projects", value: d.integrated_projects_count, icon: "folder-kanban" }) +
            ui.kpiCard({ label: "Departments", value: d.integrated_departments_count, icon: "building-2" }) +
            ui.kpiCard({ label: "States & UTs", value: d.integrated_states_uts_count + " / " + d.total_states_uts_count, icon: "map" }) +
            ui.kpiCard({ label: "Last Sync", value: cfg.formatDateTime(d.last_sync_at), icon: "clock", valueStyle: "font-size:15px;", hint: d.data_freshness_label }) +
          '</div>' +
          '<div class="card"><div class="card-body">' +
            '<div class="flex-between" style="margin-bottom:8px;"><span style="font-size:13px;font-weight:700;color:var(--text-heading);">National Fund Utilization Progress</span><span class="badge badge-success">' + utilPct + '% Utilized</span></div>' +
            ui.progressBar(utilPct) +
          '</div></div>' +
          '<div class="grid grid-2">' +
            '<div class="card"><div class="card-header"><h3 class="card-title">State-Wise Releases vs Expenditure</h3><p class="card-desc">Comparison of released funds and verified spend</p></div><div class="card-body"><div class="chart-box"><canvas id="dash-bar-chart"></canvas></div></div></div>' +
            '<div class="card"><div class="card-header"><h3 class="card-title">Project Status Distribution</h3><p class="card-desc">Breakdown across active, completed, and delayed works</p></div><div class="card-body"><div class="chart-box"><canvas id="dash-pie-chart"></canvas></div></div></div>' +
          '</div>';
        ui.refreshIcons(content);
        renderBarChart("dash-bar-chart", d.state_comparison || []);
        var pieCanvas = document.getElementById("dash-pie-chart");
        if (pieCanvas && global.Chart && d.status_distribution) {
          var c = chartColors();
          var pie = new global.Chart(pieCanvas, {
            type: "doughnut",
            data: {
              labels: d.status_distribution.map(function (s) { return cfg.formatStatusLabel(s.status); }),
              datasets: [{
                data: d.status_distribution.map(function (s) { return s.count; }),
                backgroundColor: ["#0f2942", "#15803d", "#d97706", "#dc2626", "#64748b"],
                borderWidth: 0,
              }],
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              cutout: "66%",
              plugins: { legend: { position: "bottom", labels: { color: c.text, usePointStyle: true, padding: 14 } } },
            },
          });
          activeCharts.push(pie);
        }
      } catch (err) {
        content.innerHTML = toast.alert(err.message, "danger", "Dashboard error");
        ui.refreshIcons(content);
      }
    }

    document.getElementById("dash-fy").addEventListener("change", load);
    document.getElementById("dash-refresh-btn").addEventListener("click", function () {
      toast.show("Refreshing", "Fetching latest national metrics...", "info");
      load();
    });
    load();
  }

  async function renderAnalytics(root) {
    clearCharts();
    root.innerHTML = ui.pageHeader({
      badge: "Analytics & Integrity",
      title: "Fund Utilization & Anomaly Detection",
      subtitle: "Automated variance checks, delayed project signals, and utilization ratios across departments.",
    }) + '<div class="container section-pad stack" id="analytics-body">' + ui.skeletonKpis(3) + '</div>';
    try {
      var d = await api.apiFetch("/analytics");
      var body = document.getElementById("analytics-body");
      var anomalies = d.anomalies || d.flagged_projects || [];
      var utilRate = d.utilization_rate_pct != null ? d.utilization_rate_pct : 0;
      var activeSeverity = "all";

      function renderAnomaliesTable() {
        var filtered = anomalies.filter(function (a) {
          if (activeSeverity === "all") return true;
          return String(a.severity || "warning").toLowerCase() === activeSeverity;
        });
        var wrap = document.getElementById("anomalies-wrap");
        if (!wrap) return;
        if (filtered.length === 0) {
          wrap.innerHTML = '<div class="card-body">' + ui.emptyState({
            icon: "shield-check",
            title: "No anomalies in this filter",
            message: anomalies.length === 0 ? "No critical financial anomalies detected in current dataset." : "Switch severity filter to inspect other signals.",
          }) + '</div>';
          ui.refreshIcons(wrap);
          return;
        }
        wrap.innerHTML =
          '<div class="table-wrap"><table class="data-table"><thead><tr><th>Item</th><th>Issue / Signal</th><th>Severity</th></tr></thead><tbody>' +
          filtered.map(function (a) {
            var sev = String(a.severity || "warning").toLowerCase();
            var badgeVar = sev === "high" || sev === "critical" || sev === "danger" ? "danger" : "warning";
            return '<tr><td style="font-weight:600;">' + esc(a.project_name || a.title || a.project_code || "Record") + '</td><td>' + esc(a.reason || a.message || a.description || "Variance detected") + '</td><td>' + ui.badge(cfg.formatStatusLabel(a.severity || "warning"), badgeVar) + '</td></tr>';
          }).join("") +
          '</tbody></table></div>';
      }

      body.innerHTML =
        '<div class="grid grid-3">' +
          ui.kpiCard({ label: "Overall Utilization Rate", value: utilRate + "%", icon: "trending-up", variant: "green", hint: "Recorded spend vs released funds" }) +
          ui.kpiCard({ label: "Flagged / Delayed Items", value: anomalies.length, icon: "alert-triangle", variant: anomalies.length > 0 ? "danger" : "green", hint: "Automated audit alerts" }) +
          ui.kpiCard({ label: "Total Analyzed Projects", value: d.total_projects || 0, icon: "layers", hint: "Across all integrated departments" }) +
        '</div>' +
        '<div class="card">' +
          '<div class="card-header flex-between">' +
            '<div><h3 class="card-title">Detected Anomalies &amp; Delay Signals</h3><p class="card-desc">Real-time threshold and timeline variance monitoring</p></div>' +
            '<div class="chip-group" id="anomaly-chips">' +
              '<button type="button" class="chip-btn active" data-sev="all">All (' + anomalies.length + ')</button>' +
              '<button type="button" class="chip-btn" data-sev="warning">Warning</button>' +
              '<button type="button" class="chip-btn" data-sev="high">High</button>' +
            '</div>' +
          '</div>' +
          '<div id="anomalies-wrap"></div>' +
        '</div>';

      ui.refreshIcons(body);
      renderAnomaliesTable();

      body.querySelectorAll("[data-sev]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          activeSeverity = btn.getAttribute("data-sev");
          body.querySelectorAll("[data-sev]").forEach(function (b) { b.classList.toggle("active", b === btn); });
          renderAnomaliesTable();
        });
      });
    } catch (err) {
      document.getElementById("analytics-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderMap(root) {
    root.innerHTML = ui.pageHeader({
      badge: "Geospatial View",
      title: "Interactive All-India Project Map",
      subtitle: "Explore geo-tagged public infrastructure projects and release metrics across India.",
      actions: '<span class="badge badge-navy" id="map-marker-count">Loading markers...</span>',
    }) + '<div class="container section-pad stack">' +
      '<div class="toolbar-card">' +
        '<div class="flex-row">' +
          '<span class="badge badge-saffron" style="background:rgba(234,88,12,0.12);color:var(--text-saffron);border-color:rgba(234,88,12,0.3);">Geo-Tagged Work Site</span>' +
          '<span class="text-muted" style="font-size:12.5px;">Click any marker to inspect released amount and open the project dossier.</span>' +
        '</div>' +
        '<a href="#/projects" class="btn btn-outline btn-sm">View Directory</a>' +
      '</div>' +
      '<div class="card"><div class="card-body"><div id="india-leaflet-map" class="map-box"></div></div></div>' +
    '</div>';
    try {
      var markers = await api.apiFetch("/geography/map-markers");
      var list = markers || [];
      var countEl = document.getElementById("map-marker-count");
      if (countEl) countEl.textContent = list.length + " Geo-Tagged Sites";
      if (!global.L) return;
      var map = global.L.map("india-leaflet-map").setView([22.5937, 78.9629], 5);
      global.L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
      }).addTo(map);
      list.forEach(function (m) {
        if (m.latitude != null && m.longitude != null) {
          global.L.circleMarker([m.latitude, m.longitude], {
            radius: 7,
            color: "#0f2942",
            fillColor: "#ea580c",
            fillOpacity: 0.88,
            weight: 2,
          }).addTo(map).bindPopup(
            '<div style="min-width:190px;font-family:Inter,sans-serif;">' +
              '<div style="font-size:11px;font-weight:700;color:#64748b;margin-bottom:2px;">' + esc(m.project_code) + '</div>' +
              '<div style="font-size:13.5px;font-weight:700;color:#0f172a;margin-bottom:6px;">' + esc(m.name) + '</div>' +
              '<div style="font-size:12px;color:#334155;margin-bottom:8px;">Released: <strong>' + esc(cfg.formatINR(m.released_amount)) + '</strong></div>' +
              '<a href="#/projects/' + esc(m.id) + '" style="color:#1e4e79;font-weight:700;font-size:12px;">Open Project Dossier &rarr;</a>' +
            '</div>'
          );
        }
      });
    } catch (err) {
      toast.show("Map error", err.message, "danger");
    }
  }

  async function renderAssistant(root) {
    var starters = [
      { lang: "en", text: "Show top funded projects across India" },
      { lang: "en", text: "Which states have the highest expenditure?" },
      { lang: "en", text: "List any delayed or flagged projects" },
      { lang: "hi", text: "किस राज्य में सबसे अधिक फंड रिलीज़ हुआ है?" },
    ];

    root.innerHTML = ui.pageHeader({
      badge: "JAN NIDHI AI",
      title: "Bilingual Transparency Assistant (English / हिंदी)",
      subtitle: "Ask natural-language questions grounded in JAN NIDHI's PostgreSQL fund, scheme, and project records.",
    }) + '<div class="container section-pad">' +
      '<div class="card" style="max-width:900px;margin:0 auto;overflow:hidden;">' +
        '<div class="card-header flex-between" style="background:var(--bg-subtle);border-bottom:1px solid var(--border-color);padding:14px 18px;">' +
          '<div class="flex-row">' +
            '<span class="kpi-icon-badge"><i data-lucide="bot" style="width:17px;height:17px;"></i></span>' +
            '<div><div class="card-title" style="font-size:14.5px;">JAN NIDHI Copilot</div><div class="card-desc">Database-grounded · Bilingual EN / हिंदी</div></div>' +
          '</div>' +
          '<div class="chip-group">' +
            '<button type="button" class="chip-btn active" data-ai-lang="en">English</button>' +
            '<button type="button" class="chip-btn" data-ai-lang="hi">हिंदी</button>' +
          '</div>' +
        '</div>' +
        '<div class="chat-workspace">' +
          '<div id="full-ai-log" class="chat-messages">' +
            '<div class="chat-msg chat-msg--ai">' +
              '<div class="chat-avatar">AI</div>' +
              '<div class="chat-bubble">Namaste! Ask me anything about public fund allocations, releases, recorded expenditure, contractors, or delayed projects in English or Hindi.</div>' +
            '</div>' +
          '</div>' +
          '<div style="padding:10px 16px;border-top:1px solid var(--border-color);background:var(--bg-surface);">' +
            '<div class="chip-group" style="margin-bottom:10px;">' +
              starters.map(function (s) {
                return '<button type="button" class="chip-btn" data-ai-starter="' + esc(s.text) + '" data-starter-lang="' + s.lang + '">' + esc(s.text) + '</button>';
              }).join("") +
            '</div>' +
            '<form id="full-ai-form" class="flex-row">' +
              '<input id="full-ai-input" class="input" style="flex:1;" placeholder="Ask about funds, releases, delays, contractors..." required />' +
              '<button type="submit" id="full-ai-send" class="btn btn-primary"><i data-lucide="send" style="width:15px;height:15px;"></i> Ask AI</button>' +
            '</form>' +
          '</div>' +
        '</div>' +
      '</div>' +
    '</div>';
    ui.refreshIcons(root);

    var currentLang = "en";
    root.querySelectorAll("[data-ai-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        currentLang = btn.getAttribute("data-ai-lang");
        root.querySelectorAll("[data-ai-lang]").forEach(function (b) { b.classList.toggle("active", b === btn); });
      });
    });

    async function sendPrompt(q, langOverride) {
      var log = document.getElementById("full-ai-log");
      var sendBtn = document.getElementById("full-ai-send");
      var lang = langOverride || currentLang;
      log.innerHTML +=
        '<div class="chat-msg chat-msg--user">' +
          '<div class="chat-avatar">You</div>' +
          '<div class="chat-bubble">' + esc(q) + '</div>' +
        '</div>';
      var lid = "ai-full-" + Date.now();
      log.innerHTML += '<div id="' + lid + '" class="skeleton skeleton-line" style="width:65%;height:44px;"></div>';
      log.scrollTop = log.scrollHeight;
      sendBtn.disabled = true;
      try {
        var res = await api.apiFetch("/chatbot/query", {
          method: "POST",
          body: JSON.stringify({ question: q, language: lang }),
        });
        var providerTag = res.provider_used ? '<span class="chat-provider-pill">Model: ' + esc(res.provider_used) + '</span>' : "";
        document.getElementById(lid).outerHTML =
          '<div class="chat-msg chat-msg--ai">' +
            '<div class="chat-avatar">AI</div>' +
            '<div class="chat-bubble">' + esc(res.answer) + (providerTag ? "<br/>" + providerTag : "") + '</div>' +
          '</div>';
      } catch (err) {
        document.getElementById(lid).outerHTML = toast.alert(err.message, "danger");
      } finally {
        sendBtn.disabled = false;
      }
      log.scrollTop = log.scrollHeight;
    }

    root.querySelectorAll("[data-ai-starter]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        sendPrompt(btn.getAttribute("data-ai-starter"), btn.getAttribute("data-starter-lang"));
      });
    });

    document.getElementById("full-ai-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var inp = document.getElementById("full-ai-input");
      var q = inp.value.trim();
      if (!q) return;
      inp.value = "";
      sendPrompt(q);
    });
  }

  function renderAbout(root) {
    var pillars = [
      { icon: "landmark", title: "Unified Fund Ledger", desc: "Separates sanctioned, released, and recorded expenditure clearly without mixing unverified estimates." },
      { icon: "database", title: "Authorized Open Connectors", desc: "Integrates PFMS, PAIMANA, Data.gov.in, eGramSwaraj, and State IFMS feeds with full sync audit logs." },
      { icon: "shield-check", title: "Automated Integrity Checks", desc: "Flags delayed milestones, utilization gaps, and anomalies for citizen and auditor review." },
      { icon: "bot", title: "Bilingual Citizen AI", desc: "Database-grounded English and Hindi assistant so every citizen can inspect public spending easily." },
    ];
    root.innerHTML = ui.pageHeader({
      badge: "About JAN NIDHI",
      title: "Independent Public Transparency & Fund Accountability",
      subtitle: "Built with FastAPI, PostgreSQL, and open government data connectors for every citizen of India.",
    }) + '<div class="container section-pad stack">' +
      '<div class="grid grid-2">' +
        pillars.map(function (p) {
          return '<div class="card card-hover"><div class="card-header flex-row"><span class="kpi-icon-badge"><i data-lucide="' + p.icon + '" style="width:17px;height:17px;"></i></span><h3 class="card-title">' + esc(p.title) + '</h3></div><div class="card-body"><p class="text-secondary" style="margin:0;">' + esc(p.desc) + '</p></div></div>';
        }).join("") +
      '</div>' +
      '<div class="card"><div class="card-header"><h3 class="card-title">Platform Architecture &amp; Security</h3></div><div class="card-body"><p class="text-secondary" style="margin:0 0 12px;">Powered by FastAPI + PostgreSQL with role-based access control, automated data quality checks, Brevo transactional email OTP verification, and bilingual AI assistance.</p><div class="flex-row">' +
        ui.badge("FastAPI + PostgreSQL", "navy") +
        ui.badge("RBAC & Audit Trails", "success") +
        ui.badge("Brevo Email OTP", "warning") +
        ui.badge("All-India Coverage", "default") +
      '</div></div></div>' +
    '</div>';
    ui.refreshIcons(root);
  }

  global.JanNidhiPagesPublic = {
    home: renderHome,
    dashboard: renderDashboard,
    analytics: renderAnalytics,
    map: renderMap,
    assistant: renderAssistant,
    about: renderAbout,
  };
})(window);
