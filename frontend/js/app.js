(function (global) {
  "use strict";

  var ui = global.JanNidhiUI;
  var pub = global.JanNidhiPagesPublic;
  var dataPages = global.JanNidhiPagesData;
  var authAdmin = global.JanNidhiPagesAuthAdmin;

  function parseHash() {
    var raw = global.location.hash || "#/";
    var stripped = raw.replace(/^#/, "");
    if (!stripped.startsWith("/")) stripped = "/" + stripped;
    var parts = stripped.split("?");
    return { path: parts[0], query: parts[1] || "" };
  }

  function route() {
    var parsed = parseHash();
    var path = parsed.path;
    var query = parsed.query;
    var root = document.getElementById("app-root");
    if (!root) return;

    var isAuthRoute = path === "/login" || path === "/signup";
    document.body.classList.toggle("is-auth-page", isAuthRoute);
    document.body.classList.toggle("admin-mode", path === "/admin");

    if (!isAuthRoute) {
      ui.renderSidebar(path);
      ui.renderHeader(path);
      ui.renderFooter();
    }
    global.scrollTo({ top: 0, behavior: "instant" });

    if (path === "/" || path === "") return pub.home(root);
    if (path === "/dashboard") return pub.dashboard(root);
    if (path === "/analytics") return pub.analytics(root);
    if (path === "/map") return pub.map(root);
    if (path === "/assistant") return pub.assistant(root);
    if (path === "/about") return pub.about(root);

    if (path === "/states") return dataPages.states(root);
    if (path.indexOf("/states/") === 0) return dataPages.stateDetail(root, decodeURIComponent(path.slice(8)));
    if (path === "/departments") return dataPages.departments(root);
    if (path === "/schemes") return dataPages.schemes(root);
    if (path.indexOf("/schemes/") === 0) return dataPages.schemeDetail(root, decodeURIComponent(path.slice(9)));
    if (path === "/projects") return dataPages.projects(root, query);
    if (path.indexOf("/projects/") === 0) return dataPages.projectDetail(root, decodeURIComponent(path.slice(10)));
    if (path === "/fund-tracker") return dataPages.fundTracker(root);
    if (path === "/expenditure-tracker") return dataPages.expenditure(root);
    if (path === "/contractors") return dataPages.contractors(root);
    if (path === "/progress") return dataPages.progress(root);
    if (path === "/documents") return dataPages.documents(root);
    if (path === "/data-sources") return dataPages.sources(root);
    if (path === "/data-coverage") return dataPages.coverage(root);
    if (path === "/feedback") return dataPages.feedback(root);

    if (path === "/login") return authAdmin.login(root);
    if (path === "/signup") return authAdmin.signup(root);
    if (path === "/set-password") return authAdmin.setPassword(root);

    var tok = global.JanNidhiApi.getStoredToken();
    var usr = global.JanNidhiApi.getStoredUser();
    if (tok && usr && usr.must_change_password) {
      global.location.hash = "#/set-password";
      return authAdmin.setPassword(root);
    }

    if (path === "/profile") return authAdmin.profile(root);
    if (path === "/admin") {
      var token = global.JanNidhiApi.getStoredToken();
      var currentUser = global.JanNidhiApi.getStoredUser();
      if (!token || !currentUser || currentUser.role === "public_citizen") {
        root.innerHTML = "";
        if (!token) {
          global.location.hash = "#/login";
          return;
        }
      }
      return authAdmin.admin(root);
    }
    if (path === "/privacy") return authAdmin.privacy(root);
    if (path === "/terms") return authAdmin.terms(root);

    return pub.home(root);
  }

  async function pollLiveHealth() {
    var pill = document.getElementById("live-sync-pill");
    if (!pill) return;
    try {
      var h = await global.JanNidhiApi.apiFetch("/health");
      var label = h && h.status === "ok" ? "Live Sync" : "Degraded";
      pill.innerHTML = '<span class="live-dot"></span><span>' + label + "</span>";
    } catch (e) {
      pill.innerHTML = '<span class="live-dot" style="background:#f59e0b;"></span><span>Offline</span>';
    }
  }

  global.addEventListener("hashchange", route);
  global.addEventListener("jannidhi:themechange", function () {
    var p = parseHash().path;
    ui.renderHeader(p);
    if (p === "/" || p === "" || p === "/dashboard") {
      route();
    }
  });
  global.addEventListener("jannidhi:authchange", function () {
    var p = parseHash().path;
    ui.renderFloatingAssistant();
    if (!global.JanNidhiApi.getStoredToken() && p === "/admin") {
      var root = document.getElementById("app-root");
      if (root) root.innerHTML = "";
      global.location.hash = "#/login";
      return;
    }
    if (p !== "/login" && p !== "/signup") {
      route();
    }
  });

  document.addEventListener("DOMContentLoaded", function () {
    ui.renderFloatingAssistant();
    route();
    pollLiveHealth();
    setInterval(pollLiveHealth, 30000);
  });
})(window);
