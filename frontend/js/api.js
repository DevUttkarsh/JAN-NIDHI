(function (global) {
  "use strict";

  var TOKEN_KEY = "jan_nidhi_access_token";
  var REFRESH_KEY = "jan_nidhi_refresh_token";
  var USER_KEY = "jan_nidhi_user";

  function getStoredToken() {
    try {
      return localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY);
    } catch (e) {
      return null;
    }
  }

  function getStoredUser() {
    try {
      var raw = localStorage.getItem(USER_KEY) || sessionStorage.getItem(USER_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (e) {
      return null;
    }
  }

  function setStoredAuth(payload, remember) {
    try {
      var primary = remember === false ? sessionStorage : localStorage;
      var secondary = remember === false ? localStorage : sessionStorage;
      secondary.removeItem(TOKEN_KEY);
      secondary.removeItem(REFRESH_KEY);
      secondary.removeItem(USER_KEY);

      primary.setItem(TOKEN_KEY, payload.access_token);
      primary.setItem(REFRESH_KEY, payload.refresh_token);
      primary.setItem(
        USER_KEY,
        JSON.stringify({
          role: payload.role,
          email: payload.email || null,
          full_name: payload.full_name,
          must_change_password: !!payload.must_change_password,
        })
      );
      global.dispatchEvent(new CustomEvent("jannidhi:authchange"));
    } catch (e) {}
  }

  function clearStoredAuth() {
    try {
      var tok = getStoredToken();
      var refTok = localStorage.getItem(REFRESH_KEY) || sessionStorage.getItem(REFRESH_KEY);
      if (tok) {
        var base = global.JanNidhiConfig.getApiBaseUrl();
        fetch(base + "/auth/logout", {
          method: "POST",
          headers: { "Content-Type": "application/json", Authorization: "Bearer " + tok },
          body: JSON.stringify({ refresh_token: refTok || null }),
        }).catch(function () {});
      }
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem(REFRESH_KEY);
      localStorage.removeItem(USER_KEY);
      sessionStorage.removeItem(TOKEN_KEY);
      sessionStorage.removeItem(REFRESH_KEY);
      sessionStorage.removeItem(USER_KEY);
      global.dispatchEvent(new CustomEvent("jannidhi:authchange"));
    } catch (e) {}
  }

  function formatErrorDetail(detail, fallback) {
    if (typeof detail === "string" && detail.trim()) return detail;
    if (Array.isArray(detail) && detail.length > 0) {
      var msgs = detail
        .map(function (item) {
          if (typeof item === "string") return item;
          if (item && typeof item === "object" && "msg" in item) return String(item.msg);
          return "";
        })
        .filter(Boolean);
      if (msgs.length > 0) return msgs.join("; ");
    }
    return fallback;
  }

  async function apiFetch(path, options) {
    var opts = options || {};
    var base = global.JanNidhiConfig.getApiBaseUrl();
    var token = getStoredToken();
    var headers = new Headers(opts.headers || {});
    if (!headers.has("Content-Type") && !(opts.body instanceof FormData)) {
      headers.set("Content-Type", "application/json");
    }
    if (token && !headers.has("Authorization")) {
      headers.set("Authorization", "Bearer " + token);
    }

    var res;
    try {
      res = await fetch(base + path, Object.assign({}, opts, { headers: headers, cache: "no-store" }));
    } catch (err) {
      throw new Error("Unable to reach JAN NIDHI service. Please try again shortly.");
    }

    if (!res.ok) {
      var detail = "Request failed (" + res.status + ")";
      try {
        var errBody = await res.json();
        detail = formatErrorDetail(errBody && errBody.detail, detail);
      } catch (e) {}
      throw new Error(detail);
    }

    if (res.status === 204) return null;
    return res.json();
  }

  global.JanNidhiApi = {
    apiFetch: apiFetch,
    getStoredToken: getStoredToken,
    getStoredUser: getStoredUser,
    setStoredAuth: setStoredAuth,
    clearStoredAuth: clearStoredAuth,
  };
})(window);
