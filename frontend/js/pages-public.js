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
      grid: dark ? "rgba(59,130,246,0.12)" : "rgba(37,99,235,0.08)",
      navy: dark ? "#3b82f6" : "#2563eb",
      green: dark ? "#38bdf8" : "#0ea5e9",
      saffron: "#10b981",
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
      '<div class="container section-pad stack">' +
        '<section class="hero-bento">' +
          '<div class="hero-grid-bg" aria-hidden="true"></div>' +
          '<div class="hero-grid">' +
            '<div>' +
              '<span class="hero-pill"><i data-lucide="shield-check" style="width:14px;height:14px;"></i> All-India Public Transparency Intelligence</span>' +
              '<h1 class="hero-title">JAN NIDHI</h1>' +
              '<p class="hero-tagline">Every Rupee Accounted For. Every Project Visible.</p>' +
              '<p class="hero-desc">Monitor real-time government allocations, sanctions, fund releases, officially recorded expenditure, contractors, and physical progress across Central, State/UT, and Local levels.</p>' +
              '<form id="hero-search-form" class="hero-search">' +
                '<div class="search-input-wrap" style="flex:1;">' +
                  '<span class="search-icon" style="color:#94a3b8;"><i data-lucide="search" style="width:16px;height:16px;"></i></span>' +
                  '<input id="hero-search-input" class="input" style="background:rgba(15,23,42,0.75);color:#fff;border-color:rgba(96,165,250,0.35);min-height:46px;" placeholder="Search projects, codes (e.g. JN-OD-2025-001), or states..." />' +
                '</div>' +
                '<button type="submit" class="btn btn-primary btn-lg">Search</button>' +
              '</form>' +
              '<div class="chip-group mt-4">' +
                '<span style="font-size:11.5px;color:#93c5fd;font-weight:600;">Quick search:</span>' +
                ['Maharashtra', 'Odisha', 'Bihar', 'Jal Jeevan', 'Highway'].map(function (term) {
                  return '<button type="button" class="hero-chip" data-hero-q="' + esc(term) + '">' + esc(term) + '</button>';
                }).join('') +
              '</div>' +
              '<div class="flex-row mt-6">' +
                '<a href="#/dashboard" class="btn btn-primary btn-sm">National Dashboard <i data-lucide="arrow-right" style="width:14px;height:14px;"></i></a>' +
                '<a href="#/map" class="btn btn-outline btn-sm" style="background:rgba(255,255,255,0.08);border-color:rgba(147,197,253,0.3);color:#fff;"><i data-lucide="map-pin" style="width:14px;height:14px;"></i> India Map</a>' +
                '<a href="#/feedback" class="btn btn-outline btn-sm" style="background:rgba(255,255,255,0.08);border-color:rgba(147,197,253,0.3);color:#fff;"><i data-lucide="message-square" style="width:14px;height:14px;"></i> Citizen Feedback</a>' +
              '</div>' +
            '</div>' +
            '<div class="hero-glass-card" id="hero-snapshot">' +
              '<div class="skeleton skeleton-line skeleton-line--sm"></div>' +
              '<div class="skeleton skeleton-line skeleton-line--lg" style="margin-top:12px;"></div>' +
              '<div class="skeleton skeleton-line" style="margin-top:12px;"></div>' +
            '</div>' +
          '</div>' +
        '</section>' +
        '<div class="stack" id="home-body">' +
          ui.skeletonKpis(4) +
          '<div class="card"><div class="card-body"><div class="skeleton skeleton-chart"></div></div></div>' +
        '</div>' +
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
            '<span style="font-size:11.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;color:#7dd3fc;">Live National Telemetry</span>' +
            '<span class="live-pill"><span class="live-dot"></span> ' + esc(data.data_freshness_label || "Live") + '</span>' +
          '</div>' +
          '<div class="grid grid-2 mt-4" style="gap:10px;">' +
            '<div style="background:rgba(37,99,235,0.14);border:1px solid rgba(96,165,250,0.22);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">Total Released</div><div class="mono" style="font-size:18px;font-weight:800;color:#fff;margin-top:2px;">' + esc(cfg.formatINR(data.total_released)) + '</div></div>' +
            '<div style="background:rgba(37,99,235,0.14);border:1px solid rgba(96,165,250,0.22);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">Recorded Spend</div><div class="mono" style="font-size:18px;font-weight:800;color:#34d399;margin-top:2px;">' + esc(cfg.formatINR(data.total_recorded_expenditure)) + '</div></div>' +
            '<div style="background:rgba(37,99,235,0.14);border:1px solid rgba(96,165,250,0.22);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">Active Projects</div><div class="mono" style="font-size:18px;font-weight:800;color:#fff;margin-top:2px;">' + esc(data.integrated_projects_count) + '</div></div>' +
            '<div style="background:rgba(37,99,235,0.14);border:1px solid rgba(96,165,250,0.22);padding:12px 14px;border-radius:10px;"><div style="font-size:11px;color:#cbd5e1;">States &amp; UTs</div><div class="mono" style="font-size:18px;font-weight:800;color:#38bdf8;margin-top:2px;">' + esc(data.integrated_states_uts_count + " / " + data.total_states_uts_count) + '</div></div>' +
          '</div>' +
          '<div style="margin-top:14px;">' +
            '<div class="flex-between" style="font-size:11.5px;color:#cbd5e1;margin-bottom:6px;"><span>Fund Utilization Ratio</span><strong style="color:#38bdf8;">' + utilPct + '%</strong></div>' +
            '<div style="height:6px;border-radius:999px;background:rgba(255,255,255,0.12);overflow:hidden;"><div style="height:100%;width:' + utilPct + '%;background:linear-gradient(90deg,#3b82f6,#38bdf8);border-radius:999px;"></div></div>' +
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
                backgroundColor: ["#2563eb", "#38bdf8", "#10b981", "#f59e0b", "#64748b"],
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
          '<select id="map-cat-filter" class="select" style="width:190px;">' +
            '<option value="">All Categories</option>' +
            '<option value="road">Roads &amp; Highways</option>' +
            '<option value="water">Water &amp; Sanitation</option>' +
            '<option value="health">Health Infrastructure</option>' +
            '<option value="urban">Urban Development</option>' +
            '<option value="rural">Rural Development</option>' +
          '</select>' +
          '<select id="map-layer-select" class="select" style="width:165px;">' +
            '<option value="street">Street Map (Free)</option>' +
            '<option value="satellite">Satellite View (Free)</option>' +
          '</select>' +
          '<button type="button" id="map-reset-btn" class="btn btn-outline btn-sm"><i data-lucide="locate-fixed" style="width:14px;height:14px;"></i> Center India</button>' +
        '</div>' +
        '<a href="#/projects" class="btn btn-outline btn-sm">View Directory</a>' +
      '</div>' +
      '<div class="card"><div class="card-body"><div id="india-leaflet-map" class="map-box" style="height:500px;"></div></div></div>' +
      '<div class="card"><div class="card-header"><h3 class="card-title">Geo-Tagged Work Sites</h3><p class="card-desc">Click any site below to focus on the map or inspect its project dossier</p></div>' +
        '<div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Project</th><th>District / State</th><th>Released</th><th>Focus</th></tr></thead><tbody id="map-sites-tbody"></tbody></table></div>' +
      '</div>' +
    '</div>';
    ui.refreshIcons(root);

    var indiaBounds = [[6.5, 68.0], [37.0, 97.5]];
    var maxBounds = [[4.0, 64.0], [38.5, 100.0]];
    var isDark = global.JanNidhiTheme.getResolved() === "dark";
    var streetUrl = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}";
    var satUrl = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}";

    var map = null;
    var baseLayer = null;
    var markerLayer = null;
    if (global.L) {
      map = global.L.map("india-leaflet-map", {
        center: [22.5937, 78.9629],
        zoom: 5,
        minZoom: 4,
        maxZoom: 17,
        maxBounds: maxBounds,
        maxBoundsViscosity: 0.9,
      });
      baseLayer = global.L.tileLayer(streetUrl, {
        attribution: "Tiles &copy; Esri — Source: Esri, DeLorme, NAVTEQ, USGS, Intermap, iPC, NRCAN, Esri Japan, METI, Esri China, TomTom",
        maxZoom: 17,
      }).addTo(map);
      markerLayer = global.L.layerGroup().addTo(map);
      map.fitBounds(indiaBounds);
      setTimeout(function () { try { map.invalidateSize(); } catch (e) {} }, 150);
    }

    document.getElementById("map-layer-select").addEventListener("change", function (e) {
      if (!map || !global.L) return;
      if (baseLayer) map.removeLayer(baseLayer);
      var mapEl = document.getElementById("india-leaflet-map");
      var isSat = e.target.value === "satellite";
      if (mapEl) mapEl.classList.toggle("map-sat-mode", isSat);
      baseLayer = global.L.tileLayer(isSat ? satUrl : streetUrl, {
        attribution: "Tiles &copy; Esri",
        maxZoom: 17,
      }).addTo(map);
    });

    document.getElementById("map-reset-btn").addEventListener("click", function () {
      if (map) map.fitBounds(indiaBounds);
    });

    async function loadMarkers() {
      var cat = document.getElementById("map-cat-filter").value;
      try {
        var markers = await api.apiFetch("/geography/map-markers" + (cat ? "?category=" + encodeURIComponent(cat) : ""));
        var list = (markers || []).filter(function (m) {
          return m.latitude != null && m.longitude != null && Number(m.latitude) >= 5 && Number(m.latitude) <= 38 && Number(m.longitude) >= 66 && Number(m.longitude) <= 98;
        });
        var countEl = document.getElementById("map-marker-count");
        if (countEl) countEl.textContent = list.length + " India Work Sites";

        if (markerLayer && map) {
          markerLayer.clearLayers();
          list.forEach(function (m) {
            var marker = global.L.circleMarker([Number(m.latitude), Number(m.longitude)], {
              radius: 7,
              color: isDark ? "#00AEB8" : "#1d4ed8",
              fillColor: isDark ? "#E8E4D3" : "#38bdf8",
              fillOpacity: 0.9,
              weight: 2,
            });
            marker.bindPopup(
              '<div style="min-width:190px;font-family:Inter,sans-serif;">' +
                '<div style="font-size:11px;font-weight:700;color:#64748b;margin-bottom:2px;">' + esc(m.project_code) + '</div>' +
                '<div style="font-size:13.5px;font-weight:700;color:#0f172a;margin-bottom:6px;">' + esc(m.name) + '</div>' +
                '<div style="font-size:12px;color:#334155;margin-bottom:8px;">Released: <strong>' + esc(cfg.formatINR(m.released_amount)) + '</strong></div>' +
                '<a href="#/projects/' + esc(m.id) + '" style="color:#0369a1;font-weight:700;font-size:12px;">Open Project Dossier &rarr;</a>' +
              '</div>'
            );
            marker.addTo(markerLayer);
          });
        }

        var tbody = document.getElementById("map-sites-tbody");
        if (tbody) {
          tbody.innerHTML = list.slice(0, 25).map(function (m) {
            return '<tr>' +
              '<td class="mono"><a href="#/projects/' + esc(m.id) + '" style="color:var(--text-accent);font-weight:600;">' + esc(m.project_code) + '</a></td>' +
              '<td style="font-weight:600;">' + esc(m.name) + '</td>' +
              '<td>' + esc((m.district_name ? m.district_name + ", " : "") + (m.state_name || "India")) + '</td>' +
              '<td class="mono">' + esc(cfg.formatINR(m.released_amount)) + '</td>' +
              '<td><button type="button" class="btn btn-outline btn-sm" data-fly-lat="' + esc(m.latitude) + '" data-fly-lon="' + esc(m.longitude) + '">Locate</button></td>' +
            '</tr>';
          }).join("");
          tbody.querySelectorAll("[data-fly-lat]").forEach(function (btn) {
            btn.addEventListener("click", function () {
              if (map) {
                map.setView([Number(btn.getAttribute("data-fly-lat")), Number(btn.getAttribute("data-fly-lon"))], 9, { animate: true });
                global.scrollTo({ top: 120, behavior: "smooth" });
              }
            });
          });
        }
      } catch (err) {
        toast.show("Map error", err.message, "danger");
      }
    }

    document.getElementById("map-cat-filter").addEventListener("change", loadMarkers);
    loadMarkers();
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
      subtitle: "Ask natural-language questions grounded in JAN NIDHI's verified fund, scheme, and project records.",
    }) + '<div class="container section-pad">' +
      '<div class="card" style="max-width:900px;margin:0 auto;overflow:hidden;">' +
        '<div class="card-header flex-between" style="background:var(--bg-subtle);border-bottom:1px solid var(--border-color);padding:14px 18px;">' +
          '<div class="flex-row">' +
            '<span class="kpi-icon-badge"><i data-lucide="bot" style="width:17px;height:17px;"></i></span>' +
            '<div><div class="card-title" style="font-size:14.5px;">JAN NIDHI Copilot</div><div class="card-desc">Verified Public Data · Bilingual EN / हिंदी</div></div>' +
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
    var fullConvId = null;
    var fullSessionToken = null;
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
          body: JSON.stringify({
            message: q,
            language: lang,
            conversation_id: fullConvId,
            session_token: fullSessionToken,
          }),
        });
        if (res.conversation_id) fullConvId = res.conversation_id;
        if (res.session_token) fullSessionToken = res.session_token;
        document.getElementById(lid).outerHTML =
          '<div class="chat-msg chat-msg--ai">' +
            '<div class="chat-avatar">AI</div>' +
            '<div class="chat-bubble"><div class="chat-formatted">' + ui.formatChatText(res.answer) + '</div></div>' +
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
      { icon: "database", title: "Authorized Public Feeds", desc: "Brings together official Central, State/UT, Municipal, and Panchayati Raj transparency records." },
      { icon: "shield-check", title: "Automated Integrity Checks", desc: "Flags delayed milestones, utilization gaps, and anomalies for citizen and auditor review." },
      { icon: "bot", title: "Bilingual Citizen AI", desc: "Verified English and Hindi transparency assistant so every citizen can inspect public spending easily." },
    ];
    root.innerHTML = ui.pageHeader({
      badge: "About JAN NIDHI",
      title: "Independent Public Transparency & Fund Accountability",
      subtitle: "Track public funds, schemes, contractors, and physical project progress across India.",
    }) + '<div class="container section-pad stack">' +
      '<div class="grid grid-2">' +
        pillars.map(function (p) {
          return '<div class="card card-hover"><div class="card-header flex-row"><span class="kpi-icon-badge"><i data-lucide="' + p.icon + '" style="width:17px;height:17px;"></i></span><h3 class="card-title">' + esc(p.title) + '</h3></div><div class="card-body"><p class="text-secondary" style="margin:0;">' + esc(p.desc) + '</p></div></div>';
        }).join("") +
      '</div>' +
      '<div class="card"><div class="card-header"><h3 class="card-title">Public Accountability &amp; Verification Standards</h3></div><div class="card-body"><p class="text-secondary" style="margin:0 0 12px;">Every financial figure is verified against official government disclosures, kept strictly separate across allocation, sanction, release, and expenditure stages, and protected by secure account verification.</p><div class="flex-row">' +
        ui.badge("Verified Public Records", "navy") +
        ui.badge("Separate Financial & Physical Tracking", "success") +
        ui.badge("Email OTP Verification", "warning") +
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
