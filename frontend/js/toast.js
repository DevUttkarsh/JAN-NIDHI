(function (global) {
  "use strict";

  var ICONS = {
    success: "check-circle-2",
    warning: "alert-triangle",
    danger: "x-circle",
    info: "info",
  };

  function showToast(title, message, type) {
    var container = document.getElementById("toast-container");
    if (!container) return;
    var kind = ICONS[type] ? type : "info";
    var esc = global.JanNidhiConfig.escapeHtml;

    var el = document.createElement("div");
    el.className = "toast toast--" + kind;
    el.setAttribute("role", "status");
    el.innerHTML =
      '<div style="flex-shrink:0;margin-top:2px;"><i data-lucide="' + ICONS[kind] + '" style="width:18px;height:18px;"></i></div>' +
      '<div style="flex:1;min-width:0;">' +
        '<div style="font-size:13px;font-weight:700;">' + esc(title) + "</div>" +
        (message ? '<div style="font-size:12px;color:var(--text-secondary);margin-top:2px;">' + esc(message) + "</div>" : "") +
      "</div>" +
      '<button type="button" aria-label="Close notification" style="background:none;border:none;color:var(--text-muted);cursor:pointer;padding:2px;">' +
        '<i data-lucide="x" style="width:15px;height:15px;"></i>' +
      "</button>" +
      '<div class="toast-bar"></div>';

    var remove = function () {
      if (el.parentNode) el.parentNode.removeChild(el);
    };
    el.querySelector("button").addEventListener("click", remove);
    container.appendChild(el);

    if (global.lucide && global.lucide.createIcons) {
      global.lucide.createIcons({ nodes: [el] });
    }
    setTimeout(remove, 4500);
  }

  function renderAlert(message, type, title) {
    var kind = ICONS[type] ? type : "info";
    var esc = global.JanNidhiConfig.escapeHtml;
    return (
      '<div class="alert alert-' + kind + '" role="alert">' +
        '<i data-lucide="' + ICONS[kind] + '" style="width:18px;height:18px;flex-shrink:0;margin-top:2px;"></i>' +
        '<div style="flex:1;">' +
          (title ? '<strong style="display:block;margin-bottom:2px;">' + esc(title) + "</strong>" : "") +
          "<span>" + esc(message) + "</span>" +
        "</div>" +
      "</div>"
    );
  }

  global.JanNidhiToast = {
    show: showToast,
    alert: renderAlert,
  };
})(window);
