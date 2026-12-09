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

    ui.renderHeader(path);
    var floatingAi = document.getElementById("floating-ai-root");
    if (floatingAi) {
      var isAuthRoute = path === "/login" || path === "/signup" || path === "/admin/login";
      floatingAi.classList.toggle("is-hidden", isAuthRoute);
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
    if (path === "/admin/login") return authAdmin.adminLogin(root);
    if (path === "/admin") return authAdmin.admin(root);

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
    route();
  });
  global.addEventListener("jannidhi:authchange", function () {
    ui.renderHeader(parseHash().path);
  });

  document.addEventListener("DOMContentLoaded", function () {
    ui.renderFooter();
    ui.renderFloatingAssistant();
    route();
    pollLiveHealth();
    setInterval(pollLiveHealth, 30000);
  });
})(window);
