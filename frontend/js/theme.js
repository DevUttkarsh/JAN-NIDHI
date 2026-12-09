(function (global) {
  "use strict";

  var STORAGE_KEY = "jan_nidhi_theme_v2";
  var currentMode = "dark";

  function getResolvedTheme(mode) {
    var prefersDark = global.matchMedia && global.matchMedia("(prefers-color-scheme: dark)").matches;
    return mode === "dark" || (mode === "system" && prefersDark) ? "dark" : "light";
  }

  function applyTheme(mode) {
    currentMode = mode;
    var resolved = getResolvedTheme(mode);
    document.documentElement.classList.toggle("dark", resolved === "dark");
    try {
      localStorage.setItem(STORAGE_KEY, mode);
    } catch (e) {}
    global.dispatchEvent(
      new CustomEvent("jannidhi:themechange", { detail: { mode: mode, resolved: resolved } })
    );
  }

  function initTheme() {
    var saved = "dark";
    try {
      saved = localStorage.getItem(STORAGE_KEY) || "dark";
    } catch (e) {}
    if (["light", "dark", "system"].indexOf(saved) === -1) saved = "dark";
    applyTheme(saved);

    if (global.matchMedia) {
      var mq = global.matchMedia("(prefers-color-scheme: dark)");
      var onChange = function () {
        if (currentMode === "system") applyTheme("system");
      };
      if (mq.addEventListener) mq.addEventListener("change", onChange);
    }
  }

  function toggleTheme() {
    var resolved = getResolvedTheme(currentMode);
    applyTheme(resolved === "dark" ? "light" : "dark");
  }

  global.JanNidhiTheme = {
    init: initTheme,
    setMode: applyTheme,
    toggle: toggleTheme,
    getMode: function () { return currentMode; },
    getResolved: function () { return getResolvedTheme(currentMode); },
  };

  initTheme();
})(window);
