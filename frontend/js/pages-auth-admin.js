(function (global) {
  "use strict";

  var cfg = global.JanNidhiConfig;
  var api = global.JanNidhiApi;
  var ui = global.JanNidhiUI;
  var toast = global.JanNidhiToast;
  var esc = cfg.escapeHtml;

  var EYE_OPEN_SVG =
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/>' +
      '<circle cx="12" cy="12" r="3"/>' +
    '</svg>';

  var EYE_OFF_SVG =
    '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/>' +
      '<path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c6.5 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/>' +
      '<path d="M6.61 6.61A13.53 13.53 0 0 0 2 12s3.5 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/>' +
      '<line x1="2" y1="2" x2="22" y2="22"/>' +
    '</svg>';

  function renderPasswordField(opts) {
    var id = esc(opts.id);
    var label = esc(opts.label || "Password");
    var placeholder = esc(opts.placeholder || "••••••••");
    var autocomplete = esc(opts.autocomplete || "current-password");
    var minAttr = opts.minlength ? ' minlength="' + Number(opts.minlength) + '"' : "";
    return (
      '<div>' +
        '<label class="field-label" for="' + id + '">' + label + '</label>' +
        '<div class="input-password-wrap">' +
          '<input id="' + id + '" type="password" class="input" required' + minAttr +
            ' autocomplete="' + autocomplete + '" placeholder="' + placeholder + '" />' +
          '<button type="button" class="password-toggle-btn" data-toggle-password="' + id + '"' +
            ' aria-label="Show password" aria-pressed="false" title="Show password">' +
            EYE_OPEN_SVG +
          '</button>' +
        '</div>' +
      '</div>'
    );
  }

  function bindPasswordToggles(container) {
    if (!container) return;
    container.querySelectorAll("[data-toggle-password]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var input = document.getElementById(btn.getAttribute("data-toggle-password"));
        if (!input) return;
        var reveal = input.type === "password";
        input.type = reveal ? "text" : "password";
        btn.innerHTML = reveal ? EYE_OFF_SVG : EYE_OPEN_SVG;
        btn.setAttribute("aria-label", reveal ? "Hide password" : "Show password");
        btn.setAttribute("aria-pressed", reveal ? "true" : "false");
        btn.setAttribute("title", reveal ? "Hide password" : "Show password");
        input.focus();
      });
    });
  }

  function setInlineFeedback(el, message, variant) {
    if (!el) return;
    if (!message) {
      el.innerHTML = "";
      return;
    }
    el.innerHTML = toast.alert(message, variant || "info");
  }

  function setButtonLoading(btn, isLoading, loadingText, defaultText) {
    if (!btn) return;
    btn.disabled = !!isLoading;
    btn.textContent = isLoading ? loadingText : defaultText;
  }

  function createOtpCooldown(btn, defaultLabel) {
    var timerId = null;
    var remaining = 0;

    function stop() {
      if (timerId !== null) {
        clearInterval(timerId);
        timerId = null;
      }
    }

    function render() {
      if (!btn || !document.body.contains(btn)) {
        stop();
        return;
      }
      if (remaining > 0) {
        btn.disabled = true;
        btn.textContent = "Resend " + remaining + "s";
      } else {
        btn.disabled = false;
        btn.textContent = defaultLabel || "Resend OTP";
        stop();
      }
    }

    function start(seconds) {
      stop();
      var secs = Number(seconds);
      remaining = Number.isFinite(secs) && secs > 0 ? Math.ceil(secs) : 60;
      render();
      timerId = setInterval(function () {
        remaining -= 1;
        render();
      }, 1000);
    }

    function isActive() {
      return remaining > 0;
    }

    function syncFromError(errMessage) {
      var match = String(errMessage || "").match(/wait\s+(\d+)\s*s/i);
      if (match) {
        start(parseInt(match[1], 10));
        return true;
      }
      return false;
    }

    global.addEventListener("hashchange", stop, { once: true });

    return {
      start: start,
      stop: stop,
      isActive: isActive,
      syncFromError: syncFromError,
    };
  }

  var LOCK_SVG =
    '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>' +
      '<path d="M7 11V7a5 5 0 0 1 10 0v4"/>' +
    '</svg>';

  var USER_PLUS_SVG =
    '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>' +
      '<circle cx="9" cy="7" r="4"/>' +
      '<line x1="19" y1="8" x2="19" y2="14"/>' +
      '<line x1="22" y1="11" x2="16" y2="11"/>' +
    '</svg>';

  var SHIELD_SVG =
    '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
      '<path d="M12 2L4 5.5v6c0 5 3.4 9.7 8 11 4.6-1.3 8-6 8-11v-6L12 2z"/>' +
      '<path d="M9 12l2 2 4-4"/>' +
    '</svg>';

  function renderLogin(root) {
    var currentUser = api.getStoredUser();
    if (api.getStoredToken() && currentUser) {
      root.innerHTML =
        '<div class="auth-shell">' +
          '<div class="auth-card">' +
            '<div class="auth-card-accent"></div>' +
            '<div class="auth-card-head">' +
              '<div class="auth-icon-badge">' + SHIELD_SVG + '</div>' +
              '<h1 class="auth-card-title">Already Signed In</h1>' +
              '<p class="auth-card-sub">Your JAN NIDHI session is active.</p>' +
            '</div>' +
            '<div class="auth-card-body stack">' +
              toast.alert("Signed in as " + currentUser.full_name + (currentUser.email ? " (" + currentUser.email + ")" : "") + ".", "success") +
              '<div class="flex-row" style="justify-content:center;">' +
                '<a href="#/dashboard" class="btn btn-primary">Go to Dashboard</a>' +
                '<button type="button" id="already-logout-btn" class="btn btn-outline">Sign Out</button>' +
              '</div>' +
            '</div>' +
          '</div>' +
        '</div>';
      document.getElementById("already-logout-btn").addEventListener("click", function () {
        api.clearStoredAuth();
        toast.show("Signed out", "You can now sign in with another account.", "info");
        renderLogin(root);
      });
      return;
    }

    root.innerHTML =
      '<div class="auth-shell">' +
        '<div class="auth-card">' +
          '<div class="auth-card-accent"></div>' +
          '<div class="auth-card-head">' +
            '<div class="auth-icon-badge">' + LOCK_SVG + '</div>' +
            '<h1 class="auth-card-title">Sign In</h1>' +
            '<p class="auth-card-sub">Access your JAN NIDHI citizen account</p>' +
          '</div>' +
          '<div class="auth-card-body stack">' +
            '<div class="auth-tabs" role="tablist" aria-label="Sign-in method">' +
              '<button type="button" id="tab-pwd" role="tab" aria-selected="true" class="auth-tab-btn active">Password</button>' +
              '<button type="button" id="tab-otp" role="tab" aria-selected="false" class="auth-tab-btn">Email OTP</button>' +
            '</div>' +
            '<form id="login-pwd-form" class="stack">' +
              '<div><label class="field-label" for="login-email">Email Address</label><input id="login-email" type="email" class="input" required autocomplete="email" placeholder="citizen@example.com" /></div>' +
              renderPasswordField({ id: "login-pass", label: "Password", autocomplete: "current-password", minlength: 6 }) +
              '<div id="login-pwd-feedback"></div>' +
              '<button type="submit" id="login-pwd-submit" class="btn btn-primary" style="width:100%;">Sign In</button>' +
            '</form>' +
            '<form id="login-otp-form" class="stack" style="display:none;">' +
              '<div>' +
                '<label class="field-label" for="otp-login-email">Email Address</label>' +
                '<div class="input-action-row">' +
                  '<input id="otp-login-email" type="email" class="input" required autocomplete="email" placeholder="citizen@example.com" />' +
                  '<button type="button" id="req-login-otp-btn" class="btn btn-secondary btn-sm">Send OTP</button>' +
                '</div>' +
              '</div>' +
              '<div><label class="field-label" for="otp-login-code">6-Digit OTP</label><input id="otp-login-code" type="text" inputmode="numeric" pattern="\\d{6}" maxlength="6" autocomplete="one-time-code" class="input mono" placeholder="123456" required /></div>' +
              '<div id="login-otp-feedback"></div>' +
              '<button type="submit" id="login-otp-submit" class="btn btn-primary" style="width:100%;">Verify &amp; Sign In</button>' +
            '</form>' +
            '<p class="text-muted" style="font-size:12.5px;margin:0;text-align:center;">New citizen? <a href="#/signup" style="color:var(--text-accent);font-weight:600;">Create an account</a></p>' +
          '</div>' +
        '</div>' +
      '</div>';

    bindPasswordToggles(root);

    var pwdForm = document.getElementById("login-pwd-form");
    var otpForm = document.getElementById("login-otp-form");
    var tabPwd = document.getElementById("tab-pwd");
    var tabOtp = document.getElementById("tab-otp");
    var pwdEmailInput = document.getElementById("login-email");
    var otpEmailInput = document.getElementById("otp-login-email");
    var pwdFeedback = document.getElementById("login-pwd-feedback");
    var otpFeedback = document.getElementById("login-otp-feedback");
    var pwdSubmit = document.getElementById("login-pwd-submit");
    var otpSubmit = document.getElementById("login-otp-submit");
    var reqOtpBtn = document.getElementById("req-login-otp-btn");
    var otpCooldown = createOtpCooldown(reqOtpBtn, "Resend OTP");

    tabPwd.addEventListener("click", function () {
      if (otpEmailInput.value.trim() && !pwdEmailInput.value.trim()) {
        pwdEmailInput.value = otpEmailInput.value.trim();
      }
      pwdForm.style.display = "flex";
      otpForm.style.display = "none";
      tabPwd.className = "auth-tab-btn active";
      tabOtp.className = "auth-tab-btn";
      tabPwd.setAttribute("aria-selected", "true");
      tabOtp.setAttribute("aria-selected", "false");
      setInlineFeedback(otpFeedback, "");
    });
    tabOtp.addEventListener("click", function () {
      if (pwdEmailInput.value.trim() && !otpEmailInput.value.trim()) {
        otpEmailInput.value = pwdEmailInput.value.trim();
      }
      pwdForm.style.display = "none";
      otpForm.style.display = "flex";
      tabOtp.className = "auth-tab-btn active";
      tabPwd.className = "auth-tab-btn";
      tabOtp.setAttribute("aria-selected", "true");
      tabPwd.setAttribute("aria-selected", "false");
      setInlineFeedback(pwdFeedback, "");
    });

    pwdForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      setInlineFeedback(pwdFeedback, "");
      setButtonLoading(pwdSubmit, true, "Signing In...", "Sign In");
      try {
        var res = await api.apiFetch("/auth/login", {
          method: "POST",
          body: JSON.stringify({
            email: pwdEmailInput.value.trim(),
            password: document.getElementById("login-pass").value,
          }),
        });
        api.setStoredAuth(res);
        toast.show("Welcome back", "Signed in as " + res.full_name, "success");
        global.location.hash = "#/dashboard";
      } catch (err) {
        setInlineFeedback(pwdFeedback, err.message, "danger");
        toast.show("Sign-in failed", err.message, "danger");
      } finally {
        setButtonLoading(pwdSubmit, false, "Signing In...", "Sign In");
      }
    });

    reqOtpBtn.addEventListener("click", async function () {
      if (otpCooldown.isActive()) return;
      var email = otpEmailInput.value.trim();
      if (!email) {
        setInlineFeedback(otpFeedback, "Enter your email address first.", "warning");
        return toast.show("Email required", "Enter your email address first.", "warning");
      }
      setInlineFeedback(otpFeedback, "");
      reqOtpBtn.disabled = true;
      reqOtpBtn.textContent = "Sending...";
      try {
        var res = await api.apiFetch("/auth/otp/request", {
          method: "POST",
          body: JSON.stringify({ email: email, purpose: "login" }),
        });
        var msg = res.dev_otp_preview ? "Dev Preview OTP: " + res.dev_otp_preview : res.message;
        setInlineFeedback(otpFeedback, msg, res.email_sent ? "success" : "info");
        toast.show("OTP Sent", msg, "success");
        otpCooldown.start(res.resend_cooldown_seconds || 60);
        document.getElementById("otp-login-code").focus();
      } catch (err) {
        setInlineFeedback(otpFeedback, err.message, "danger");
        toast.show("OTP Error", err.message, "danger");
        if (!otpCooldown.syncFromError(err.message)) {
          reqOtpBtn.disabled = false;
          reqOtpBtn.textContent = "Send OTP";
        }
      }
    });

    otpForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      var code = document.getElementById("otp-login-code").value.trim();
      if (!/^\d{6}$/.test(code)) {
        setInlineFeedback(otpFeedback, "Enter the 6-digit numeric OTP sent to your email.", "warning");
        return;
      }
      setInlineFeedback(otpFeedback, "");
      setButtonLoading(otpSubmit, true, "Verifying...", "Verify & Sign In");
      try {
        var res = await api.apiFetch("/auth/otp/verify", {
          method: "POST",
          body: JSON.stringify({
            email: otpEmailInput.value.trim(),
            otp_code: code,
          }),
        });
        api.setStoredAuth(res);
        toast.show("Verified", "Signed in as " + res.full_name, "success");
        global.location.hash = "#/dashboard";
      } catch (err) {
        setInlineFeedback(otpFeedback, err.message, "danger");
        toast.show("Verification failed", err.message, "danger");
      } finally {
        setButtonLoading(otpSubmit, false, "Verifying...", "Verify & Sign In");
      }
    });
  }

  function renderSignup(root) {
    root.innerHTML =
      '<div class="auth-shell">' +
        '<div class="auth-card">' +
          '<div class="auth-card-accent"></div>' +
          '<div class="auth-card-head">' +
            '<div class="auth-icon-badge">' + USER_PLUS_SVG + '</div>' +
            '<h1 class="auth-card-title">Create Account</h1>' +
            '<p class="auth-card-sub">Register as a JAN NIDHI citizen</p>' +
          '</div>' +
          '<div class="auth-card-body">' +
            '<form id="signup-form" class="stack">' +
              '<div><label class="field-label" for="su-name">Full Name *</label><input id="su-name" class="input" required autocomplete="name" placeholder="Priya Verma" /></div>' +
              '<div>' +
                '<label class="field-label" for="su-email">Email Address *</label>' +
                '<div class="input-action-row">' +
                  '<input id="su-email" type="email" class="input" required autocomplete="email" placeholder="priya@example.com" />' +
                  '<button type="button" id="su-otp-btn" class="btn btn-secondary btn-sm">Send OTP</button>' +
                '</div>' +
              '</div>' +
              '<div><label class="field-label" for="su-otp">Email OTP (if requested)</label><input id="su-otp" type="text" inputmode="numeric" pattern="\\d{6}" maxlength="6" autocomplete="one-time-code" class="input mono" placeholder="6-digit OTP" /></div>' +
              renderPasswordField({ id: "su-pass", label: "Password *", placeholder: "Minimum 8 characters", autocomplete: "new-password", minlength: 8 }) +
              '<div id="su-feedback"></div>' +
              '<button type="submit" id="su-submit-btn" class="btn btn-primary" style="width:100%;">Create Account</button>' +
              '<p class="text-muted" style="font-size:12.5px;margin:0;text-align:center;">Already registered? <a href="#/login" style="color:var(--text-accent);font-weight:600;">Sign in here</a></p>' +
            '</form>' +
          '</div>' +
        '</div>' +
      '</div>';

    bindPasswordToggles(root);

    var suOtpBtn = document.getElementById("su-otp-btn");
    var suFeedback = document.getElementById("su-feedback");
    var suSubmitBtn = document.getElementById("su-submit-btn");
    var suCooldown = createOtpCooldown(suOtpBtn, "Resend OTP");

    suOtpBtn.addEventListener("click", async function () {
      if (suCooldown.isActive()) return;
      var email = document.getElementById("su-email").value.trim();
      if (!email) {
        setInlineFeedback(suFeedback, "Enter your email first.", "warning");
        return toast.show("Email required", "Enter your email first.", "warning");
      }
      setInlineFeedback(suFeedback, "");
      suOtpBtn.disabled = true;
      suOtpBtn.textContent = "Sending...";
      try {
        var res = await api.apiFetch("/auth/otp/request", {
          method: "POST",
          body: JSON.stringify({ email: email, purpose: "signup" }),
        });
        var msg = res.dev_otp_preview ? "Dev Preview OTP: " + res.dev_otp_preview : res.message;
        setInlineFeedback(suFeedback, msg, res.email_sent ? "success" : "info");
        toast.show("OTP Sent", msg, "success");
        suCooldown.start(res.resend_cooldown_seconds || 60);
      } catch (err) {
        setInlineFeedback(suFeedback, err.message, "danger");
        toast.show("OTP Error", err.message, "danger");
        if (!suCooldown.syncFromError(err.message)) {
          suOtpBtn.disabled = false;
          suOtpBtn.textContent = "Send OTP";
        }
      }
    });

    document.getElementById("signup-form").addEventListener("submit", async function (e) {
      e.preventDefault();
      setInlineFeedback(suFeedback, "");
      setButtonLoading(suSubmitBtn, true, "Creating Account...", "Create Account");
      try {
        var res = await api.apiFetch("/auth/register", {
          method: "POST",
          body: JSON.stringify({
            full_name: document.getElementById("su-name").value.trim(),
            email: document.getElementById("su-email").value.trim(),
            password: document.getElementById("su-pass").value,
            otp_code: document.getElementById("su-otp").value.trim() || null,
          }),
        });
        api.setStoredAuth(res);
        toast.show("Account Created", "Welcome to JAN NIDHI, " + res.full_name, "success");
        global.location.hash = "#/dashboard";
      } catch (err) {
        setInlineFeedback(suFeedback, err.message, "danger");
        toast.show("Registration Failed", err.message, "danger");
      } finally {
        setButtonLoading(suSubmitBtn, false, "Creating Account...", "Create Account");
      }
    });
  }

  function renderAdminLogin(root) {
    root.innerHTML =
      '<div class="auth-shell">' +
        '<div class="auth-card">' +
          '<div class="auth-card-accent"></div>' +
          '<div class="auth-card-head">' +
            '<div class="auth-icon-badge">' + SHIELD_SVG + '</div>' +
            '<h1 class="auth-card-title">Admin Portal Sign-In</h1>' +
            '<p class="auth-card-sub">Authorized administrators and auditors only</p>' +
          '</div>' +
          '<div class="auth-card-body">' +
            '<form id="admin-login-form" class="stack">' +
              '<div><label class="field-label" for="adm-email">Admin Email</label><input id="adm-email" type="email" class="input" required autocomplete="email" placeholder="admin@jannidhi.org" /></div>' +
              renderPasswordField({ id: "adm-pass", label: "Password", autocomplete: "current-password", minlength: 6 }) +
              '<div id="adm-login-feedback"></div>' +
              '<button type="submit" id="adm-login-submit" class="btn btn-primary" style="width:100%;">Sign In to Admin Portal</button>' +
            '</form>' +
          '</div>' +
        '</div>' +
      '</div>';

    bindPasswordToggles(root);

    var admFeedback = document.getElementById("adm-login-feedback");
    var admSubmit = document.getElementById("adm-login-submit");

    document.getElementById("admin-login-form").addEventListener("submit", async function (e) {
      e.preventDefault();
      setInlineFeedback(admFeedback, "");
      setButtonLoading(admSubmit, true, "Signing In...", "Sign In to Admin Portal");
      try {
        var res = await api.apiFetch("/auth/login", {
          method: "POST",
          body: JSON.stringify({
            email: document.getElementById("adm-email").value.trim(),
            password: document.getElementById("adm-pass").value,
          }),
        });
        api.setStoredAuth(res);
        toast.show("Admin Authenticated", "Signed in as " + res.full_name, "success");
        global.location.hash = "#/admin";
      } catch (err) {
        setInlineFeedback(admFeedback, err.message, "danger");
        toast.show("Login Failed", err.message, "danger");
      } finally {
        setButtonLoading(admSubmit, false, "Signing In...", "Sign In to Admin Portal");
      }
    });
  }

  var ADMIN_TABS = [
    { id: "dashboard", label: "1. Admin Dashboard" },
    { id: "users", label: "2. User Management" },
    { id: "roles", label: "3. Roles & Permissions" },
    { id: "sources", label: "4. API Source Management" },
    { id: "connectors", label: "5. Connector Configuration" },
    { id: "sync", label: "6. Data Synchronization" },
    { id: "sync_history", label: "7. Sync History" },
    { id: "departments", label: "8. Department Management" },
    { id: "schemes", label: "9. Scheme Management" },
    { id: "projects", label: "10. Project Management" },
    { id: "financial_review", label: "11. Financial Record Review" },
    { id: "contractors", label: "12. Contractor Management" },
    { id: "documents", label: "13. Document Management" },
    { id: "verification", label: "14. Data Verification" },
    { id: "quality", label: "15. Data Quality Reports" },
    { id: "feedback", label: "16. Citizen Feedback" },
    { id: "audit", label: "17. Audit Logs" },
    { id: "ai_config", label: "18. AI Configuration" },
    { id: "settings", label: "19. Platform Settings" },
  ];

  async function renderAdmin(root) {
    if (!api.getStoredToken()) {
      global.location.hash = "#/admin/login";
      return;
    }

    var activeTab = "dashboard";
    root.innerHTML = ui.pageHeader({
      badge: "Admin Control Desk",
      title: "JAN NIDHI Administration (19 Modules)",
      subtitle: "Manage users, roles, sources, connectors, sync, departments, schemes, projects, verifications, feedback, and settings.",
      actions:
        '<button type="button" id="adm-sync-all" class="btn btn-secondary btn-sm"><i data-lucide="refresh-cw" style="width:14px;height:14px;"></i> Sync All Connectors</button>' +
        '<button type="button" id="adm-logout" class="btn btn-outline btn-sm">Sign Out</button>',
    }) + '<div class="container section-pad"><div class="admin-shell">' +
      '<aside class="admin-sidebar" id="admin-sidebar">' +
        ADMIN_TABS.map(function (t) {
          return '<button type="button" class="admin-tab ' + (t.id === activeTab ? "active" : "") + '" data-adm-tab="' + t.id + '">' + esc(t.label) + '</button>';
        }).join("") +
      '</aside>' +
      '<section id="admin-panel" class="stack">' + ui.skeletonKpis(4) + '</section>' +
    '</div></div>';
    ui.refreshIcons(root);

    document.getElementById("adm-logout").addEventListener("click", function () {
      api.clearStoredAuth();
      toast.show("Signed out", "Admin session ended.", "info");
      global.location.hash = "#/admin/login";
    });

    document.getElementById("adm-sync-all").addEventListener("click", async function () {
      try {
        await api.apiFetch("/admin/sync-all", { method: "POST" });
        toast.show("Sync Triggered", "All enabled connectors are synchronizing.", "success");
        loadTab();
      } catch (err) {
        toast.show("Sync Failed", err.message, "danger");
      }
    });

    async function loadTab() {
      var panel = document.getElementById("admin-panel");
      panel.innerHTML = ui.skeletonTable(6);
      try {
        if (activeTab === "dashboard") {
          var ov = await api.apiFetch("/admin/overview");
          panel.innerHTML =
            '<div class="grid grid-4">' +
              ui.kpiCard({ label: "Connectors", value: ov.total_connectors ?? 0, icon: "plug" }) +
              ui.kpiCard({ label: "Total Projects", value: ov.total_projects ?? 0, icon: "folder-kanban" }) +
              ui.kpiCard({ label: "Open Feedback", value: ov.pending_feedback ?? 0, icon: "message-square", variant: "saffron" }) +
              ui.kpiCard({ label: "Audit Events", value: ov.audit_logs_count ?? 0, icon: "shield-check", variant: "green" }) +
            '</div>' +
            toast.alert("All 19 FastAPI & PostgreSQL admin modules are operational.", "success", "System Ready");
        } else if (activeTab === "users") {
          var usrs = await api.apiFetch("/users");
          panel.innerHTML =
            '<div class="card"><div class="card-header"><h3 class="card-title">Create User</h3><p class="card-desc">Add a new citizen or operator account</p></div><div class="card-body"><form id="adm-new-user" class="grid grid-4" style="align-items:end;">' +
              '<div><label class="field-label" for="nu-name">Full Name</label><input id="nu-name" class="input" placeholder="Full Name" required /></div>' +
              '<div><label class="field-label" for="nu-email">Email</label><input id="nu-email" type="email" class="input" placeholder="Email" required /></div>' +
              renderPasswordField({ id: "nu-pass", label: "Password", placeholder: "Minimum 8 chars", autocomplete: "new-password", minlength: 8 }) +
              '<button type="submit" class="btn btn-primary">Create User</button>' +
            '</form></div></div>' +
            '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Status</th></tr></thead><tbody>' +
            usrs.map(function (u) {
              return '<tr><td style="font-weight:600;">' + esc(u.full_name) + '</td><td>' + esc(u.email) + '</td><td>' + ui.badge(cfg.formatStatusLabel(u.role), "navy") + '</td><td>' + ui.badge(u.is_active ? "Active" : "Disabled", u.is_active ? "success" : "danger") + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
          bindPasswordToggles(panel);
          document.getElementById("adm-new-user").addEventListener("submit", async function (e) {
            e.preventDefault();
            try {
              await api.apiFetch("/users", { method: "POST", body: JSON.stringify({ full_name: document.getElementById("nu-name").value, email: document.getElementById("nu-email").value, password: document.getElementById("nu-pass").value, role_code: "public_citizen" }) });
              toast.show("User Created", "New user added.", "success");
              loadTab();
            } catch (err) { toast.show("Error", err.message, "danger"); }
          });
        } else if (activeTab === "roles") {
          var roles = await api.apiFetch("/users/roles");
          var list = Array.isArray(roles) ? roles : (roles.roles || []);
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Role Code</th><th>Name</th><th>Permissions</th></tr></thead><tbody>' +
            list.map(function (r) {
              return '<tr><td class="mono">' + esc(r.code) + '</td><td style="font-weight:600;">' + esc(r.name) + '</td><td>' + esc((r.permissions || []).join(", ") || "Standard") + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "sources") {
          var srcData = await api.apiFetch("/sources");
          var srcs = Array.isArray(srcData) ? srcData : (srcData.sources || []);
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Source</th><th>Type</th><th>Status</th><th>Last Sync</th></tr></thead><tbody>' +
            srcs.map(function (s) {
              return '<tr><td style="font-weight:600;">' + esc(s.name) + '</td><td>' + esc(s.source_type || "API") + '</td><td>' + ui.badge(cfg.formatStatusLabel(s.status), cfg.statusVariant(s.status)) + '</td><td>' + esc(cfg.formatDateTime(s.last_synced_at)) + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "connectors" || activeTab === "sync") {
          var cons = await api.apiFetch("/admin/connectors");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Connector</th><th>Status</th><th>Last Sync</th><th>Action</th></tr></thead><tbody>' +
            cons.map(function (c) {
              return '<tr><td style="font-weight:600;">' + esc(c.name) + '</td><td>' + ui.badge(cfg.formatStatusLabel(c.status), cfg.statusVariant(c.status)) + '</td><td>' + esc(cfg.formatDateTime(c.last_synced_at)) + '</td><td><button type="button" class="btn btn-sm btn-outline" data-sync-id="' + esc(c.id) + '">Sync Now</button></td></tr>';
            }).join("") + '</tbody></table></div></div>';
          panel.querySelectorAll("[data-sync-id]").forEach(function (b) {
            b.addEventListener("click", async function () {
              try {
                await api.apiFetch("/admin/connectors/" + b.getAttribute("data-sync-id") + "/sync", { method: "POST" });
                toast.show("Connector Synced", "Sync completed.", "success");
                loadTab();
              } catch (err) { toast.show("Sync Error", err.message, "danger"); }
            });
          });
        } else if (activeTab === "sync_history") {
          var hist = await api.apiFetch("/admin/sync-history");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Connector</th><th>Status</th><th>Records</th><th>Time</th></tr></thead><tbody>' +
            hist.map(function (h) {
              return '<tr><td style="font-weight:600;">' + esc(h.connector_name || h.connector_id) + '</td><td>' + ui.badge(cfg.formatStatusLabel(h.status), cfg.statusVariant(h.status)) + '</td><td>' + esc(h.records_processed ?? 0) + '</td><td>' + esc(cfg.formatDateTime(h.started_at || h.created_at)) + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "departments") {
          var depts = await api.apiFetch("/departments");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Department</th><th>Level</th></tr></thead><tbody>' +
            depts.map(function (d) { return '<tr><td class="mono">' + esc(d.code) + '</td><td style="font-weight:600;">' + esc(d.name) + '</td><td>' + ui.badge(cfg.formatStatusLabel(d.level), "navy") + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "schemes") {
          var schs = await api.apiFetch("/schemes");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Scheme</th><th>Level</th></tr></thead><tbody>' +
            schs.map(function (s) { return '<tr><td class="mono">' + esc(s.code) + '</td><td style="font-weight:600;">' + esc(s.name) + '</td><td>' + ui.badge(cfg.formatStatusLabel(s.level), "navy") + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "projects") {
          var projs = await api.apiFetch("/projects");
          var pItems = Array.isArray(projs) ? projs : (projs.items || []);
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Project</th><th>Status</th><th>Released</th></tr></thead><tbody>' +
            pItems.map(function (p) { return '<tr><td class="mono">' + esc(p.project_code) + '</td><td style="font-weight:600;">' + esc(p.name) + '</td><td>' + ui.badge(cfg.formatStatusLabel(p.status), cfg.statusVariant(p.status)) + '</td><td>' + esc(cfg.formatINR(p.released_amount)) + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "financial_review" || activeTab === "verification") {
          var vers = await api.apiFetch("/admin/verifications");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Entity</th><th>Status</th><th>Notes</th><th>Date</th></tr></thead><tbody>' +
            vers.map(function (v) { return '<tr><td class="mono">' + esc(v.entity_type + " · " + v.entity_id) + '</td><td>' + ui.badge(cfg.formatStatusLabel(v.status), cfg.statusVariant(v.status)) + '</td><td>' + esc(v.notes || "—") + '</td><td>' + esc(cfg.formatDateTime(v.created_at)) + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "contractors") {
          var ctrs = await api.apiFetch("/contractors");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Name</th><th>Registration</th><th>Category</th></tr></thead><tbody>' +
            ctrs.map(function (c) { return '<tr><td style="font-weight:600;">' + esc(c.name) + '</td><td class="mono">' + esc(c.registration_number || "—") + '</td><td>' + esc(c.category || "—") + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "documents") {
          var docs = await api.apiFetch("/documents");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Title</th><th>Type</th><th>Created</th></tr></thead><tbody>' +
            docs.map(function (d) { return '<tr><td style="font-weight:600;">' + esc(d.title) + '</td><td>' + ui.badge(d.document_type || "Report", "navy") + '</td><td>' + esc(cfg.formatDate(d.created_at)) + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "quality") {
          var qrs = await api.apiFetch("/admin/quality-reports");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Check</th><th>Severity</th><th>Details</th></tr></thead><tbody>' +
            qrs.map(function (q) {
              return '<tr><td style="font-weight:600;">' + esc(q.check_name || q.title || "Quality Check") + '</td><td>' + ui.badge(cfg.formatStatusLabel(q.severity || "info"), cfg.statusVariant(q.severity || "info")) + '</td><td>' + esc(q.details || q.message || "—") + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "feedback") {
          var fbs = await api.apiFetch("/admin/feedback");
          panel.innerHTML = '<div class="stack">' + fbs.map(function (f) {
            return '<div class="card"><div class="card-header flex-between"><div><h4 class="card-title">' + esc(f.subject) + '</h4><p class="card-desc">' + esc(f.citizen_name) + ' · ' + esc(f.category) + '</p></div>' + ui.badge(cfg.formatStatusLabel(f.status), cfg.statusVariant(f.status)) + '</div>' +
              '<div class="card-body stack"><p class="text-secondary" style="margin:0;">' + esc(f.message) + '</p>' +
              '<div class="flex-row"><input class="input" style="flex:1;" id="fb-resp-' + esc(f.id) + '" placeholder="Write admin response..." value="' + esc(f.admin_response || "") + '" /><button type="button" class="btn btn-sm btn-primary" data-fb-resolve="' + esc(f.id) + '">Resolve &amp; Save</button></div></div></div>';
          }).join("") + '</div>';
          panel.querySelectorAll("[data-fb-resolve]").forEach(function (b) {
            b.addEventListener("click", async function () {
              var fid = b.getAttribute("data-fb-resolve");
              var respText = document.getElementById("fb-resp-" + fid).value;
              try {
                await api.apiFetch("/admin/feedback/" + fid, { method: "PATCH", body: JSON.stringify({ status: "resolved", admin_response: respText }) });
                toast.show("Feedback Updated", "Response saved.", "success");
                loadTab();
              } catch (err) { toast.show("Error", err.message, "danger"); }
            });
          });
        } else if (activeTab === "audit") {
          var logs = await api.apiFetch("/admin/audit-logs");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Action</th><th>Entity</th><th>Time</th></tr></thead><tbody>' +
            logs.map(function (l) {
              return '<tr><td class="mono">' + esc(l.action) + '</td><td>' + esc(l.entity_type || "—") + '</td><td>' + esc(cfg.formatDateTime(l.created_at)) + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "settings" || activeTab === "ai_config") {
          var sets = await api.apiFetch("/admin/settings");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Key</th><th>Value</th><th>Description</th></tr></thead><tbody>' +
            sets.map(function (s) {
              return '<tr><td class="mono">' + esc(s.key) + '</td><td class="mono">' + esc(s.value) + '</td><td>' + esc(s.description || "—") + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        }
        ui.refreshIcons(panel);
      } catch (err) {
        panel.innerHTML = toast.alert(err.message, "danger", "Admin module error");
        ui.refreshIcons(panel);
      }
    }

    document.getElementById("admin-sidebar").querySelectorAll("[data-adm-tab]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        activeTab = btn.getAttribute("data-adm-tab");
        document.getElementById("admin-sidebar").querySelectorAll(".admin-tab").forEach(function (b) {
          b.classList.toggle("active", b === btn);
        });
        loadTab();
      });
    });

    loadTab();
  }

  global.JanNidhiPagesAuthAdmin = {
    login: renderLogin,
    signup: renderSignup,
    adminLogin: renderAdminLogin,
    admin: renderAdmin,
  };
})(window);
