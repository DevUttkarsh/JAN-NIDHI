(function (global) {
  "use strict";

  var SIDEBAR_GROUPS = [
    {
      label: "Overview",
      items: [
        { label: "Home", href: "/", icon: "home" },
        { label: "Dashboard", href: "/dashboard", icon: "layout-dashboard" },
        { label: "Analytics", href: "/analytics", icon: "trending-up" },
        { label: "India Map", href: "/map", icon: "map-pin" },
      ],
    },
    {
      label: "Funds & Projects",
      items: [
        { label: "Fund Tracker", href: "/fund-tracker", icon: "landmark" },
        { label: "Expenditure", href: "/expenditure-tracker", icon: "receipt" },
        { label: "Projects", href: "/projects", icon: "folder-kanban" },
        { label: "Schemes", href: "/schemes", icon: "layers" },
        { label: "States & UTs", href: "/states", icon: "map" },
      ],
    },
    {
      label: "Transparency",
      items: [
        { label: "Documents", href: "/documents", icon: "file-text" },
        { label: "Data Sources", href: "/data-sources", icon: "database" },
        { label: "Citizen Feedback", href: "/feedback", icon: "message-square" },
        { label: "JAN NIDHI AI", href: "/assistant", icon: "bot" },
      ],
    },
  ];

  function esc(v) { return global.JanNidhiConfig.escapeHtml(v); }

  var BRAND_SVG =
    '<svg viewBox="0 0 36 36" width="20" height="20" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">' +
      '<path d="M18 3L5 8.5V17.5C5 25.3 10.5 31.8 18 33.5C25.5 31.8 31 25.3 31 17.5V8.5L18 3Z" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>' +
      '<path d="M12.5 18.2L16.2 21.8L24 13.8" stroke="#bae6fd" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>' +
    '</svg>';

  function getRouteTitle(path) {
    if (path === "/" || path === "") return "Home";
    if (path.indexOf("/states/") === 0) return "State Profile";
    if (path.indexOf("/schemes/") === 0) return "Scheme Detail";
    if (path.indexOf("/projects/") === 0) return "Project Dossier";
    if (path === "/admin") return "Admin Control Desk";
    if (path === "/profile") return "My Profile";
    if (path === "/set-password") return "Set Password";
    if (path === "/privacy") return "Privacy Policy";
    if (path === "/terms") return "Terms & Conditions";
    for (var g = 0; g < SIDEBAR_GROUPS.length; g++) {
      var items = SIDEBAR_GROUPS[g].items;
      for (var i = 0; i < items.length; i++) {
        if (items[i].href === path) return items[i].label;
      }
    }
    return "Workspace";
  }

  function closeSidebar() {
    var sb = document.getElementById("app-sidebar");
    var bd = document.getElementById("sidebar-backdrop");
    if (sb) sb.classList.remove("open");
    if (bd) bd.classList.remove("open");
  }

  function renderSidebar(currentPath) {
    var sidebar = document.getElementById("app-sidebar");
    var backdrop = document.getElementById("sidebar-backdrop");
    if (!sidebar) return;

    var user = global.JanNidhiApi.getStoredUser();
    var hasToken = !!global.JanNidhiApi.getStoredToken();
    var isStaff = !!(hasToken && user && user.role && user.role !== "public_citizen");

    sidebar.innerHTML =
      '<div class="sidebar-brand">' +
        '<a href="#/" class="brand-lockup">' +
          '<span class="brand-badge" aria-hidden="true">' + BRAND_SVG + '</span>' +
          '<div style="min-width:0;">' +
            '<div class="brand-title">JAN NIDHI</div>' +
            '<div class="brand-tagline">Public Fund Intelligence</div>' +
          '</div>' +
        '</a>' +
        '<button type="button" id="sidebar-close-btn" class="icon-btn mobile-only-btn" style="width:32px;height:32px;" aria-label="Close menu">' +
          '<i data-lucide="x" style="width:16px;height:16px;"></i>' +
        '</button>' +
      '</div>' +
      '<div class="sidebar-scroll">' +
        SIDEBAR_GROUPS.map(function (group) {
          return '<div>' +
            '<div class="sidebar-group-label">' + esc(group.label) + '</div>' +
            '<nav class="sidebar-nav">' +
              group.items.map(function (item) {
                var isActive = currentPath === item.href || (item.href !== "/" && currentPath.indexOf(item.href + "/") === 0);
                return '<a href="#' + item.href + '" class="sidebar-link' + (isActive ? " active" : "") + '">' +
                  '<i data-lucide="' + esc(item.icon) + '" style="width:16px;height:16px;flex-shrink:0;"></i>' +
                  '<span>' + esc(item.label) + '</span>' +
                '</a>';
              }).join("") +
            '</nav>' +
          '</div>';
        }).join("") +
      '</div>' +
      '<div class="sidebar-footer">' +
        '<div class="flex-between" style="padding:0 4px;">' +
          '<span class="live-pill" id="live-sync-pill"><span class="live-dot"></span><span>Live Sync</span></span>' +
        '</div>' +
        (hasToken && user
          ? '<a href="#/profile" class="sidebar-user-card" style="text-decoration:none;color:inherit;" title="My Profile & Account">' +
              '<div style="min-width:0;">' +
                '<div style="font-size:12.5px;font-weight:700;color:var(--text-heading);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(user.full_name) + '</div>' +
                '<div style="font-size:11px;color:var(--text-muted);">My Account · ' + esc(global.JanNidhiConfig.formatStatusLabel(user.role || "citizen")) + '</div>' +
              '</div>' +
              '<span class="icon-btn" style="width:30px;height:30px;"><i data-lucide="user-cog" style="width:14px;height:14px;"></i></span>' +
            '</a>'
          : '<div class="grid grid-2" style="gap:8px;">' +
              '<a href="#/login" class="btn btn-outline btn-sm">Sign In</a>' +
              '<a href="#/signup" class="btn btn-primary btn-sm">Sign Up</a>' +
            '</div>') +
      '</div>';

    var closeBtn = document.getElementById("sidebar-close-btn");
    if (closeBtn) closeBtn.addEventListener("click", closeSidebar);
    if (backdrop) backdrop.onclick = closeSidebar;
    sidebar.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", closeSidebar);
    });

    var sbLogout = document.getElementById("sb-logout-btn");
    if (sbLogout) {
      sbLogout.addEventListener("click", function () {
        global.JanNidhiApi.clearStoredAuth();
        global.JanNidhiToast.show("Signed out", "Your session has been cleared.", "info");
      });
    }

    refreshIcons(sidebar);
  }

  function renderHeader(currentPath) {
    var header = document.getElementById("site-header");
    if (!header) return;
    var user = global.JanNidhiApi.getStoredUser();
    var hasToken = !!global.JanNidhiApi.getStoredToken();
    var resolved = global.JanNidhiTheme.getResolved();
    var mode = global.JanNidhiTheme.getMode();
    var themeIcon = resolved === "dark" ? "moon" : "sun";
    var themeLabel = mode === "system" ? "System" : resolved === "dark" ? "Dark" : "Light";

    header.innerHTML =
      '<div class="topbar-left">' +
        '<button type="button" id="mobile-sidebar-btn" class="icon-btn mobile-only-btn" aria-label="Open navigation">' +
          '<i data-lucide="menu" style="width:18px;height:18px;"></i>' +
        '</button>' +
        '<div class="topbar-breadcrumb">' +
          '<span class="text-muted" style="font-weight:500;">JAN NIDHI</span>' +
          '<span class="text-muted">/</span>' +
          '<span>' + esc(getRouteTitle(currentPath)) + '</span>' +
        '</div>' +
      '</div>' +
      '<div class="topbar-actions">' +
        '<form id="topbar-search-form" class="topbar-search">' +
          '<span class="search-icon"><i data-lucide="search" style="width:14px;height:14px;"></i></span>' +
          '<input id="topbar-search-input" class="input" placeholder="Quick search projects..." />' +
        '</form>' +
        '<div class="dropdown" id="theme-dropdown">' +
          '<button type="button" class="btn btn-outline btn-sm" id="theme-toggle-btn" aria-label="Change color theme">' +
            '<i data-lucide="' + themeIcon + '" style="width:14px;height:14px;"></i>' +
            '<span>' + esc(themeLabel) + '</span>' +
            '<i data-lucide="chevron-down" style="width:12px;height:12px;"></i>' +
          '</button>' +
          '<div class="dropdown-menu">' +
            ["dark", "light", "system"].map(function (m) {
              return '<button type="button" class="dropdown-item ' + (mode === m ? "active" : "") + '" data-theme-mode="' + m + '">' +
                '<i data-lucide="' + (m === "dark" ? "moon" : m === "light" ? "sun" : "monitor") + '" style="width:14px;height:14px;"></i>' +
                '<span style="text-transform:capitalize;">' + m + "</span></button>";
            }).join("") +
          '</div>' +
        '</div>' +
        (hasToken && user
          ? '<div class="dropdown" id="account-dropdown">' +
              '<button type="button" class="btn btn-outline btn-sm" id="account-toggle-btn" aria-label="My Account">' +
                '<i data-lucide="user-circle-2" style="width:15px;height:15px;"></i>' +
                '<span>My Account</span>' +
                '<i data-lucide="chevron-down" style="width:12px;height:12px;"></i>' +
              '</button>' +
              '<div class="dropdown-menu" style="min-width:210px;">' +
                '<div style="padding:8px 12px;border-bottom:1px solid var(--border-color);">' +
                  '<div style="font-size:12.5px;font-weight:700;color:var(--text-heading);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(user.full_name) + '</div>' +
                  '<div style="font-size:11px;color:var(--text-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(user.email || "") + '</div>' +
                '</div>' +
                '<a href="#/profile" class="dropdown-item"><i data-lucide="user" style="width:14px;height:14px;"></i><span>My Profile &amp; Info</span></a>' +
                '<button type="button" class="dropdown-item" id="hdr-logout-btn" style="color:var(--text-danger);"><i data-lucide="log-out" style="width:14px;height:14px;"></i><span>Sign Out</span></button>' +
              '</div>' +
            '</div>'
          : '<a href="#/login" class="btn btn-primary btn-sm">Sign In</a>') +
      '</div>';

    var mobBtn = document.getElementById("mobile-sidebar-btn");
    if (mobBtn) {
      mobBtn.addEventListener("click", function () {
        var sb = document.getElementById("app-sidebar");
        var bd = document.getElementById("sidebar-backdrop");
        if (sb) sb.classList.add("open");
        if (bd) bd.classList.add("open");
      });
    }

    var searchForm = document.getElementById("topbar-search-form");
    if (searchForm) {
      searchForm.addEventListener("submit", function (e) {
        e.preventDefault();
        var q = document.getElementById("topbar-search-input").value.trim();
        global.location.hash = q ? "#/projects?search=" + encodeURIComponent(q) : "#/projects";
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

    var accDrop = document.getElementById("account-dropdown");
    var accBtn = document.getElementById("account-toggle-btn");
    if (accBtn && accDrop) {
      accBtn.addEventListener("click", function (e) {
        e.stopPropagation();
        accDrop.classList.toggle("open");
      });
    }

    var logoutBtn = document.getElementById("hdr-logout-btn");
    if (logoutBtn) {
      logoutBtn.addEventListener("click", function () {
        global.JanNidhiApi.clearStoredAuth();
        global.JanNidhiToast.show("Signed out", "Your session has been cleared.", "info");
      });
    }

    refreshIcons(header);
  }

  document.addEventListener("click", function () {
    document.querySelectorAll(".dropdown.open").forEach(function (d) { d.classList.remove("open"); });
  });

  function renderFooter() {
    var footer = document.getElementById("site-footer");
    if (!footer) return;
    footer.innerHTML =
      '<div class="workspace-footer-inner">' +
        '<span>&copy; ' + new Date().getFullYear() + ' JAN NIDHI Public Transparency Platform</span>' +
        '<div class="flex-row" style="gap:16px;">' +
          '<a href="#/privacy">Privacy Policy</a>' +
          '<a href="#/terms">Terms &amp; Conditions</a>' +
          '<a href="#/data-sources">Data Sources</a>' +
        '</div>' +
      '</div>';
  }

  function renderFloatingAssistant() {
    var root = document.getElementById("floating-ai-root");
    if (!root) return;
    root.innerHTML =
      '<button type="button" class="ai-fab" id="ai-fab-btn">' +
        '<i data-lucide="bot" style="width:17px;height:17px;"></i>' +
        '<span>JAN NIDHI AI</span>' +
      '</button>' +
      '<div class="ai-drawer" id="ai-drawer" style="display:none;">' +
        '<div style="background:var(--blue-600);color:#fff;padding:13px 16px;display:flex;align-items:center;justify-content:space-between;">' +
          '<div>' +
            '<div style="font-size:13.5px;font-weight:700;">JAN NIDHI AI Copilot</div>' +
            '<div style="font-size:11px;color:#dbeafe;">English &amp; हिंदी · Verified Public Data</div>' +
          '</div>' +
          '<button type="button" id="ai-drawer-close" style="background:none;border:none;color:#fff;cursor:pointer;"><i data-lucide="x" style="width:17px;height:17px;"></i></button>' +
        '</div>' +
        '<div id="ai-drawer-msgs" style="flex:1;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:10px;min-height:220px;max-height:330px;font-size:13px;background:var(--bg-page);">' +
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
    var convId = null;
    var sessionToken = null;
    var defaultGreetingHtml =
      '<div class="alert alert-info" style="padding:10px 12px;font-size:12.5px;">Ask about state funds, project delays, schemes, or expenditure in English or Hindi.</div>';

    global.addEventListener("jannidhi:authchange", function () {
      convId = null;
      sessionToken = null;
      if (msgs) msgs.innerHTML = defaultGreetingHtml;
    });

    fab.addEventListener("click", function () {
      drawer.style.display = drawer.style.display === "none" ? "flex" : "none";
    });
    closeBtn.addEventListener("click", function () { drawer.style.display = "none"; });

    form.addEventListener("submit", async function (e) {
      e.preventDefault();
      var q = input.value.trim();
      if (!q) return;
      input.value = "";
      msgs.innerHTML += '<div style="align-self:flex-end;background:var(--blue-600);color:#fff;padding:8px 12px;border-radius:12px 12px 2px 12px;max-width:85%;">' + esc(q) + '</div>';
      var loadingId = "ai-load-" + Date.now();
      msgs.innerHTML += '<div id="' + loadingId + '" class="skeleton skeleton-line" style="width:70%;height:34px;"></div>';
      msgs.scrollTop = msgs.scrollHeight;
      try {
        var res = await global.JanNidhiApi.apiFetch("/chatbot/query", {
          method: "POST",
          body: JSON.stringify({
            message: q,
            language: "en",
            conversation_id: convId,
            session_token: sessionToken,
          }),
        });
        if (res.conversation_id) convId = res.conversation_id;
        if (res.session_token) sessionToken = res.session_token;
        var node = document.getElementById(loadingId);
        if (node) {
          node.outerHTML = '<div style="align-self:flex-start;background:var(--bg-surface);border:1px solid var(--border-color);padding:10px 13px;border-radius:12px 12px 12px 2px;max-width:92%;"><div class="chat-formatted">' + formatChatText(res.answer) + '</div></div>';
        }
      } catch (err) {
        var errNode = document.getElementById(loadingId);
        if (errNode) errNode.outerHTML = global.JanNidhiToast.alert(err.message, "danger");
        refreshIcons(msgs);
      }
      msgs.scrollTop = msgs.scrollHeight;
    });

    refreshIcons(root);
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
            '<div class="card-desc" style="font-weight:600;text-transform:uppercase;letter-spacing:0.05em;font-size:10.5px;">' + esc(opts.label) + "</div>" +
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

  function formatInlineMarkdown(escapedLine) {
    return escapedLine
      .replace(/`([^`]+)`/g, '<code class="mono" style="background:var(--bg-subtle);padding:1px 5px;border-radius:4px;font-size:0.9em;">$1</code>')
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/\*([^*]+)\*/g, '<em>$1</em>');
  }

  function formatChatText(rawText) {
    var lines = String(rawText || "").split(/\r?\n/);
    var html = [];
    var inList = false;

    for (var i = 0; i < lines.length; i++) {
      var trimmed = lines[i].trim();
      if (!trimmed) {
        if (inList) {
          html.push("</ul>");
          inList = false;
        }
        continue;
      }
      if (/^[-*•]\s+/.test(trimmed)) {
        if (!inList) {
          html.push('<ul class="chat-list">');
          inList = true;
        }
        var itemText = esc(trimmed.replace(/^[-*•]\s+/, ""));
        html.push("<li>" + formatInlineMarkdown(itemText) + "</li>");
      } else {
        if (inList) {
          html.push("</ul>");
          inList = false;
        }
        if (/^#{1,4}\s+/.test(trimmed)) {
          var headText = esc(trimmed.replace(/^#{1,4}\s+/, ""));
          html.push('<div class="chat-heading">' + formatInlineMarkdown(headText) + "</div>");
        } else {
          html.push('<p class="chat-p">' + formatInlineMarkdown(esc(trimmed)) + "</p>");
        }
      }
    }
    if (inList) html.push("</ul>");
    return html.join("");
  }

  function refreshIcons(container) {
    if (global.lucide && global.lucide.createIcons) {
      global.lucide.createIcons(container ? { nodes: [container] } : undefined);
    }
  }

  async function openDocumentModal(docId) {
    var existing = document.getElementById("doc-evidence-modal");
    if (existing) existing.remove();

    var overlay = document.createElement("div");
    overlay.id = "doc-evidence-modal";
    overlay.style.cssText = "position:fixed;inset:0;z-index:9999;background:rgba(15,23,42,0.65);backdrop-filter:blur(4px);display:flex;align-items:center;justify-content:center;padding:16px;";
    overlay.innerHTML =
      '<div class="card" style="width:100%;max-width:720px;max-height:88vh;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 20px 50px rgba(0,0,0,0.35);">' +
        '<div class="card-header flex-between" style="border-bottom:1px solid var(--border-color);">' +
          '<div class="flex-row" style="gap:8px;"><i data-lucide="file-check-2" style="width:18px;height:18px;color:var(--text-accent);"></i><h3 class="card-title" style="margin:0;">Official Evidence Dossier</h3></div>' +
          '<button type="button" id="doc-modal-close" class="btn btn-sm btn-outline" aria-label="Close">&times;</button>' +
        '</div>' +
        '<div id="doc-modal-body" class="card-body stack" style="overflow-y:auto;padding:20px;">' +
          '<p class="text-secondary" style="margin:0;">Loading document evidence...</p>' +
        '</div>' +
      '</div>';
    document.body.appendChild(overlay);
    refreshIcons(overlay);

    function closeModal() {
      overlay.remove();
      document.removeEventListener("keydown", onKey);
    }
    function onKey(e) { if (e.key === "Escape") closeModal(); }
    document.addEventListener("keydown", onKey);
    overlay.addEventListener("click", function (e) { if (e.target === overlay) closeModal(); });
    document.getElementById("doc-modal-close").addEventListener("click", closeModal);

    var bodyEl = document.getElementById("doc-modal-body");
    try {
      var cfg = global.JanNidhiConfig;
      var doc = await global.JanNidhiApi.apiFetch("/documents/" + encodeURIComponent(docId));
      var viewUrl = cfg.getApiBaseUrl() + "/documents/" + encodeURIComponent(docId) + "/view";
      var docTypeLabel = cfg.formatStatusLabel(doc.document_type || "report");
      var verLabel = cfg.formatStatusLabel(doc.verification_status || "unverified");
      var extUrl = doc.source_url || doc.file_url;
      var isPlaceholderPdf = !extUrl || /\/documents\/JN-[A-Z0-9-]+\.pdf$/i.test(extUrl);

      bodyEl.innerHTML =
        '<div class="flex-row" style="gap:8px;flex-wrap:wrap;">' +
          badge(docTypeLabel, "navy") +
          badge(verLabel, cfg.statusVariant(doc.verification_status || "verified")) +
        '</div>' +
        '<h2 style="margin:0;font-size:19px;line-height:1.35;">' + esc(doc.title || "Official Document") + '</h2>' +
        '<div class="meta-grid">' +
          '<div class="meta-item"><div class="meta-label">Project</div><div class="meta-value">' + esc(doc.project_name ? (doc.project_code ? doc.project_code + " · " : "") + doc.project_name : "General Record") + '</div></div>' +
          '<div class="meta-item"><div class="meta-label">Source Portal</div><div class="meta-value">' + esc(doc.source_name || "Official Portal") + '</div></div>' +
          '<div class="meta-item"><div class="meta-label">Published Date</div><div class="meta-value">' + esc(doc.published_date ? cfg.formatDate(doc.published_date) : "—") + '</div></div>' +
        '</div>' +
        '<div>' +
          '<div class="field-label" style="margin-bottom:6px;">Extracted Evidence &amp; Summary</div>' +
          '<div style="padding:14px 16px;border-radius:8px;background:var(--bg-subtle);border:1px solid var(--border-color);line-height:1.6;white-space:pre-wrap;">' +
            esc(doc.extracted_text || "No extracted text available for this document.") +
          '</div>' +
        '</div>' +
        '<div class="flex-row" style="gap:10px;flex-wrap:wrap;margin-top:4px;">' +
          '<a href="' + esc(viewUrl) + '" target="_blank" rel="noopener" class="btn btn-sm btn-primary"><i data-lucide="printer" style="width:14px;height:14px;"></i> Open Printable Dossier</a>' +
          (!isPlaceholderPdf
            ? '<a href="' + esc(extUrl) + '" target="_blank" rel="noopener" class="btn btn-sm btn-outline"><i data-lucide="external-link" style="width:14px;height:14px;"></i> External Source URL</a>'
            : '<span class="text-xs text-muted">Archived in local JAN NIDHI database</span>') +
        '</div>';
      refreshIcons(bodyEl);
    } catch (err) {
      bodyEl.innerHTML = global.JanNidhiToast.alert(err.message || "Failed to load document evidence.", "danger");
      refreshIcons(bodyEl);
    }
  }

  global.JanNidhiUI = {
    BRAND_SVG: BRAND_SVG,
    renderSidebar: renderSidebar,
    renderHeader: renderHeader,
    renderFooter: renderFooter,
    renderFloatingAssistant: renderFloatingAssistant,
    pageHeader: pageHeader,
    badge: badge,
    kpiCard: kpiCard,
    progressBar: progressBar,
    emptyState: emptyState,
    toolbar: toolbar,
    formatChatText: formatChatText,
    skeletonKpis: skeletonKpis,
    skeletonTable: skeletonTable,
    refreshIcons: refreshIcons,
    openDocumentModal: openDocumentModal,
  };
})(window);
