(function (global) {
  "use strict";

  var NAV_ITEMS = [
    { label: "Home", href: "/" },
    { label: "Dashboard", href: "/dashboard" },
    { label: "States & UTs", href: "/states" },
    { label: "Departments", href: "/departments" },
    { label: "Schemes", href: "/schemes" },
    { label: "Projects", href: "/projects" },
    { label: "Fund Tracker", href: "/fund-tracker" },
    { label: "Expenditure", href: "/expenditure-tracker" },
    { label: "Contractors", href: "/contractors" },
    { label: "Progress", href: "/progress" },
    { label: "Analytics", href: "/analytics" },
    { label: "India Map", href: "/map" },
    { label: "Documents", href: "/documents" },
    { label: "Data Sources", href: "/data-sources" },
    { label: "Data Coverage", href: "/data-coverage" },
    { label: "Citizen Feedback", href: "/feedback" },
    { label: "About", href: "/about" },
  ];

  var PRIMARY = NAV_ITEMS.slice(0, 7);
  var MORE = NAV_ITEMS.slice(7);

  function esc(v) { return global.JanNidhiConfig.escapeHtml(v); }

  var BRAND_SVG =
    '<svg viewBox="0 0 36 36" width="22" height="22" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
      '<path d="M18 3L5 8.5V17.5C5 25.3 10.5 31.8 18 33.5C25.5 31.8 31 25.3 31 17.5V8.5L18 3Z" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>' +
      '<path d="M12.5 18.2L16.2 21.8L24 13.8" stroke="#f59e0b" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' +
    '</svg>';

  function renderHeader(currentPath) {
    var header = document.getElementById("site-header");
    if (!header) return;
    var user = global.JanNidhiApi.getStoredUser();
    var resolved = global.JanNidhiTheme.getResolved();
    var mode = global.JanNidhiTheme.getMode();

    var authHtml = user
      ? '<span class="utility-link utility-link--green"><i data-lucide="user-check" style="width:13px;height:13px;"></i>' +
        esc(user.full_name) +
        '</span><button type="button" id="hdr-logout-btn" class="utility-link utility-link--danger"><i data-lucide="log-out" style="width:13px;height:13px;"></i> Sign Out</button>'
      : '<a href="#/login" class="utility-link">Citizen Login</a><a href="#/signup" class="utility-link utility-link--amber">Sign Up</a>';

    var themeIcon = resolved === "dark" ? "sun" : "moon";
    var themeLabel = mode === "system" ? "System" : resolved === "dark" ? "Dark" : "Light";

    header.innerHTML =
      '<div class="tricolor-bar"></div>' +
      '<div class="utility-bar">' +
        '<div class="container utility-inner">' +
          '<div class="utility-brand-note">' +
            '<span class="live-pill" id="live-sync-pill"><span class="live-dot"></span><span>Live Sync</span></span>' +
            '<span>JAN NIDHI — National Public Transparency &amp; Accountability Platform</span>' +
          '</div>' +
          '<div class="utility-actions">' +
            '<a href="#/assistant" class="utility-link utility-link--amber"><i data-lucide="bot" style="width:14px;height:14px;"></i> JAN NIDHI AI (EN / हिंदी)</a>' +
            authHtml +
            '<div class="dropdown" id="theme-dropdown">' +
              '<button type="button" class="theme-btn" id="theme-toggle-btn" aria-label="Change color theme">' +
                '<i data-lucide="' + themeIcon + '" style="width:13px;height:13px;"></i>' +
                '<span>' + esc(themeLabel) + '</span>' +
                '<i data-lucide="chevron-down" style="width:12px;height:12px;"></i>' +
              '</button>' +
              '<div class="dropdown-menu" style="width:140px;">' +
                ["light", "dark", "system"].map(function (m) {
                  return '<button type="button" class="dropdown-item ' + (mode === m ? "active" : "") + '" data-theme-mode="' + m + '">' +
                    '<i data-lucide="' + (m === "dark" ? "moon" : m === "light" ? "sun" : "monitor") + '" style="width:14px;height:14px;"></i>' +
                    '<span style="text-transform:capitalize;">' + m + "</span></button>";
                }).join("") +
              '</div>' +
            '</div>' +
            '<a href="#/admin" class="utility-link"><i data-lucide="shield" style="width:13px;height:13px;"></i> Admin Portal</a>' +
          '</div>' +
        '</div>' +
      '</div>' +
      '<div class="container nav-bar">' +
        '<a href="#/" class="brand-lockup">' +
          '<span class="brand-badge" aria-hidden="true">' + BRAND_SVG + '</span>' +
          '<div>' +
            '<div class="brand-title">JAN NIDHI</div>' +
            '<div class="brand-tagline">Every Rupee Accounted For. Every Project Visible.</div>' +
          '</div>' +
        '</a>' +
        '<nav class="desktop-nav" aria-label="Primary navigation">' +
          PRIMARY.map(function (item) {
            var active = currentPath === item.href ? " active" : "";
            return '<a href="#' + item.href + '" class="nav-link' + active + '">' + esc(item.label) + "</a>";
          }).join("") +
          '<div class="dropdown" id="more-nav-dropdown">' +
            '<button type="button" class="nav-link" id="more-nav-btn" style="border:none;background:none;cursor:pointer;display:inline-flex;align-items:center;gap:4px;">' +
              'More <i data-lucide="chevron-down" style="width:14px;height:14px;"></i>' +
            '</button>' +
            '<div class="dropdown-menu">' +
              MORE.map(function (item) {
                var active = currentPath === item.href ? " active" : "";
                return '<a href="#' + item.href + '" class="dropdown-item' + active + '">' + esc(item.label) + "</a>";
              }).join("") +
            '</div>' +
          '</div>' +
        '</nav>' +
        '<div class="mobile-actions">' +
          '<button type="button" class="icon-btn" id="mobile-theme-btn" aria-label="Toggle dark mode"><i data-lucide="' + themeIcon + '" style="width:18px;height:18px;"></i></button>' +
          '<button type="button" class="icon-btn" id="mobile-menu-btn" aria-label="Open menu"><i data-lucide="menu" style="width:20px;height:20px;"></i></button>' +
        '</div>' +
      '</div>' +
      '<div class="mobile-drawer" id="mobile-drawer">' +
        '<div class="mobile-nav-grid">' +
          NAV_ITEMS.map(function (item) {
            var active = currentPath === item.href ? " active" : "";
            return '<a href="#' + item.href + '" class="mobile-nav-link' + active + '">' + esc(item.label) + "</a>";
          }).join("") +
        '</div>' +
      '</div>';

    // Bind events
    var logoutBtn = document.getElementById("hdr-logout-btn");
    if (logoutBtn) {
      logoutBtn.addEventListener("click", function () {
        global.JanNidhiApi.clearStoredAuth();
        global.JanNidhiToast.show("Signed out", "Your session has been cleared.", "info");
        renderHeader(currentPath);
      });
    }

    var themeDrop = document.getElementById("theme-dropdown");
    var themeBtn = document.getElementById("theme-toggle-btn");
    if (themeBtn && themeDrop) {
      themeBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        themeDrop.classList.toggle("open");
      });
      themeDrop.querySelectorAll("[data-theme-mode]").forEach(function (btn) {
        btn.addEventListener("click", function () {
          global.JanNidhiTheme.setMode(btn.getAttribute("data-theme-mode"));
          themeDrop.classList.remove("open");
          renderHeader(currentPath);
        });
      });
    }

    var mobThemeBtn = document.getElementById("mobile-theme-btn");
    if (mobThemeBtn) {
      mobThemeBtn.addEventListener("click", function () {
        global.JanNidhiTheme.toggle();
        renderHeader(currentPath);
      });
    }

    var moreDrop = document.getElementById("more-nav-dropdown");
    var moreBtn = document.getElementById("more-nav-btn");
    if (moreBtn && moreDrop) {
      moreBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        moreDrop.classList.toggle("open");
      });
    }

    var mobMenuBtn = document.getElementById("mobile-menu-btn");
    var mobDrawer = document.getElementById("mobile-drawer");
    if (mobMenuBtn && mobDrawer) {
      mobMenuBtn.addEventListener("click", function () {
        mobDrawer.classList.toggle("open");
      });
      mobDrawer.querySelectorAll("a").forEach(function (a) {
        a.addEventListener("click", function () { mobDrawer.classList.remove("open"); });
      });
    }

    if (global.lucide && global.lucide.createIcons) {
      global.lucide.createIcons({ nodes: [header] });
    }

    var mbn = document.getElementById("mobile-bottom-nav");
    if (mbn) {
      mbn.querySelectorAll("[data-mbn]").forEach(function (el) {
        el.classList.toggle("active", el.getAttribute("data-mbn") === currentPath);
      });
      if (global.lucide && global.lucide.createIcons) {
        global.lucide.createIcons({ nodes: [mbn] });
      }
    }
  }

  document.addEventListener("click", function () {
    document.querySelectorAll(".dropdown.open").forEach(function (d) { d.classList.remove("open"); });
  });

  function renderFooter() {
    var footer = document.getElementById("site-footer");
    if (!footer) return;
    footer.innerHTML =
      '<div class="container">' +
        '<div class="footer-grid">' +
          '<div>' +
            '<div class="flex-row" style="gap:10px;margin-bottom:8px;">' +
              '<span class="brand-badge" style="width:32px;height:32px;border-radius:8px;" aria-hidden="true">' + BRAND_SVG + '</span>' +
              '<div style="font-size:16px;font-weight:800;color:#fff;">JAN NIDHI</div>' +
            '</div>' +
            '<p style="margin:0;color:#94a3b8;max-width:360px;line-height:1.6;">' +
              'Independent National Public Transparency &amp; Fund Accountability Platform for India. ' +
              'Tracking allocations, sanctions, releases, expenditure, contractors, and physical progress.' +
            '</p>' +
          '</div>' +
          '<div>' +
            '<h4 class="footer-heading">Trackers</h4>' +
            '<ul class="footer-links">' +
              '<li><a href="#/dashboard">National Dashboard</a></li>' +
              '<li><a href="#/fund-tracker">Fund Tracker</a></li>' +
              '<li><a href="#/expenditure-tracker">Expenditure Tracker</a></li>' +
              '<li><a href="#/projects">Projects Directory</a></li>' +
            '</ul>' +
          '</div>' +
          '<div>' +
            '<h4 class="footer-heading">Coverage</h4>' +
            '<ul class="footer-links">' +
              '<li><a href="#/states">States &amp; UTs</a></li>' +
              '<li><a href="#/departments">Departments</a></li>' +
              '<li><a href="#/schemes">Government Schemes</a></li>' +
              '<li><a href="#/map">India Map</a></li>' +
            '</ul>' +
          '</div>' +
          '<div>' +
            '<h4 class="footer-heading">Transparency</h4>' +
            '<ul class="footer-links">' +
              '<li><a href="#/data-sources">Data Sources</a></li>' +
              '<li><a href="#/documents">Documents &amp; Audits</a></li>' +
              '<li><a href="#/feedback">Citizen Feedback</a></li>' +
              '<li><a href="#/about">About JAN NIDHI</a></li>' +
            '</ul>' +
          '</div>' +
        '</div>' +
        '<div style="margin-top:28px;padding-top:18px;border-top:1px solid rgba(255,255,255,0.08);display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;font-size:12px;color:#94a3b8;">' +
          '<span>&copy; ' + new Date().getFullYear() + ' JAN NIDHI Public Transparency Initiative</span>' +
          '<span>Powered by FastAPI, PostgreSQL &amp; Authorized Open Data Connectors</span>' +
        '</div>' +
      '</div>';
  }

  function renderFloatingAssistant() {
    var root = document.getElementById("floating-ai-root");
    if (!root) return;
    root.innerHTML =
      '<button type="button" class="ai-fab" id="ai-fab-btn">' +
        '<i data-lucide="bot" style="width:17px;height:17px;"></i>' +
        '<span>Ask JAN NIDHI AI</span>' +
      '</button>' +
      '<div class="ai-drawer" id="ai-drawer" style="display:none;">' +
        '<div style="background:var(--navy-900);color:#fff;padding:13px 16px;display:flex;align-items:center;justify-content:space-between;">' +
          '<div>' +
            '<div style="font-size:13.5px;font-weight:700;">JAN NIDHI AI Assistant</div>' +
            '<div style="font-size:11px;color:#fcd34d;">English &amp; हिंदी · Database Grounded</div>' +
          '</div>' +
          '<button type="button" id="ai-drawer-close" style="background:none;border:none;color:#cbd5e1;cursor:pointer;"><i data-lucide="x" style="width:17px;height:17px;"></i></button>' +
        '</div>' +
        '<div id="ai-drawer-msgs" style="flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px;min-height:220px;max-height:330px;font-size:13px;">' +
          '<div class="alert alert-info" style="padding:10px 12px;font-size:12.5px;">Ask about state funds, project delays, schemes, or expenditure in English or Hindi.</div>' +
        '</div>' +
        '<form id="ai-drawer-form" style="padding:10px;border-top:1px solid var(--border-color);display:flex;gap:8px;background:var(--bg-surface);">' +
          '<input class="input" id="ai-drawer-input" placeholder="Ask a question..." style="min-height:38px;" required />' +
          '<button type="submit" class="btn btn-primary btn-sm">Send</button>' +
        '</form>' +
      '</div>';

    var fab = document.getElementById("ai-fab-btn");
    var drawer = document.getElementById("ai-drawer");
    var closeBtn = document.getElementById("ai-drawer-close");
    var form = document.getElementById("ai-drawer-form");
    var input = document.getElementById("ai-drawer-input");
    var msgs = document.getElementById("ai-drawer-msgs");

    fab.addEventListener("click", function () {
      drawer.style.display = drawer.style.display === "none" ? "flex" : "none";
    });
    closeBtn.addEventListener("click", function () { drawer.style.display = "none"; });

    form.addEventListener("submit", async function (e) {
      e.preventDefault();
      var q = input.value.trim();
      if (!q) return;
      input.value = "";
      msgs.innerHTML += '<div style="align-self:flex-end;background:var(--navy-800);color:#fff;padding:8px 12px;border-radius:12px 12px 2px 12px;max-width:85%;">' + esc(q) + '</div>';
      var loadingId = "ai-load-" + Date.now();
      msgs.innerHTML += '<div id="' + loadingId + '" class="skeleton skeleton-line" style="width:70%;height:34px;"></div>';
      msgs.scrollTop = msgs.scrollHeight;
      try {
        var res = await global.JanNidhiApi.apiFetch("/chatbot/query", {
          method: "POST",
          body: JSON.stringify({ question: q, language: "en" }),
        });
        var node = document.getElementById(loadingId);
        if (node) node.outerHTML = '<div style="align-self:flex-start;background:var(--bg-subtle);border:1px solid var(--border-color);padding:9px 12px;border-radius:12px 12px 12px 2px;max-width:90%;white-space:pre-wrap;">' + esc(res.answer) + '</div>';
      } catch (err) {
        var errNode = document.getElementById(loadingId);
        if (errNode) errNode.outerHTML = global.JanNidhiToast.alert(err.message, "danger");
      }
      msgs.scrollTop = msgs.scrollHeight;
    });

    if (global.lucide && global.lucide.createIcons) {
      global.lucide.createIcons({ nodes: [root] });
    }
  }

  function pageHeader(opts) {
    return (
      '<section class="page-header">' +
        '<div class="container page-header-inner">' +
          '<div>' +
            (opts.badge ? '<span class="page-badge">' + esc(opts.badge) + "</span>" : "") +
            '<h1 class="page-title">' + esc(opts.title) + "</h1>" +
            (opts.subtitle ? '<p class="page-subtitle">' + esc(opts.subtitle) + "</p>" : "") +
          "</div>" +
          (opts.actions ? '<div class="flex-row">' + opts.actions + "</div>" : "") +
        "</div>" +
      "</section>"
    );
  }

  function badge(text, variant) {
    return '<span class="badge badge-' + (variant || "default") + '">' + esc(text) + "</span>";
  }

  function skeletonKpis(count) {
    var html = '<div class="grid grid-4">';
    for (var i = 0; i < (count || 4); i++) {
      html += '<div class="card"><div class="card-header"><div class="skeleton skeleton-line skeleton-line--sm"></div><div class="skeleton skeleton-line skeleton-line--lg" style="margin-top:10px;margin-bottom:0;"></div></div></div>';
    }
    return html + "</div>";
  }

  function skeletonTable(rows) {
    var html = '<div class="card"><div class="card-body">';
    for (var i = 0; i < (rows || 5); i++) {
      html += '<div class="skeleton skeleton-line" style="height:22px;margin-bottom:12px;"></div>';
    }
    return html + "</div></div>";
  }

  function refreshIcons(container) {
    if (global.lucide && global.lucide.createIcons) {
      global.lucide.createIcons(container ? { nodes: [container] } : undefined);
    }
  }

  function kpiCard(opts) {
    var variant = opts.variant ? " kpi-card--" + opts.variant : "";
    var valClass = opts.variant === "green"
      ? " kpi-value--green"
      : opts.variant === "saffron"
        ? " kpi-value--saffron"
        : opts.variant === "danger"
          ? " kpi-value--danger"
          : "";
    var iconHtml = opts.icon
      ? '<span class="kpi-icon-badge"><i data-lucide="' + esc(opts.icon) + '" style="width:17px;height:17px;"></i></span>'
      : "";
    var cardTag = opts.href ? 'a href="' + esc(opts.href) + '"' : "div";
    var cardClose = opts.href ? "a" : "div";
    return (
      "<" + cardTag + ' class="card kpi-card' + variant + ' card-hover">' +
        '<div class="card-header flex-between" style="align-items:flex-start;">' +
          '<div style="min-width:0;">' +
            '<div class="card-desc" style="font-weight:600;text-transform:uppercase;letter-spacing:0.04em;font-size:11px;">' + esc(opts.label) + "</div>" +
            '<div class="kpi-value' + valClass + '"' + (opts.valueStyle ? ' style="' + esc(opts.valueStyle) + '"' : "") + ">" + esc(opts.value) + "</div>" +
            (opts.hint ? '<p class="card-desc" style="margin-top:6px;">' + esc(opts.hint) + "</p>" : "") +
          "</div>" +
          iconHtml +
        "</div>" +
      "</" + cardClose + ">"
    );
  }

  function progressBar(pct) {
    var val = Number.isFinite(Number(pct)) ? Math.max(0, Math.min(100, Number(pct))) : 0;
    return (
      '<div style="display:flex;align-items:center;gap:8px;min-width:120px;">' +
        '<div class="progress-track" style="flex:1;"><div class="progress-fill" style="width:' + val + '%"></div></div>' +
        '<span class="mono" style="font-size:11.5px;font-weight:600;color:var(--text-secondary);min-width:34px;text-align:right;">' + val + '%</span>' +
      '</div>'
    );
  }

  function emptyState(opts) {
    return (
      '<div class="empty-state">' +
        '<div class="empty-state-icon"><i data-lucide="' + esc(opts.icon || "inbox") + '" style="width:22px;height:22px;"></i></div>' +
        '<div style="font-size:15px;font-weight:700;color:var(--text-heading);">' + esc(opts.title || "No records found") + "</div>" +
        (opts.message ? '<p class="text-muted" style="margin:0;max-width:420px;font-size:13px;">' + esc(opts.message) + "</p>" : "") +
        (opts.actionHtml || "") +
      "</div>"
    );
  }

  function toolbar(opts) {
    var searchHtml = opts.searchId
      ? '<div class="search-input-wrap">' +
          '<span class="search-icon"><i data-lucide="search" style="width:15px;height:15px;"></i></span>' +
          '<input id="' + esc(opts.searchId) + '" class="input" value="' + esc(opts.searchValue || "") + '" placeholder="' + esc(opts.searchPlaceholder || "Search...") + '" />' +
        "</div>"
      : "";
    var chipsHtml = (opts.chips && opts.chips.length)
      ? '<div class="chip-group">' +
          opts.chips.map(function (c) {
            var active = c.value === opts.activeChip ? " active" : "";
            return '<button type="button" class="chip-btn' + active + '" data-filter-chip="' + esc(c.value) + '">' + esc(c.label) + "</button>";
          }).join("") +
        "</div>"
      : "";
    return '<div class="toolbar-card">' + searchHtml + chipsHtml + (opts.rightHtml || "") + "</div>";
  }

  global.JanNidhiUI = {
    renderHeader: renderHeader,
    renderFooter: renderFooter,
    renderFloatingAssistant: renderFloatingAssistant,
    pageHeader: pageHeader,
    badge: badge,
    kpiCard: kpiCard,
    progressBar: progressBar,
    emptyState: emptyState,
    toolbar: toolbar,
    skeletonKpis: skeletonKpis,
    skeletonTable: skeletonTable,
    refreshIcons: refreshIcons,
  };
})(window);
