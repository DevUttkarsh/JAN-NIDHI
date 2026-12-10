(function (global) {
  "use strict";

  var cfg = global.JanNidhiConfig;
  var api = global.JanNidhiApi;
  var ui = global.JanNidhiUI;
  var toast = global.JanNidhiToast;
  var esc = cfg.escapeHtml;

  function bindToolbarFilter(opts) {
    var searchEl = opts.searchId ? document.getElementById(opts.searchId) : null;
    var activeChip = opts.initialChip || "all";
    var chipBtns = opts.container.querySelectorAll("[data-filter-chip]");

    function trigger() {
      opts.onChange({
        query: searchEl ? searchEl.value.trim().toLowerCase() : "",
        chip: activeChip,
      });
    }

    if (searchEl) searchEl.addEventListener("input", trigger);
    chipBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        activeChip = btn.getAttribute("data-filter-chip");
        chipBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
        trigger();
      });
    });
    trigger();
  }

  async function renderStates(root) {
    root.innerHTML = ui.pageHeader({
      badge: "Geography",
      title: "States & Union Territories",
      subtitle: "Compare fund releases, expenditure, and project coverage across all 36 Indian States and UTs.",
    }) + '<div class="container section-pad stack" id="states-body">' + ui.skeletonKpis(6) + '</div>';

    try {
      var rows = await api.apiFetch("/states");
      var body = document.getElementById("states-body");
      body.innerHTML =
        ui.toolbar({
          searchId: "states-search",
          searchPlaceholder: "Search by state, UT, or code...",
          chips: [
            { value: "all", label: "All (" + rows.length + ")" },
            { value: "state", label: "States" },
            { value: "ut", label: "Union Territories" },
          ],
          activeChip: "all",
        }) +
        '<div id="states-grid"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "states-search",
        onChange: function (f) {
          var filtered = rows.filter(function (s) {
            var typeStr = String(s.type || "state").toLowerCase();
            var matchChip = f.chip === "all" || (f.chip === "ut" ? typeStr.indexOf("union") !== -1 || typeStr === "ut" : typeStr.indexOf("union") === -1 && typeStr !== "ut");
            var matchQ = !f.query || (s.name + " " + s.code).toLowerCase().indexOf(f.query) !== -1;
            return matchChip && matchQ;
          });
          var grid = document.getElementById("states-grid");
          grid.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "map", title: "No States/UTs found", message: "Try clearing your search or filter selection." })
            : '<div class="grid grid-3">' +
              filtered.map(function (s) {
                return '<a href="#/states/' + esc(s.slug || s.code) + '" class="card card-hover">' +
                  '<div class="card-header flex-between" style="align-items:flex-start;">' +
                    '<div><h3 class="card-title">' + esc(s.name) + '</h3><p class="card-desc mono">' + esc(s.code) + ' · ' + esc(s.type || "State/UT") + '</p></div>' +
                    ui.badge(cfg.formatStatusLabel(s.integration_status || "active"), cfg.statusVariant(s.integration_status || "active")) +
                  '</div>' +
                  '<div class="card-body flex-between" style="font-size:12.5px;border-top:1px solid var(--border-color);padding-top:12px;">' +
                    '<span class="text-secondary">Projects: <strong class="text-heading mono">' + esc(s.projects_count ?? 0) + '</strong></span>' +
                    '<span class="text-secondary">Released: <strong class="text-heading mono">' + esc(cfg.formatINR(s.total_released)) + '</strong></span>' +
                  '</div>' +
                '</a>';
              }).join("") +
              '</div>';
          ui.refreshIcons(grid);
        },
      });
    } catch (err) {
      document.getElementById("states-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderStateDetail(root, slug) {
    root.innerHTML = ui.pageHeader({ badge: "State Profile", title: "Loading State...", actions: '<a href="#/states" class="btn btn-outline btn-sm">All States</a>' }) +
      '<div class="container section-pad" id="state-detail-body">' + ui.skeletonKpis(4) + '</div>';
    try {
      var s = await api.apiFetch("/states/" + encodeURIComponent(slug));
      var projects = s.projects || [];
      root.innerHTML = ui.pageHeader({
        badge: s.code || "State/UT",
        title: s.name || slug,
        subtitle: "State-level allocations, releases, expenditure, and tracked projects.",
        actions: '<a href="#/states" class="btn btn-outline btn-sm"><i data-lucide="arrow-left" style="width:14px;height:14px;"></i> All States</a>',
      }) + '<div class="container section-pad stack">' +
        '<div class="grid grid-4">' +
          ui.kpiCard({ label: "Total Sanctioned", value: cfg.formatINR(s.total_sanctioned), icon: "landmark" }) +
          ui.kpiCard({ label: "Total Released", value: cfg.formatINR(s.total_released), icon: "banknote" }) +
          ui.kpiCard({ label: "Recorded Expenditure", value: cfg.formatINR(s.total_expenditure), icon: "check-circle-2", variant: "green" }) +
          ui.kpiCard({ label: "Tracked Projects", value: projects.length, icon: "folder-kanban", variant: "saffron" }) +
        '</div>' +
        '<div class="card">' +
          '<div class="card-header flex-between"><div><h3 class="card-title">State Projects</h3><p class="card-desc">Public works tracked in ' + esc(s.name || slug) + '</p></div></div>' +
          (projects.length === 0
            ? '<div class="card-body">' + ui.emptyState({ icon: "folder-open", title: "No projects synced yet", message: "No projects are currently linked to this State/UT." }) + '</div>'
            : '<div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Name</th><th>Status</th><th>Released</th></tr></thead><tbody>' +
              projects.map(function (p) {
                return '<tr><td class="mono"><a href="#/projects/' + esc(p.id) + '" style="color:var(--text-accent);font-weight:700;">' + esc(p.project_code) + '</a></td><td><a href="#/projects/' + esc(p.id) + '" style="font-weight:600;">' + esc(p.name) + '</a></td><td>' + ui.badge(cfg.formatStatusLabel(p.status), cfg.statusVariant(p.status)) + '</td><td class="mono" style="font-weight:600;">' + esc(cfg.formatINR(p.released_amount)) + '</td></tr>';
              }).join("") +
            '</tbody></table></div>') +
        '</div>' +
      '</div>';
      ui.refreshIcons(root);
    } catch (err) {
      document.getElementById("state-detail-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderDepartments(root) {
    root.innerHTML = ui.pageHeader({ badge: "Ministries & Departments", title: "Government Departments", subtitle: "Central and State implementing departments tracked on JAN NIDHI." }) +
      '<div class="container section-pad stack" id="dept-body">' + ui.skeletonTable(6) + '</div>';
    try {
      var rows = await api.apiFetch("/departments");
      var body = document.getElementById("dept-body");
      body.innerHTML =
        ui.toolbar({
          searchId: "dept-search",
          searchPlaceholder: "Search departments, codes, or ministries...",
          chips: [
            { value: "all", label: "All (" + rows.length + ")" },
            { value: "central", label: "Central" },
            { value: "state", label: "State" },
          ],
          activeChip: "all",
        }) +
        '<div id="dept-table-wrap"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "dept-search",
        onChange: function (f) {
          var filtered = rows.filter(function (d) {
            var lvl = String(d.level || "").toLowerCase();
            var matchChip = f.chip === "all" || lvl === f.chip;
            var matchQ = !f.query || (d.code + " " + d.name + " " + (d.ministry || "")).toLowerCase().indexOf(f.query) !== -1;
            return matchChip && matchQ;
          });
          var wrap = document.getElementById("dept-table-wrap");
          wrap.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "building-2", title: "No departments matched", message: "Adjust your search query or level filter." })
            : '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Department Name</th><th>Level</th><th>Ministry</th></tr></thead><tbody>' +
              filtered.map(function (d) {
                return '<tr><td class="mono">' + esc(d.code) + '</td><td style="font-weight:600;">' + esc(d.name) + '</td><td>' + ui.badge(cfg.formatStatusLabel(d.level), "navy") + '</td><td class="text-secondary">' + esc(d.ministry || "—") + '</td></tr>';
              }).join("") +
              '</tbody></table></div></div>';
          ui.refreshIcons(wrap);
        },
      });
    } catch (err) {
      document.getElementById("dept-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderSchemes(root) {
    root.innerHTML = ui.pageHeader({ badge: "Public Schemes", title: "Government Schemes & Programs", subtitle: "Explore Central and State-sponsored welfare and infrastructure schemes." }) +
      '<div class="container section-pad stack" id="schemes-body">' + ui.skeletonKpis(6) + '</div>';
    try {
      var rows = await api.apiFetch("/schemes");
      var body = document.getElementById("schemes-body");
      body.innerHTML =
        ui.toolbar({
          searchId: "schemes-search",
          searchPlaceholder: "Search schemes by name or code...",
          chips: [
            { value: "all", label: "All (" + rows.length + ")" },
            { value: "central", label: "Central" },
            { value: "state", label: "State" },
          ],
          activeChip: "all",
        }) +
        '<div id="schemes-grid"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "schemes-search",
        onChange: function (f) {
          var filtered = rows.filter(function (s) {
            var lvl = String(s.level || "central").toLowerCase();
            var matchChip = f.chip === "all" || lvl === f.chip;
            var matchQ = !f.query || (s.code + " " + s.name + " " + (s.description || "")).toLowerCase().indexOf(f.query) !== -1;
            return matchChip && matchQ;
          });
          var grid = document.getElementById("schemes-grid");
          grid.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "layers", title: "No schemes found", message: "Try a different keyword or level filter." })
            : '<div class="grid grid-3">' +
              filtered.map(function (s) {
                return '<a href="#/schemes/' + esc(s.id) + '" class="card card-hover">' +
                  '<div class="card-header"><div class="flex-between"><span class="mono" style="font-size:11.5px;color:var(--text-muted);">' + esc(s.code) + '</span>' + ui.badge(cfg.formatStatusLabel(s.level || "central"), "navy") + '</div><h3 class="card-title mt-2">' + esc(s.name) + '</h3></div>' +
                  '<div class="card-body"><p class="card-desc" style="margin:0;">' + esc(s.description || "Official government scheme tracked under JAN NIDHI.") + '</p></div>' +
                '</a>';
              }).join("") +
              '</div>';
          ui.refreshIcons(grid);
        },
      });
    } catch (err) {
      document.getElementById("schemes-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderSchemeDetail(root, id) {
    root.innerHTML = ui.pageHeader({ badge: "Scheme Detail", title: "Loading Scheme...", actions: '<a href="#/schemes" class="btn btn-outline btn-sm">All Schemes</a>' }) +
      '<div class="container section-pad" id="scheme-detail-body">' + ui.skeletonKpis(3) + '</div>';
    try {
      var s = await api.apiFetch("/schemes/" + encodeURIComponent(id));
      root.innerHTML = ui.pageHeader({
        badge: s.code || "Scheme",
        title: s.name || "Scheme",
        subtitle: s.description || "",
        actions: '<a href="#/schemes" class="btn btn-outline btn-sm"><i data-lucide="arrow-left" style="width:14px;height:14px;"></i> All Schemes</a>',
      }) + '<div class="container section-pad stack">' +
        '<div class="grid grid-3">' +
          ui.kpiCard({ label: "Governance Level", value: cfg.formatStatusLabel(s.level), icon: "shield", valueStyle: "font-size:18px;" }) +
          ui.kpiCard({ label: "Allocated Budget", value: cfg.formatINR(s.total_allocated), icon: "landmark", variant: "green" }) +
          ui.kpiCard({ label: "Linked Projects", value: (s.projects || []).length, icon: "folder-kanban", variant: "saffron" }) +
        '</div>' +
      '</div>';
      ui.refreshIcons(root);
    } catch (err) {
      document.getElementById("scheme-detail-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderProjects(root, queryStr) {
    var params = new URLSearchParams(queryStr || "");
    var initialSearch = params.get("search") || "";
    root.innerHTML = ui.pageHeader({
      badge: "Projects Directory",
      title: "Tracked Government Projects",
      subtitle: "Search by project code, title, state, or filter by execution status.",
      actions: '<a href="#/map" class="btn btn-outline btn-sm"><i data-lucide="map-pin" style="width:14px;height:14px;"></i> View on Map</a>',
    }) + '<div class="container section-pad stack">' +
      '<form id="proj-filter-form" class="toolbar-card">' +
        '<div class="search-input-wrap"><span class="search-icon"><i data-lucide="search" style="width:15px;height:15px;"></i></span><input id="proj-search-inp" class="input" value="' + esc(initialSearch) + '" placeholder="Search projects, codes, states..." /></div>' +
        '<div class="chip-group" id="proj-status-chips">' +
          '<button type="button" class="chip-btn active" data-proj-status="all">All</button>' +
          '<button type="button" class="chip-btn" data-proj-status="in_progress">In Progress</button>' +
          '<button type="button" class="chip-btn" data-proj-status="completed">Completed</button>' +
          '<button type="button" class="chip-btn" data-proj-status="delayed">Delayed</button>' +
        '</div>' +
        '<button type="submit" class="btn btn-primary btn-sm">Search</button>' +
      '</form>' +
      '<div id="projects-body">' + ui.skeletonTable(8) + '</div>' +
    '</div>';
    ui.refreshIcons(root);

    var allItems = [];
    var statusFilter = "all";

    function renderTable() {
      var body = document.getElementById("projects-body");
      var filtered = allItems.filter(function (p) {
        return statusFilter === "all" || String(p.status || "").toLowerCase() === statusFilter;
      });
      body.innerHTML = filtered.length === 0
        ? ui.emptyState({ icon: "folder-search", title: "No projects matched", message: "Try clearing the search term or status filter." })
        : '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Project Name</th><th>State</th><th>Status</th><th>Sanctioned</th><th>Released</th><th>Progress</th></tr></thead><tbody>' +
          filtered.map(function (p) {
            var pct = p.official_physical_progress_pct != null ? Number(p.official_physical_progress_pct) : 0;
            return '<tr>' +
              '<td class="mono"><a href="#/projects/' + esc(p.id) + '" style="color:var(--text-accent);font-weight:700;">' + esc(p.project_code) + '</a></td>' +
              '<td><a href="#/projects/' + esc(p.id) + '" style="font-weight:600;">' + esc(p.name) + '</a></td>' +
              '<td>' + esc(p.state_name || "—") + '</td>' +
              '<td>' + ui.badge(cfg.formatStatusLabel(p.status), cfg.statusVariant(p.status)) + '</td>' +
              '<td class="mono">' + esc(cfg.formatINR(p.sanctioned_amount)) + '</td>' +
              '<td class="mono" style="font-weight:600;">' + esc(cfg.formatINR(p.released_amount)) + '</td>' +
              '<td>' + ui.progressBar(pct) + '</td>' +
            '</tr>';
          }).join("") +
          '</tbody></table></div></div>';
      ui.refreshIcons(body);
    }

    async function load(q) {
      var body = document.getElementById("projects-body");
      body.innerHTML = ui.skeletonTable(8);
      try {
        var rows = await api.apiFetch("/projects" + (q ? "?search=" + encodeURIComponent(q) : ""));
        allItems = Array.isArray(rows) ? rows : (rows.items || []);
        renderTable();
      } catch (err) {
        body.innerHTML = toast.alert(err.message, "danger");
        ui.refreshIcons(body);
      }
    }

    root.querySelectorAll("[data-proj-status]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        statusFilter = btn.getAttribute("data-proj-status");
        root.querySelectorAll("[data-proj-status]").forEach(function (b) { b.classList.toggle("active", b === btn); });
        renderTable();
      });
    });

    document.getElementById("proj-filter-form").addEventListener("submit", function (e) {
      e.preventDefault();
      load(document.getElementById("proj-search-inp").value.trim());
    });
    load(initialSearch);
  }

  async function renderProjectDetail(root, id) {
    root.innerHTML = ui.pageHeader({ badge: "Project Dossier", title: "Loading Project...", actions: '<a href="#/projects" class="btn btn-outline btn-sm">All Projects</a>' }) +
      '<div class="container section-pad" id="proj-detail-body">' + ui.skeletonKpis(4) + '</div>';
    try {
      var p = await api.apiFetch("/projects/" + encodeURIComponent(id));
      var fin = p.financials || {};
      var geo = p.geography || {};
      var prog = p.physical_progress || {};
      var pct = prog.official_physical_progress_pct != null ? Number(prog.official_physical_progress_pct) : (p.official_physical_progress_pct != null ? Number(p.official_physical_progress_pct) : 0);
      var stateName = geo.state || p.state_name || "";
      var deptName = (p.department && p.department.name) || p.department_name || "";
      var contractorNames = (p.contractors && p.contractors.length)
        ? p.contractors.map(function (c) { return c.name; }).filter(Boolean).join(", ")
        : (p.contractor_name || "Public Agency");
      var docs = Array.isArray(p.documents) ? p.documents : [];

      root.innerHTML = ui.pageHeader({
        badge: p.project_code || "Project",
        title: p.name || "Project Detail",
        subtitle: stateName + (deptName ? " · " + deptName : ""),
        actions: '<a href="#/projects" class="btn btn-outline btn-sm"><i data-lucide="arrow-left" style="width:14px;height:14px;"></i> Back to Projects</a>',
      }) + '<div class="container section-pad stack">' +
        '<div class="grid grid-4">' +
          ui.kpiCard({ label: "Sanctioned", value: cfg.formatINR(fin.sanctioned ?? p.sanctioned_amount), icon: "landmark" }) +
          ui.kpiCard({ label: "Released", value: cfg.formatINR(fin.released ?? p.released_amount), icon: "banknote" }) +
          ui.kpiCard({ label: "Recorded Expenditure", value: cfg.formatINR(fin.recorded_expenditure ?? p.recorded_expenditure), icon: "check-circle-2", variant: "green" }) +
          ui.kpiCard({ label: "Physical Progress", value: pct + "%", icon: "activity", variant: "saffron" }) +
        '</div>' +
        '<div class="card">' +
          '<div class="card-header flex-between"><h3 class="card-title">Project Dossier &amp; Metadata</h3>' + ui.badge(cfg.formatStatusLabel(p.status), cfg.statusVariant(p.status)) + '</div>' +
          '<div class="card-body stack">' +
            '<p class="text-secondary" style="margin:0;">' + esc(p.description || "Official project record synced from government data portals.") + '</p>' +
            '<div><div class="field-label">Physical Completion</div>' + ui.progressBar(pct) + '</div>' +
            '<div class="meta-grid">' +
              '<div class="meta-item"><div class="meta-label">Project Code</div><div class="meta-value mono">' + esc(p.project_code || "—") + '</div></div>' +
              '<div class="meta-item"><div class="meta-label">State / UT</div><div class="meta-value">' + esc(stateName || "—") + '</div></div>' +
              '<div class="meta-item"><div class="meta-label">Department</div><div class="meta-value">' + esc(deptName || "—") + '</div></div>' +
              '<div class="meta-item"><div class="meta-label">Executing Contractor</div><div class="meta-value">' + esc(contractorNames) + '</div></div>' +
            '</div>' +
          '</div>' +
        '</div>' +
        '<div class="card">' +
          '<div class="card-header flex-between"><h3 class="card-title">Supporting Documents &amp; Evidence (' + docs.length + ')</h3></div>' +
          '<div class="card-body">' +
            (docs.length === 0
              ? ui.emptyState({ icon: "file-text", title: "No supporting documents yet", message: "No official documents or utilization certificates have been linked to this project." })
              : '<div class="grid grid-2">' + docs.map(function (d) {
                  return '<div class="card" style="box-shadow:none;">' +
                    '<div class="card-header"><div class="flex-between">' + ui.badge(cfg.formatStatusLabel(d.document_type || "report"), "navy") + ui.badge(cfg.formatStatusLabel(d.verification_status || "verified"), cfg.statusVariant(d.verification_status || "verified")) + '</div><h4 class="card-title mt-2">' + esc(d.title) + '</h4></div>' +
                    '<div class="card-body"><p class="card-desc" style="margin:0;">' + esc(d.extracted_text || "Official project evidence record.") + '</p>' +
                    '<button type="button" class="btn btn-sm btn-primary mt-4" data-view-doc="' + esc(d.id) + '"><i data-lucide="file-search" style="width:13px;height:13px;"></i> View Evidence</button></div>' +
                  '</div>';
                }).join("") + '</div>') +
          '</div>' +
        '</div>' +
      '</div>';
      root.querySelectorAll("[data-view-doc]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          ui.openDocumentModal(btn.getAttribute("data-view-doc"));
        });
      });
      ui.refreshIcons(root);
    } catch (err) {
      document.getElementById("proj-detail-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderFundTracker(root) {
    root.innerHTML = ui.pageHeader({ badge: "Fund Flows", title: "Fund Allocation & Release Tracker", subtitle: "Track treasury allocations, sanctions, and installment releases." }) +
      '<div class="container section-pad stack" id="funds-body">' + ui.skeletonTable(8) + '</div>';
    try {
      var rows = await api.apiFetch("/funds");
      var items = Array.isArray(rows) ? rows : (rows.items || []);
      var totAlloc = items.reduce(function (s, f) { return s + Number(f.allocated_amount || 0); }, 0);
      var totSanc = items.reduce(function (s, f) { return s + Number(f.sanctioned_amount || 0); }, 0);
      var totRel = items.reduce(function (s, f) { return s + Number(f.released_amount || 0); }, 0);

      var body = document.getElementById("funds-body");
      body.innerHTML =
        '<div class="grid grid-3">' +
          ui.kpiCard({ label: "Visible Allocated", value: cfg.formatINR(totAlloc), icon: "pie-chart" }) +
          ui.kpiCard({ label: "Visible Sanctioned", value: cfg.formatINR(totSanc), icon: "landmark" }) +
          ui.kpiCard({ label: "Visible Released", value: cfg.formatINR(totRel), icon: "banknote", variant: "green" }) +
        '</div>' +
        ui.toolbar({ searchId: "funds-search", searchPlaceholder: "Filter by financial year or project/scheme..." }) +
        '<div id="funds-table-wrap"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "funds-search",
        onChange: function (f) {
          var filtered = items.filter(function (x) {
            return !f.query || ((x.financial_year || "") + " " + (x.project_name || x.scheme_name || "")).toLowerCase().indexOf(f.query) !== -1;
          });
          var wrap = document.getElementById("funds-table-wrap");
          wrap.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "landmark", title: "No fund records found", message: "Try a different filter term." })
            : '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Financial Year</th><th>Project / Scheme</th><th>Allocated</th><th>Sanctioned</th><th>Released</th><th>Status</th></tr></thead><tbody>' +
              filtered.map(function (r) {
                return '<tr><td class="mono">' + esc(r.financial_year || "—") + '</td><td style="font-weight:600;">' + esc(r.project_name || r.scheme_name || "Fund Record") + '</td><td class="mono">' + esc(cfg.formatINR(r.allocated_amount)) + '</td><td class="mono">' + esc(cfg.formatINR(r.sanctioned_amount)) + '</td><td class="mono" style="font-weight:700;">' + esc(cfg.formatINR(r.released_amount)) + '</td><td>' + ui.badge(cfg.formatStatusLabel(r.verification_status || "verified"), cfg.statusVariant(r.verification_status || "verified")) + '</td></tr>';
              }).join("") +
              '</tbody></table></div></div>';
          ui.refreshIcons(wrap);
        },
      });
    } catch (err) {
      document.getElementById("funds-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderExpenditure(root) {
    var csvUrl = cfg.getApiBaseUrl() + "/expenditure/export.csv";
    root.innerHTML = ui.pageHeader({
      badge: "Expenditure Ledger",
      title: "Officially Recorded Expenditure",
      subtitle: "Verified expenditure vouchers, utilization entries, and open CSV export.",
      actions: '<a href="' + esc(csvUrl) + '" target="_blank" rel="noopener" class="btn btn-primary btn-sm"><i data-lucide="download" style="width:14px;height:14px;"></i> Export CSV</a>',
    }) + '<div class="container section-pad stack" id="exp-body">' + ui.skeletonTable(8) + '</div>';
    ui.refreshIcons(root);
    try {
      var rows = await api.apiFetch("/expenditure");
      var items = Array.isArray(rows) ? rows : (rows.items || []);
      var totExp = items.reduce(function (s, e) { return s + Number(e.amount || 0); }, 0);
      var body = document.getElementById("exp-body");
      body.innerHTML =
        '<div class="grid grid-2">' +
          ui.kpiCard({ label: "Total Recorded Expenditure", value: cfg.formatINR(totExp), icon: "receipt", variant: "green" }) +
          ui.kpiCard({ label: "Verified Vouchers", value: items.length, icon: "file-check" }) +
        '</div>' +
        ui.toolbar({ searchId: "exp-search", searchPlaceholder: "Search by project, category, or voucher number..." }) +
        '<div id="exp-table-wrap"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "exp-search",
        onChange: function (f) {
          var filtered = items.filter(function (e) {
            return !f.query || ((e.project_name || "") + " " + (e.category || "") + " " + (e.voucher_number || "")).toLowerCase().indexOf(f.query) !== -1;
          });
          var wrap = document.getElementById("exp-table-wrap");
          wrap.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "receipt", title: "No expenditure vouchers found", message: "Adjust your search filter." })
            : '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Date</th><th>Project</th><th>Category</th><th>Amount</th><th>Voucher</th></tr></thead><tbody>' +
              filtered.map(function (e) {
                return '<tr><td>' + esc(cfg.formatDate(e.recorded_date || e.created_at)) + '</td><td style="font-weight:600;">' + esc(e.project_name || e.project_id || "—") + '</td><td>' + ui.badge(e.category || "Capital", "default") + '</td><td class="mono" style="font-weight:700;color:var(--text-green);">' + esc(cfg.formatINR(e.amount)) + '</td><td class="mono">' + esc(e.voucher_number || "—") + '</td></tr>';
              }).join("") +
              '</tbody></table></div></div>';
          ui.refreshIcons(wrap);
        },
      });
    } catch (err) {
      document.getElementById("exp-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderContractors(root) {
    root.innerHTML = ui.pageHeader({ badge: "Vendors & Contractors", title: "Contractor Registry", subtitle: "Publicly disclosed executing agencies and contractors." }) +
      '<div class="container section-pad stack" id="contractors-body">' + ui.skeletonTable(6) + '</div>';
    try {
      var rows = await api.apiFetch("/contractors");
      var list = rows || [];
      var body = document.getElementById("contractors-body");
      body.innerHTML =
        ui.toolbar({ searchId: "ctr-search", searchPlaceholder: "Search contractor name, registration, or category..." }) +
        '<div id="ctr-table-wrap"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "ctr-search",
        onChange: function (f) {
          var filtered = list.filter(function (c) {
            return !f.query || ((c.name || "") + " " + (c.registration_number || "") + " " + (c.category || "")).toLowerCase().indexOf(f.query) !== -1;
          });
          var wrap = document.getElementById("ctr-table-wrap");
          wrap.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "hard-hat", title: "No contractors found", message: "Try another search query." })
            : '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Name</th><th>Registration</th><th>Category</th><th>Rating / Status</th></tr></thead><tbody>' +
              filtered.map(function (c) {
                return '<tr><td style="font-weight:600;">' + esc(c.name) + '</td><td class="mono">' + esc(c.registration_number || "—") + '</td><td>' + esc(c.category || "Infrastructure") + '</td><td>' + ui.badge(cfg.formatStatusLabel(c.status || "active"), cfg.statusVariant(c.status || "active")) + '</td></tr>';
              }).join("") +
              '</tbody></table></div></div>';
          ui.refreshIcons(wrap);
        },
      });
    } catch (err) {
      document.getElementById("contractors-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderProgress(root) {
    root.innerHTML = ui.pageHeader({ badge: "Physical Progress", title: "Work Milestones & Completion", subtitle: "Field progress percentages and milestone updates." }) +
      '<div class="container section-pad stack" id="progress-body">' + ui.skeletonTable(6) + '</div>';
    try {
      var rows = await api.apiFetch("/progress");
      var list = rows || [];
      var body = document.getElementById("progress-body");
      body.innerHTML =
        ui.toolbar({ searchId: "prog-search", searchPlaceholder: "Filter by project or milestone..." }) +
        '<div id="prog-table-wrap"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "prog-search",
        onChange: function (f) {
          var filtered = list.filter(function (r) {
            return !f.query || ((r.project_name || "") + " " + (r.milestone_name || r.remarks || "")).toLowerCase().indexOf(f.query) !== -1;
          });
          var wrap = document.getElementById("prog-table-wrap");
          wrap.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "activity", title: "No milestones matched", message: "Adjust your search filter." })
            : '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Project</th><th>Milestone</th><th>Progress</th><th>Reported</th></tr></thead><tbody>' +
              filtered.map(function (r) {
                var pct = Number(r.physical_progress_pct || r.progress_pct || 0);
                return '<tr><td style="font-weight:600;">' + esc(r.project_name || r.project_id || "Project") + '</td><td>' + esc(r.milestone_name || r.remarks || "Update") + '</td><td>' + ui.progressBar(pct) + '</td><td>' + esc(cfg.formatDate(r.reported_at || r.created_at)) + '</td></tr>';
              }).join("") +
              '</tbody></table></div></div>';
          ui.refreshIcons(wrap);
        },
      });
    } catch (err) {
      document.getElementById("progress-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderDocuments(root) {
    root.innerHTML = ui.pageHeader({ badge: "Official Records", title: "Documents, Audits & Utilization Certificates", subtitle: "Publicly archived PDFs, CAG audit extracts, and tender documents." }) +
      '<div class="container section-pad stack" id="docs-body">' + ui.skeletonKpis(4) + '</div>';
    try {
      var rows = await api.apiFetch("/documents");
      var list = rows || [];
      var body = document.getElementById("docs-body");
      body.innerHTML =
        ui.toolbar({ searchId: "docs-search", searchPlaceholder: "Search documents by title, type, or description..." }) +
        '<div id="docs-grid"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "docs-search",
        onChange: function (f) {
          var filtered = list.filter(function (d) {
            return !f.query || ((d.title || "") + " " + (d.document_type || "") + " " + (d.extracted_text || d.description || "") + " " + (d.project_name || "") + " " + (d.state_name || "")).toLowerCase().indexOf(f.query) !== -1;
          });
          var grid = document.getElementById("docs-grid");
          grid.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "file-text", title: "No documents found", message: "Try clearing your search." })
            : '<div class="grid grid-3">' +
              filtered.map(function (d) {
                var summary = d.extracted_text || d.description || "Official transparency document.";
                return '<div class="card card-hover">' +
                  '<div class="card-header"><div class="flex-between"><span class="badge badge-navy">' + esc(cfg.formatStatusLabel(d.document_type || "Report")) + '</span>' + ui.badge(cfg.formatStatusLabel(d.verification_status || "verified"), cfg.statusVariant(d.verification_status || "verified")) + '</div><h3 class="card-title mt-2">' + esc(d.title) + '</h3>' + (d.project_name ? '<p class="text-xs text-muted mt-1" style="margin:4px 0 0;">' + esc(d.project_name) + '</p>' : '') + '</div>' +
                  '<div class="card-body"><p class="card-desc" style="margin:0;">' + esc(summary) + '</p>' +
                  '<div class="flex-row mt-4" style="gap:8px;flex-wrap:wrap;">' +
                    '<button type="button" class="btn btn-sm btn-primary" data-view-doc="' + esc(d.id) + '"><i data-lucide="file-search" style="width:13px;height:13px;"></i> View Evidence</button>' +
                  '</div></div>' +
                '</div>';
              }).join("") +
              '</div>';
          grid.querySelectorAll("[data-view-doc]").forEach(function (btn) {
            btn.addEventListener("click", function () {
              ui.openDocumentModal(btn.getAttribute("data-view-doc"));
            });
          });
          ui.refreshIcons(grid);
        },
      });
    } catch (err) {
      document.getElementById("docs-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderSources(root) {
    root.innerHTML = ui.pageHeader({ badge: "Open Data Feeds", title: "Authorized Government Data Sources", subtitle: "Live synchronization status for PFMS, PAIMANA, Data.gov.in, eGramSwaraj, and State Portals." }) +
      '<div class="container section-pad stack" id="sources-body">' + ui.skeletonTable(6) + '</div>';
    try {
      var data = await api.apiFetch("/sources");
      var list = Array.isArray(data) ? data : (data.sources || []);
      var connected = list.filter(function (s) { return s.status === "active" || s.status === "connected"; }).length;
      var body = document.getElementById("sources-body");
      body.innerHTML =
        '<div class="grid grid-3">' +
          ui.kpiCard({ label: "Total Connectors", value: list.length, icon: "database" }) +
          ui.kpiCard({ label: "Active / Connected", value: connected, icon: "check-circle-2", variant: "green" }) +
          ui.kpiCard({ label: "Pending / Other", value: Math.max(0, list.length - connected), icon: "clock", variant: "saffron" }) +
        '</div>' +
        '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Source</th><th>Category</th><th>Status</th><th>Last Sync</th></tr></thead><tbody>' +
        list.map(function (s) {
          return '<tr><td style="font-weight:600;">' + esc(s.name) + '</td><td>' + esc(s.source_type || s.category || "Portal") + '</td><td>' + ui.badge(cfg.formatStatusLabel(s.status), cfg.statusVariant(s.status)) + '</td><td>' + esc(cfg.formatDateTime(s.last_synced_at)) + '</td></tr>';
        }).join("") +
        '</tbody></table></div></div>';
      ui.refreshIcons(body);
    } catch (err) {
      document.getElementById("sources-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderCoverage(root) {
    root.innerHTML = ui.pageHeader({ badge: "Coverage Matrix", title: "All-India Data Coverage", subtitle: "Integration readiness across States, Union Territories, and Local Bodies." }) +
      '<div class="container section-pad stack" id="coverage-body">' + ui.skeletonTable(8) + '</div>';
    try {
      var rows = await api.apiFetch("/states");
      var body = document.getElementById("coverage-body");
      body.innerHTML =
        ui.toolbar({ searchId: "cov-search", searchPlaceholder: "Filter by State/UT name or code..." }) +
        '<div id="cov-table-wrap"></div>';
      ui.refreshIcons(body);

      bindToolbarFilter({
        container: body,
        searchId: "cov-search",
        onChange: function (f) {
          var filtered = rows.filter(function (s) {
            return !f.query || (s.name + " " + s.code).toLowerCase().indexOf(f.query) !== -1;
          });
          var wrap = document.getElementById("cov-table-wrap");
          wrap.innerHTML = filtered.length === 0
            ? ui.emptyState({ icon: "globe", title: "No states matched", message: "Try a different filter." })
            : '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>State / UT</th><th>Code</th><th>Integration</th><th>Projects</th></tr></thead><tbody>' +
              filtered.map(function (s) {
                return '<tr><td style="font-weight:600;"><a href="#/states/' + esc(s.slug || s.code) + '" style="color:var(--text-accent);">' + esc(s.name) + '</a></td><td class="mono">' + esc(s.code) + '</td><td>' + ui.badge(cfg.formatStatusLabel(s.integration_status || "active"), cfg.statusVariant(s.integration_status || "active")) + '</td><td class="mono" style="font-weight:600;">' + esc(s.projects_count ?? 0) + '</td></tr>';
              }).join("") +
              '</tbody></table></div></div>';
          ui.refreshIcons(wrap);
        },
      });
    } catch (err) {
      document.getElementById("coverage-body").innerHTML = toast.alert(err.message, "danger");
      ui.refreshIcons(root);
    }
  }

  async function renderFeedback(root) {
    var loggedIn = !!api.getStoredToken();
    var user = api.getStoredUser();
    var formCardHtml = loggedIn
      ? '<form id="feedback-form" class="stack">' +
          '<div><label class="field-label" for="fb-name">Your Name *</label><input id="fb-name" class="input" required value="' + esc((user && user.full_name) || "") + '" placeholder="e.g. Aarav Sharma" /></div>' +
          '<div><label class="field-label" for="fb-email">Email (for confirmation receipt)</label><input id="fb-email" type="email" class="input" value="' + esc((user && user.email) || "") + '" placeholder="you@example.com" /></div>' +
          '<div><label class="field-label" for="fb-cat">Category</label><select id="fb-cat" class="select"><option value="general">General Feedback</option><option value="project">Project Issue (Select Project Number)</option><option value="grievance">Project Delay / Grievance</option><option value="discrepancy">Fund Discrepancy</option><option value="suggestion">Platform Suggestion</option></select></div>' +
          '<div id="fb-project-wrap" style="display:none;"><label class="field-label" for="fb-project">Select Project Number *</label><select id="fb-project" class="select"><option value="">Loading projects...</option></select></div>' +
          '<div><label class="field-label" for="fb-subject">Subject *</label><input id="fb-subject" class="input" required placeholder="Brief summary" /></div>' +
          '<div><label class="field-label" for="fb-message">Detailed Message *</label><textarea id="fb-message" class="textarea" required placeholder="Describe the project, state, or concern..."></textarea></div>' +
          '<button type="submit" id="fb-submit-btn" class="btn btn-primary" style="width:100%;">Submit Feedback</button>' +
        '</form>'
      : '<div class="stack">' +
          toast.alert("Please sign in as a citizen to submit feedback or grievances.", "warning", "Login Required") +
          '<a href="#/login" class="btn btn-primary" style="width:100%;">Sign In to Submit Feedback</a>' +
        '</div>';

    root.innerHTML = ui.pageHeader({
      badge: "Citizen Accountability Desk",
      title: "Submit Citizen Feedback & Grievances",
      subtitle: "Report discrepancies, project delays, or request clarifications with automatic email confirmation.",
    }) + '<div class="container section-pad grid grid-2" style="align-items:start;">' +
      '<div class="card">' +
        '<div class="card-header"><h3 class="card-title">Submit Feedback</h3><p class="card-desc">Logged directly into the JAN NIDHI public accountability ledger.</p></div>' +
        '<div class="card-body">' + formCardHtml + '</div>' +
      '</div>' +
      '<div class="card">' +
        '<div class="card-header"><h3 class="card-title">Recent Public Submissions</h3><p class="card-desc">Latest citizen reports and verified admin responses</p></div>' +
        '<div class="card-body stack" id="fb-public-list">' + ui.skeletonTable(4) + '</div>' +
      '</div>' +
    '</div>';
    ui.refreshIcons(root);

    async function loadSummary() {
      var listEl = document.getElementById("fb-public-list");
      try {
        var rows = await api.apiFetch("/feedback/public-summary");
        listEl.innerHTML = (rows || []).length === 0
          ? ui.emptyState({ icon: "message-square", title: "No submissions yet", message: "Be the first citizen to submit public feedback or a project observation." })
          : rows.map(function (f) {
              return '<div style="padding:14px;border:1px solid var(--border-color);border-radius:12px;background:var(--bg-subtle);">' +
                '<div class="flex-between"><strong style="font-size:13.5px;color:var(--text-heading);">' + esc(f.subject) + '</strong>' + ui.badge(cfg.formatStatusLabel(f.status), cfg.statusVariant(f.status)) + '</div>' +
                '<div style="font-size:11.5px;color:var(--text-muted);margin-top:4px;">' + esc(cfg.formatStatusLabel(f.category)) + ' · ' + esc(cfg.formatDate(f.created_at)) + '</div>' +
                (f.admin_response ? '<div class="alert alert-success mt-2" style="padding:8px 10px;font-size:12px;"><strong>Admin Response:</strong> ' + esc(f.admin_response) + '</div>' : '') +
              '</div>';
            }).join("");
        ui.refreshIcons(listEl);
      } catch (err) {
        listEl.innerHTML = toast.alert(err.message, "danger");
        ui.refreshIcons(listEl);
      }
    }

    var fbForm = document.getElementById("feedback-form");
    if (fbForm) {
      var fbCat = document.getElementById("fb-cat");
      var fbProjWrap = document.getElementById("fb-project-wrap");
      var fbProjSel = document.getElementById("fb-project");
      var projectsLoaded = false;

      async function ensureProjectsLoaded() {
        if (projectsLoaded || !fbProjSel) return;
        try {
          var pRes = await api.apiFetch("/projects?limit=200");
          var pItems = Array.isArray(pRes) ? pRes : (pRes.items || []);
          fbProjSel.innerHTML = '<option value="">-- Choose Project Number --</option>' +
            pItems.map(function (p) {
              return '<option value="' + esc(p.id) + '">' + esc(p.project_code) + ' — ' + esc(p.name) + '</option>';
            }).join("");
          projectsLoaded = true;
        } catch (err) {
          fbProjSel.innerHTML = '<option value="">Unable to load projects</option>';
        }
      }

      function toggleProjectPicker() {
        var val = fbCat ? fbCat.value : "general";
        var needsProj = val === "project" || val === "grievance" || val === "discrepancy";
        if (fbProjWrap) fbProjWrap.style.display = needsProj ? "block" : "none";
        if (fbProjSel) fbProjSel.required = val === "project";
        if (needsProj) ensureProjectsLoaded();
      }
      if (fbCat) {
        fbCat.addEventListener("change", toggleProjectPicker);
        toggleProjectPicker();
      }

      fbForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      var btn = document.getElementById("fb-submit-btn");
      btn.disabled = true;
      btn.textContent = "Submitting...";
      try {
        var selectedProjId = (fbProjWrap && fbProjWrap.style.display !== "none" && fbProjSel) ? (fbProjSel.value || null) : null;
        var res = await api.apiFetch("/feedback", {
          method: "POST",
          body: JSON.stringify({
            citizen_name: document.getElementById("fb-name").value.trim(),
            citizen_email: document.getElementById("fb-email").value.trim() || null,
            category: document.getElementById("fb-cat").value,
            project_id: selectedProjId,
            subject: document.getElementById("fb-subject").value.trim(),
            message: document.getElementById("fb-message").value.trim(),
          }),
        });
        toast.show(
          "Feedback Submitted",
          res.email_notified ? "Confirmation email sent!" : "Your report has been logged (ID: " + res.id + ").",
          "success"
        );
        e.target.reset();
        loadSummary();
      } catch (err) {
        toast.show("Submission Failed", err.message, "danger");
      } finally {
        btn.disabled = false;
        btn.textContent = "Submit Feedback";
      }
      });
    }

    loadSummary();
  }

  global.JanNidhiPagesData = {
    states: renderStates,
    stateDetail: renderStateDetail,
    departments: renderDepartments,
    schemes: renderSchemes,
    schemeDetail: renderSchemeDetail,
    projects: renderProjects,
    projectDetail: renderProjectDetail,
    fundTracker: renderFundTracker,
    expenditure: renderExpenditure,
    contractors: renderContractors,
    progress: renderProgress,
    documents: renderDocuments,
    sources: renderSources,
    coverage: renderCoverage,
    feedback: renderFeedback,
  };
})(window);
