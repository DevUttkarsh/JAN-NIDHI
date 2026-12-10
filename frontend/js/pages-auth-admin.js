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

  function renderAuthShell(opts) {
    var resolved = global.JanNidhiTheme.getResolved();
    var themeIcon = resolved === "dark" ? "sun" : "moon";
    var themeLabel = resolved === "dark" ? "Light" : "Dark";
    return (
      '<div class="auth-page">' +
        '<div class="auth-topbar">' +
          '<a href="#/" class="btn btn-ghost btn-sm">' +
            '<i data-lucide="arrow-left" style="width:15px;height:15px;"></i> Back to JAN NIDHI' +
          '</a>' +
          '<button type="button" id="auth-theme-toggle" class="btn btn-outline btn-sm">' +
            '<i data-lucide="' + themeIcon + '" style="width:14px;height:14px;"></i> ' + themeLabel +
          '</button>' +
        '</div>' +
        '<div class="auth-center">' +
          '<div class="auth-card">' +
            '<div class="auth-card-head">' +
              '<div class="auth-icon-badge">' + opts.iconSvg + '</div>' +
              '<h1 class="auth-card-title">' + esc(opts.title) + '</h1>' +
              '<p class="auth-card-sub">' + esc(opts.subtitle) + '</p>' +
            '</div>' +
            '<div class="auth-card-body stack">' +
              opts.bodyHtml +
            '</div>' +
          '</div>' +
        '</div>' +
        '<div class="auth-legal-footer">' +
          '<a href="#/privacy">Privacy Policy</a>' +
          '<span aria-hidden="true">&middot;</span>' +
          '<a href="#/terms">Terms &amp; Conditions</a>' +
        '</div>' +
      '</div>'
    );
  }

  function bindAuthShellEvents(root) {
    ui.refreshIcons(root);
    bindPasswordToggles(root);
    var themeBtn = document.getElementById("auth-theme-toggle");
    if (themeBtn) {
      themeBtn.addEventListener("click", function () {
        global.JanNidhiTheme.toggle();
      });
    }
  }

  function isAdminRole(role) {
    return !!role && role !== "public_citizen";
  }

  function redirectAfterAuth(res) {
    if (res && res.must_change_password) {
      global.location.hash = "#/set-password";
      return;
    }
    global.location.hash = isAdminRole(res && res.role) ? "#/admin" : "#/dashboard";
  }

  function renderLogin(root) {
    var currentUser = api.getStoredUser();
    if (api.getStoredToken() && currentUser) {
      var targetHash = isAdminRole(currentUser.role) ? "#/admin" : "#/dashboard";
      var targetLabel = isAdminRole(currentUser.role) ? "Admin Portal" : "Dashboard";
      root.innerHTML = renderAuthShell({
        iconSvg: SHIELD_SVG,
        title: "Already Signed In",
        subtitle: "Your JAN NIDHI session is active",
        bodyHtml:
          toast.alert("Signed in as " + currentUser.full_name + (currentUser.email ? " (" + currentUser.email + ")" : "") + ".", "success") +
          '<div class="grid grid-2" style="gap:10px;">' +
            '<a href="' + targetHash + '" class="btn btn-primary">' + targetLabel + '</a>' +
            '<button type="button" id="already-logout-btn" class="btn btn-outline">Sign Out</button>' +
          '</div>',
      });
      bindAuthShellEvents(root);
      document.getElementById("already-logout-btn").addEventListener("click", function () {
        api.clearStoredAuth();
        toast.show("Signed out", "You can now sign in with another account.", "info");
        renderLogin(root);
      });
      return;
    }

    root.innerHTML = renderAuthShell({
      iconSvg: LOCK_SVG,
      title: "Login to JAN NIDHI",
      subtitle: "Citizen & Administrator Portal",
      bodyHtml:
        '<div id="login-mode-tabs" class="auth-tabs" role="tablist" aria-label="Login method">' +
          '<button type="button" id="tab-pwd" role="tab" aria-selected="true" class="auth-tab-btn active">Password</button>' +
          '<button type="button" id="tab-otp" role="tab" aria-selected="false" class="auth-tab-btn">Login with OTP</button>' +
        '</div>' +
        '<form id="login-pwd-form" class="stack">' +
          '<div><label class="field-label" for="login-email">Email</label><input id="login-email" type="email" class="input" required autocomplete="email" placeholder="you@example.com" /></div>' +
          renderPasswordField({ id: "login-pass", label: "Password", autocomplete: "current-password", minlength: 6 }) +
          '<div id="login-mfa-step" class="stack" style="display:none;">' +
            '<div><label class="field-label" for="login-mfa-code">Super Admin MFA Code (6-Digit OTP)</label><input id="login-mfa-code" type="text" inputmode="numeric" pattern="\\d{6}" maxlength="6" autocomplete="one-time-code" class="input mono" placeholder="Enter 6-digit MFA code" /></div>' +
          '</div>' +
          '<div class="auth-meta-row">' +
            '<label class="checkbox-row"><input id="login-remember" type="checkbox" checked /> <span>Remember me</span></label>' +
            '<button type="button" id="forgot-pwd-btn" class="link-btn">Forgot password?</button>' +
          '</div>' +
          '<div id="login-pwd-feedback"></div>' +
          '<button type="submit" id="login-pwd-submit" class="btn btn-primary" style="width:100%;">Login</button>' +
          '<p class="text-muted" style="font-size:12.5px;margin:0;text-align:center;">Don\'t have an account? <a href="#/signup" style="color:var(--text-accent);font-weight:600;">Create account</a></p>' +
        '</form>' +
        '<form id="login-otp-form" class="stack" style="display:none;">' +
          '<div>' +
            '<label class="field-label" for="otp-login-email">Email</label>' +
            '<div class="input-action-row">' +
              '<input id="otp-login-email" type="email" class="input" required autocomplete="email" placeholder="you@example.com" />' +
              '<button type="button" id="req-login-otp-btn" class="btn btn-secondary btn-sm">Get OTP</button>' +
            '</div>' +
          '</div>' +
          '<div id="login-otp-step" class="stack" style="display:none;">' +
            '<div><label class="field-label" for="otp-login-code">6-Digit OTP</label><input id="otp-login-code" type="text" inputmode="numeric" pattern="\\d{6}" maxlength="6" autocomplete="one-time-code" class="input mono" placeholder="Enter 6-digit OTP" /></div>' +
            '<button type="submit" id="login-otp-submit" class="btn btn-primary" style="width:100%;">Submit</button>' +
          '</div>' +
          '<div id="login-otp-feedback"></div>' +
          '<p class="text-muted" style="font-size:12.5px;margin:0;text-align:center;">Don\'t have an account? <a href="#/signup" style="color:var(--text-accent);font-weight:600;">Create account</a></p>' +
        '</form>' +
        '<form id="forgot-pwd-form" class="stack" style="display:none;">' +
          '<div>' +
            '<label class="field-label" for="fp-email">Email</label>' +
            '<div class="input-action-row">' +
              '<input id="fp-email" type="email" class="input" required autocomplete="email" placeholder="you@example.com" />' +
              '<button type="button" id="fp-otp-btn" class="btn btn-secondary btn-sm">Get OTP</button>' +
            '</div>' +
          '</div>' +
          '<div id="fp-otp-step" class="stack" style="display:none;">' +
            '<div><label class="field-label" for="fp-otp-code">6-Digit OTP</label><input id="fp-otp-code" type="text" inputmode="numeric" pattern="\\d{6}" maxlength="6" autocomplete="one-time-code" class="input mono" placeholder="Enter 6-digit OTP" /></div>' +
            renderPasswordField({ id: "fp-new-pass", label: "New Password", placeholder: "Minimum 8 characters", autocomplete: "new-password", minlength: 8 }) +
            '<button type="submit" id="fp-submit" class="btn btn-primary" style="width:100%;">Reset Password</button>' +
          '</div>' +
          '<div id="fp-feedback"></div>' +
          '<p class="text-muted" style="font-size:12.5px;margin:0;text-align:center;"><button type="button" id="fp-back-btn" class="link-btn">Back to Login</button></p>' +
        '</form>',
    });

    bindAuthShellEvents(root);

    var modeTabs = document.getElementById("login-mode-tabs");
    var pwdForm = document.getElementById("login-pwd-form");
    var otpForm = document.getElementById("login-otp-form");
    var fpForm = document.getElementById("forgot-pwd-form");
    var tabPwd = document.getElementById("tab-pwd");
    var tabOtp = document.getElementById("tab-otp");
    var pwdEmailInput = document.getElementById("login-email");
    var otpEmailInput = document.getElementById("otp-login-email");
    var fpEmailInput = document.getElementById("fp-email");
    var pwdFeedback = document.getElementById("login-pwd-feedback");
    var otpFeedback = document.getElementById("login-otp-feedback");
    var fpFeedback = document.getElementById("fp-feedback");
    var pwdSubmit = document.getElementById("login-pwd-submit");
    var otpSubmit = document.getElementById("login-otp-submit");
    var fpSubmit = document.getElementById("fp-submit");
    var reqOtpBtn = document.getElementById("req-login-otp-btn");
    var fpOtpBtn = document.getElementById("fp-otp-btn");
    var loginOtpStep = document.getElementById("login-otp-step");
    var fpOtpStep = document.getElementById("fp-otp-step");
    var otpCooldown = createOtpCooldown(reqOtpBtn, "Resend OTP");
    var fpCooldown = createOtpCooldown(fpOtpBtn, "Resend OTP");

    function showPasswordTab() {
      if (otpEmailInput.value.trim() && !pwdEmailInput.value.trim()) {
        pwdEmailInput.value = otpEmailInput.value.trim();
      }
      modeTabs.style.display = "grid";
      pwdForm.style.display = "flex";
      otpForm.style.display = "none";
      fpForm.style.display = "none";
      tabPwd.className = "auth-tab-btn active";
      tabOtp.className = "auth-tab-btn";
      tabPwd.setAttribute("aria-selected", "true");
      tabOtp.setAttribute("aria-selected", "false");
      setInlineFeedback(otpFeedback, "");
      setInlineFeedback(fpFeedback, "");
    }

    function showOtpTab() {
      if (pwdEmailInput.value.trim() && !otpEmailInput.value.trim()) {
        otpEmailInput.value = pwdEmailInput.value.trim();
      }
      modeTabs.style.display = "grid";
      pwdForm.style.display = "none";
      otpForm.style.display = "flex";
      fpForm.style.display = "none";
      tabOtp.className = "auth-tab-btn active";
      tabPwd.className = "auth-tab-btn";
      tabOtp.setAttribute("aria-selected", "true");
      tabPwd.setAttribute("aria-selected", "false");
      setInlineFeedback(pwdFeedback, "");
      setInlineFeedback(fpFeedback, "");
    }

    function showForgotMode() {
      if (pwdEmailInput.value.trim() && !fpEmailInput.value.trim()) {
        fpEmailInput.value = pwdEmailInput.value.trim();
      }
      modeTabs.style.display = "none";
      pwdForm.style.display = "none";
      otpForm.style.display = "none";
      fpForm.style.display = "flex";
      setInlineFeedback(pwdFeedback, "");
      setInlineFeedback(otpFeedback, "");
    }

    tabPwd.addEventListener("click", showPasswordTab);
    tabOtp.addEventListener("click", showOtpTab);
    document.getElementById("forgot-pwd-btn").addEventListener("click", showForgotMode);
    document.getElementById("fp-back-btn").addEventListener("click", showPasswordTab);

    var mfaChallengeToken = null;
    var mfaStep = document.getElementById("login-mfa-step");
    var mfaCodeInput = document.getElementById("login-mfa-code");

    pwdForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      var remember = document.getElementById("login-remember").checked;
      setInlineFeedback(pwdFeedback, "");
      setButtonLoading(pwdSubmit, true, "Logging in...", mfaChallengeToken ? "Verify MFA & Login" : "Login");
      try {
        if (mfaChallengeToken) {
          var mfaRes = await api.apiFetch("/auth/mfa/verify", {
            method: "POST",
            body: JSON.stringify({
              challenge_token: mfaChallengeToken,
              otp_code: mfaCodeInput.value.trim(),
            }),
          });
          api.setStoredAuth(mfaRes, remember);
          toast.show("MFA Verified", "Signed in as " + mfaRes.full_name, "success");
          redirectAfterAuth(mfaRes);
          return;
        }
        var res = await api.apiFetch("/auth/login", {
          method: "POST",
          body: JSON.stringify({
            email: pwdEmailInput.value.trim(),
            password: document.getElementById("login-pass").value,
          }),
        });
        if (res && res.mfa_required) {
          mfaChallengeToken = res.challenge_token;
          mfaStep.style.display = "flex";
          mfaCodeInput.required = true;
          pwdSubmit.textContent = "Verify MFA & Login";
          var mfaMsg = res.dev_otp_preview ? "Dev Preview MFA Code: " + res.dev_otp_preview : res.message;
          setInlineFeedback(pwdFeedback, mfaMsg, "info");
          toast.show("MFA Required", mfaMsg, "info");
          mfaCodeInput.focus();
          return;
        }
        api.setStoredAuth(res, remember);
        toast.show("Welcome back", "Signed in as " + res.full_name, "success");
        redirectAfterAuth(res);
      } catch (err) {
        setInlineFeedback(pwdFeedback, err.message, "danger");
        toast.show("Login failed", err.message, "danger");
      } finally {
        setButtonLoading(pwdSubmit, false, "Logging in...", mfaChallengeToken ? "Verify MFA & Login" : "Login");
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
        loginOtpStep.style.display = "flex";
        document.getElementById("otp-login-code").required = true;
        otpCooldown.start(res.resend_cooldown_seconds || 60);
        document.getElementById("otp-login-code").focus();
      } catch (err) {
        setInlineFeedback(otpFeedback, err.message, "danger");
        toast.show("OTP Error", err.message, "danger");
        if (!otpCooldown.syncFromError(err.message)) {
          reqOtpBtn.disabled = false;
          reqOtpBtn.textContent = "Get OTP";
        } else {
          loginOtpStep.style.display = "flex";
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
      setButtonLoading(otpSubmit, true, "Verifying...", "Submit");
      try {
        var res = await api.apiFetch("/auth/otp/verify", {
          method: "POST",
          body: JSON.stringify({
            email: otpEmailInput.value.trim(),
            otp_code: code,
          }),
        });
        api.setStoredAuth(res, true);
        toast.show("Verified", "Signed in as " + res.full_name, "success");
        redirectAfterAuth(res);
      } catch (err) {
        setInlineFeedback(otpFeedback, err.message, "danger");
        toast.show("Verification failed", err.message, "danger");
      } finally {
        setButtonLoading(otpSubmit, false, "Verifying...", "Submit");
      }
    });

    fpOtpBtn.addEventListener("click", async function () {
      if (fpCooldown.isActive()) return;
      var email = fpEmailInput.value.trim();
      if (!email) {
        setInlineFeedback(fpFeedback, "Enter your registered email first.", "warning");
        return toast.show("Email required", "Enter your registered email first.", "warning");
      }
      setInlineFeedback(fpFeedback, "");
      fpOtpBtn.disabled = true;
      fpOtpBtn.textContent = "Sending...";
      try {
        var res = await api.apiFetch("/auth/otp/request", {
          method: "POST",
          body: JSON.stringify({ email: email, purpose: "reset" }),
        });
        var msg = res.dev_otp_preview ? "Dev Preview OTP: " + res.dev_otp_preview : res.message;
        setInlineFeedback(fpFeedback, msg, res.email_sent ? "success" : "info");
        toast.show("OTP Sent", msg, "success");
        fpOtpStep.style.display = "flex";
        document.getElementById("fp-otp-code").required = true;
        document.getElementById("fp-new-pass").required = true;
        fpCooldown.start(res.resend_cooldown_seconds || 60);
        document.getElementById("fp-otp-code").focus();
      } catch (err) {
        setInlineFeedback(fpFeedback, err.message, "danger");
        toast.show("OTP Error", err.message, "danger");
        if (!fpCooldown.syncFromError(err.message)) {
          fpOtpBtn.disabled = false;
          fpOtpBtn.textContent = "Get OTP";
        } else {
          fpOtpStep.style.display = "flex";
        }
      }
    });

    fpForm.addEventListener("submit", async function (e) {
      e.preventDefault();
      var code = document.getElementById("fp-otp-code").value.trim();
      if (!/^\d{6}$/.test(code)) {
        setInlineFeedback(fpFeedback, "Enter the 6-digit OTP sent to your email.", "warning");
        return;
      }
      setInlineFeedback(fpFeedback, "");
      setButtonLoading(fpSubmit, true, "Resetting...", "Reset Password");
      try {
        var res = await api.apiFetch("/auth/password/reset", {
          method: "POST",
          body: JSON.stringify({
            email: fpEmailInput.value.trim(),
            otp_code: code,
            new_password: document.getElementById("fp-new-pass").value,
          }),
        });
        toast.show("Password Reset", res.message || "You can now log in.", "success");
        pwdEmailInput.value = fpEmailInput.value.trim();
        showPasswordTab();
        setInlineFeedback(pwdFeedback, "Password updated. Sign in with your new password.", "success");
      } catch (err) {
        setInlineFeedback(fpFeedback, err.message, "danger");
        toast.show("Reset Failed", err.message, "danger");
      } finally {
        setButtonLoading(fpSubmit, false, "Resetting...", "Reset Password");
      }
    });
  }

  function renderSignup(root) {
    root.innerHTML = renderAuthShell({
      iconSvg: USER_PLUS_SVG,
      title: "Create account",
      subtitle: "Register on JAN NIDHI",
      bodyHtml:
        '<form id="signup-form" class="stack">' +
          '<div><label class="field-label" for="su-name">Full Name</label><input id="su-name" class="input" required autocomplete="name" placeholder="Priya Verma" /></div>' +
          '<div class="grid grid-2" style="gap:10px;">' +
            '<div><label class="field-label" for="su-dob">Date of Birth</label><input id="su-dob" type="date" class="input" required /></div>' +
            '<div><label class="field-label" for="su-aadhaar">Aadhaar Number (12 digits)</label><input id="su-aadhaar" type="text" inputmode="numeric" maxlength="12" pattern="\\d{12}" class="input mono" required placeholder="123456789012" /></div>' +
          '</div>' +
          '<div>' +
            '<label class="field-label" for="su-photo">Citizen Photo</label>' +
            '<div class="flex-row" style="gap:10px;align-items:center;">' +
              '<img id="su-photo-preview" alt="Photo preview" style="width:44px;height:44px;border-radius:50%;object-fit:cover;border:1px solid var(--border-color);display:none;" />' +
              '<input id="su-photo" type="file" accept="image/*" class="input" style="padding:7px 10px;" />' +
            '</div>' +
          '</div>' +
          '<div>' +
            '<label class="field-label" for="su-email">Email</label>' +
            '<div class="input-action-row">' +
              '<input id="su-email" type="email" class="input" required autocomplete="email" placeholder="you@example.com" />' +
              '<button type="button" id="su-otp-btn" class="btn btn-secondary btn-sm">Get OTP</button>' +
            '</div>' +
          '</div>' +
          '<div id="su-otp-step" style="display:none;"><label class="field-label" for="su-otp">6-Digit OTP</label><input id="su-otp" type="text" inputmode="numeric" pattern="\\d{6}" maxlength="6" autocomplete="one-time-code" class="input mono" placeholder="Enter 6-digit OTP" /></div>' +
          renderPasswordField({ id: "su-pass", label: "Password", placeholder: "Minimum 8 characters", autocomplete: "new-password", minlength: 8 }) +
          '<div id="su-feedback"></div>' +
          '<button type="submit" id="su-submit-btn" class="btn btn-primary" style="width:100%;">Create Account</button>' +
          '<p class="text-muted" style="font-size:12.5px;margin:0;text-align:center;">Already have an account? <a href="#/login" style="color:var(--text-accent);font-weight:600;">Login</a></p>' +
        '</form>',
    });

    bindAuthShellEvents(root);

    var suOtpBtn = document.getElementById("su-otp-btn");
    var suOtpStep = document.getElementById("su-otp-step");
    var suOtpInput = document.getElementById("su-otp");
    var suFeedback = document.getElementById("su-feedback");
    var suSubmitBtn = document.getElementById("su-submit-btn");
    var suCooldown = createOtpCooldown(suOtpBtn, "Resend OTP");
    var suPhotoInput = document.getElementById("su-photo");
    var suPhotoPreview = document.getElementById("su-photo-preview");
    var suPhotoData = null;

    if (suPhotoInput) {
      suPhotoInput.addEventListener("change", function () {
        var file = suPhotoInput.files && suPhotoInput.files[0];
        if (!file) {
          suPhotoData = null;
          suPhotoPreview.style.display = "none";
          return;
        }
        var reader = new FileReader();
        reader.onload = function (ev) {
          var img = new Image();
          img.onload = function () {
            var maxDim = 200;
            var scale = Math.min(1, maxDim / Math.max(img.width, img.height));
            var canvas = document.createElement("canvas");
            canvas.width = Math.max(1, Math.round(img.width * scale));
            canvas.height = Math.max(1, Math.round(img.height * scale));
            canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
            suPhotoData = canvas.toDataURL("image/jpeg", 0.8);
            suPhotoPreview.src = suPhotoData;
            suPhotoPreview.style.display = "block";
          };
          img.src = ev.target.result;
        };
        reader.readAsDataURL(file);
      });
    }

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
        suOtpStep.style.display = "block";
        suOtpInput.required = true;
        suCooldown.start(res.resend_cooldown_seconds || 60);
        suOtpInput.focus();
      } catch (err) {
        setInlineFeedback(suFeedback, err.message, "danger");
        toast.show("OTP Error", err.message, "danger");
        if (!suCooldown.syncFromError(err.message)) {
          suOtpBtn.disabled = false;
          suOtpBtn.textContent = "Get OTP";
        } else {
          suOtpStep.style.display = "block";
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
            dob: document.getElementById("su-dob").value || null,
            aadhaar_number: document.getElementById("su-aadhaar").value.trim() || null,
            photo_data: suPhotoData,
            email: document.getElementById("su-email").value.trim(),
            password: document.getElementById("su-pass").value,
            otp_code: suOtpInput.value.trim() || null,
          }),
        });
        api.setStoredAuth(res, true);
        toast.show("Account Created", "Welcome to JAN NIDHI, " + res.full_name, "success");
        redirectAfterAuth(res);
      } catch (err) {
        setInlineFeedback(suFeedback, err.message, "danger");
        toast.show("Registration Failed", err.message, "danger");
      } finally {
        setButtonLoading(suSubmitBtn, false, "Creating Account...", "Create Account");
      }
    });
  }

  function renderPrivacy(root) {
    root.innerHTML = ui.pageHeader({
      badge: "Legal",
      title: "Privacy Policy",
      subtitle: "How JAN NIDHI collects, protects, and uses account and public transparency data.",
      actions: '<a href="#/login" class="btn btn-outline btn-sm"><i data-lucide="arrow-left" style="width:14px;height:14px;"></i> Back to Sign In</a>',
    }) + '<div class="container section-pad"><div class="card" style="max-width:820px;margin:0 auto;"><div class="card-body stack">' +
      '<p class="text-secondary" style="margin:0;"><strong>1. Account Information:</strong> We collect only your name and email address for citizen authentication, OTP verification, and optional grievance confirmation receipts.</p>' +
      '<p class="text-secondary" style="margin:0;"><strong>2. Security &amp; Tokens:</strong> Passwords are stored using secure one-way cryptographic hashes. Email OTPs expire automatically and are never shared with third parties.</p>' +
      '<p class="text-secondary" style="margin:0;"><strong>3. Public Records:</strong> Project, fund, and expenditure figures displayed on JAN NIDHI originate from authorized open government data portals and official filings.</p>' +
    '</div></div></div>';
    ui.refreshIcons(root);
  }

  function renderTerms(root) {
    root.innerHTML = ui.pageHeader({
      badge: "Legal",
      title: "Terms & Conditions",
      subtitle: "Acceptable use and public data attribution guidelines for JAN NIDHI.",
      actions: '<a href="#/login" class="btn btn-outline btn-sm"><i data-lucide="arrow-left" style="width:14px;height:14px;"></i> Back to Sign In</a>',
    }) + '<div class="container section-pad"><div class="card" style="max-width:820px;margin:0 auto;"><div class="card-body stack">' +
      '<p class="text-secondary" style="margin:0;"><strong>1. Platform Purpose:</strong> JAN NIDHI provides independent public visibility into government fund allocations, releases, expenditure records, and physical progress.</p>' +
      '<p class="text-secondary" style="margin:0;"><strong>2. Responsible Submissions:</strong> Citizen feedback and grievance submissions must remain factual, lawful, and free of abusive or fraudulent content.</p>' +
      '<p class="text-secondary" style="margin:0;"><strong>3. Data Attribution:</strong> Financial figures reflect synced government portal datasets and recorded timestamps shown on each dashboard view.</p>' +
    '</div></div></div>';
    ui.refreshIcons(root);
  }

  var ADMIN_TABS = [
    { id: "dashboard", label: "Overview", roles: ["data_reviewer", "data_administrator", "super_administrator"] },
    { id: "connectors", label: "Connectors & Sync", roles: ["data_administrator", "super_administrator"] },
    { id: "sync_history", label: "Sync History", roles: ["data_administrator", "super_administrator"] },
    { id: "sources", label: "API Sources", roles: ["super_administrator"] },
    { id: "projects", label: "Projects", roles: ["data_reviewer", "data_administrator", "super_administrator"] },
    { id: "schemes", label: "Schemes", roles: ["data_reviewer", "data_administrator", "super_administrator"] },
    { id: "verification", label: "Verifications", roles: ["data_reviewer", "data_administrator", "super_administrator"] },
    { id: "quality", label: "Quality Reports", roles: ["data_reviewer", "data_administrator", "super_administrator"] },
    { id: "feedback", label: "Citizen Feedback", roles: ["data_administrator", "super_administrator"] },
    { id: "citizens", label: "Citizens", roles: ["super_administrator"] },
    { id: "users", label: "Users & Roles", roles: ["super_administrator"] },
    { id: "audit", label: "Audit Logs", roles: ["super_administrator"] },
    { id: "settings", label: "Settings & AI", roles: ["super_administrator"] },
  ];

  async function renderAdmin(root) {
    if (!api.getStoredToken()) {
      root.innerHTML = "";
      global.location.hash = "#/login";
      return;
    }
    var user = api.getStoredUser();
    if (!user || !isAdminRole(user.role)) {
      root.innerHTML = ui.pageHeader({
        badge: "Restricted Access",
        title: "Administrator Role Required",
        subtitle: "Your current account does not have staff/admin access.",
      }) + '<div class="container section-pad">' +
        ui.emptyState({
          icon: "shield",
          title: "Admin access required",
          message: "Sign in with an administrator or reviewer account to access the Admin Console.",
          actionHtml: '<a href="#/dashboard" class="btn btn-primary btn-sm">Return to Dashboard</a>',
        }) +
      '</div>';
      ui.refreshIcons(root);
      return;
    }

    var allowedTabs = ADMIN_TABS.filter(function (t) {
      return t.roles.indexOf(user.role) !== -1;
    });
    var canSync = user.role === "data_administrator" || user.role === "super_administrator";
    var activeTab = allowedTabs[0] ? allowedTabs[0].id : "dashboard";
    root.innerHTML = ui.pageHeader({
      badge: "Admin Control Desk · " + cfg.formatStatusLabel(user.role),
      title: "JAN NIDHI Administration",
      subtitle: "Manage authorized review, data synchronization, and public accountability workflows.",
      actions:
        '<a href="#/dashboard" class="btn btn-outline btn-sm"><i data-lucide="external-link" style="width:14px;height:14px;"></i> Public Portal</a>' +
        (canSync ? '<button type="button" id="adm-sync-all" class="btn btn-primary btn-sm"><i data-lucide="refresh-cw" style="width:14px;height:14px;"></i> Sync All Connectors</button>' : ""),
    }) + '<div class="container section-pad"><div class="admin-shell">' +
      '<aside class="admin-sidebar" id="admin-sidebar">' +
        allowedTabs.map(function (t) {
          return '<button type="button" class="admin-tab ' + (t.id === activeTab ? "active" : "") + '" data-adm-tab="' + t.id + '">' + esc(t.label) + '</button>';
        }).join("") +
      '</aside>' +
      '<section id="admin-panel" class="stack">' + ui.skeletonKpis(4) + '</section>' +
    '</div></div>';
    ui.refreshIcons(root);

    var syncAllBtn = document.getElementById("adm-sync-all");
    if (syncAllBtn) {
      syncAllBtn.addEventListener("click", async function () {
        try {
          await api.apiFetch("/admin/sync-all", { method: "POST" });
          toast.show("Sync Triggered", "All enabled connectors are synchronizing.", "success");
          loadTab();
        } catch (err) {
          toast.show("Sync Failed", err.message, "danger");
        }
      });
    }

    async function loadTab() {
      var panel = document.getElementById("admin-panel");
      panel.innerHTML = ui.skeletonTable(6);
      try {
        if (activeTab === "dashboard") {
          var ov = await api.apiFetch("/admin/overview");
          panel.innerHTML =
            '<div class="grid grid-4">' +
              ui.kpiCard({ label: "Integrated Sources", value: ov.total_integrated_sources ?? 0, icon: "database" }) +
              ui.kpiCard({ label: "Active Connectors", value: ov.active_connectors ?? 0, icon: "plug", variant: "green" }) +
              ui.kpiCard({ label: "Imported Records", value: ov.total_imported_records ?? 0, icon: "folder-kanban" }) +
              ui.kpiCard({ label: "Quality Warnings", value: ov.data_quality_warnings ?? 0, icon: "alert-triangle", variant: "saffron" }) +
            '</div>' +
            '<div class="grid grid-4">' +
              ui.kpiCard({ label: "Pending Review", value: ov.records_pending_review ?? 0, icon: "clock" }) +
              ui.kpiCard({ label: "Failed Connectors", value: ov.failed_connectors ?? 0, icon: "x-circle" }) +
              ui.kpiCard({ label: "API Sync Errors", value: ov.api_errors ?? 0, icon: "shield-alert" }) +
              ui.kpiCard({ label: "Last Sync", value: cfg.formatDateTime(ov.last_synchronization), icon: "refresh-cw", variant: "green" }) +
            '</div>' +
            toast.alert("Background Scheduler: " + (ov.background_job_status || "Active (10h auto-sync)"), "success", "System Operational");
        } else if (activeTab === "citizens") {
          var allUsers = await api.apiFetch("/users");
          var citizens = (allUsers || []).filter(function (u) { return u.role === "public_citizen"; });
          panel.innerHTML =
            '<div class="card">' +
              '<div class="card-header flex-between"><div><h3 class="card-title">Registered Citizens (' + citizens.length + ')</h3><p class="card-desc">Citizen profiles with DOB, Aadhaar, and photo</p></div>' +
              '<input id="adm-cit-search" class="input" style="max-width:260px;" placeholder="Search name, email, Aadhaar..." /></div>' +
              '<div class="table-wrap"><table class="data-table"><thead><tr><th>Photo</th><th>Full Name</th><th>Email</th><th>DOB</th><th>Aadhaar Number</th><th>Status</th><th>Joined</th></tr></thead><tbody id="adm-cit-tbody"></tbody></table></div>' +
            '</div>';
          function renderCitRows(q) {
            var needle = (q || "").trim().toLowerCase();
            var filtered = citizens.filter(function (c) {
              return !needle || ((c.full_name || "") + " " + (c.email || "") + " " + (c.aadhaar_number || "")).toLowerCase().indexOf(needle) !== -1;
            });
            var tb = document.getElementById("adm-cit-tbody");
            tb.innerHTML = filtered.length === 0
              ? '<tr><td colspan="7" class="text-muted" style="text-align:center;padding:20px;">No citizens found.</td></tr>'
              : filtered.map(function (c) {
                  var avatar = c.photo_data
                    ? '<img src="' + esc(c.photo_data) + '" alt="' + esc(c.full_name) + '" style="width:36px;height:36px;border-radius:50%;object-fit:cover;border:1px solid var(--border-color);" />'
                    : '<div style="width:36px;height:36px;border-radius:50%;background:var(--bg-subtle);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px;">' + esc((c.full_name || "C").charAt(0).toUpperCase()) + '</div>';
                  return '<tr>' +
                    '<td>' + avatar + '</td>' +
                    '<td style="font-weight:600;">' + esc(c.full_name) + '</td>' +
                    '<td>' + esc(c.email || "—") + '</td>' +
                    '<td class="mono">' + esc(c.dob || "—") + '</td>' +
                    '<td class="mono">' + esc(c.aadhaar_number || "—") + '</td>' +
                    '<td>' + ui.badge(c.is_active ? "Active" : "Disabled", c.is_active ? "success" : "danger") + '</td>' +
                    '<td>' + esc(cfg.formatDate(c.created_at)) + '</td>' +
                  '</tr>';
                }).join("");
          }
          renderCitRows("");
          document.getElementById("adm-cit-search").addEventListener("input", function (e) {
            renderCitRows(e.target.value);
          });
        } else if (activeTab === "users") {
          var usrs = await api.apiFetch("/users");
          panel.innerHTML =
            '<div class="card"><div class="card-header"><h3 class="card-title">Add New User or Admin</h3><p class="card-desc">A temporary password will be emailed automatically; the user must set a new password on first login.</p></div><div class="card-body"><form id="adm-new-user" class="grid grid-5" style="align-items:end;gap:10px;">' +
              '<div><label class="field-label" for="nu-name">Full Name</label><input id="nu-name" class="input" placeholder="Full Name" required /></div>' +
              '<div><label class="field-label" for="nu-email">Email</label><input id="nu-email" type="email" class="input" placeholder="Email" required /></div>' +
              '<div><label class="field-label" for="nu-role">Role</label><select id="nu-role" class="select">' +
                '<option value="public_citizen">Public Citizen</option>' +
                '<option value="data_reviewer">Data Reviewer</option>' +
                '<option value="data_administrator">Data Administrator</option>' +
                '<option value="super_administrator">Super Administrator</option>' +
              '</select></div>' +
              '<div><label class="field-label" for="nu-pass">Temp Password (optional)</label><input id="nu-pass" type="text" class="input" minlength="8" placeholder="Auto-generated if blank" /></div>' +
              '<button type="submit" id="nu-submit-btn" class="btn btn-primary">Create &amp; Email Password</button>' +
            '</form></div></div>' +
            '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Status</th></tr></thead><tbody>' +
            usrs.map(function (u) {
              return '<tr><td style="font-weight:600;">' + esc(u.full_name) + '</td><td>' + esc(u.email) + '</td><td>' + ui.badge(cfg.formatStatusLabel(u.role), "navy") + '</td><td>' + ui.badge(u.is_active ? "Active" : "Disabled", u.is_active ? "success" : "danger") + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
          document.getElementById("adm-new-user").addEventListener("submit", async function (e) {
            e.preventDefault();
            var nuBtn = document.getElementById("nu-submit-btn");
            setButtonLoading(nuBtn, true, "Creating...", "Create & Email Password");
            try {
              var pwdVal = document.getElementById("nu-pass").value.trim();
              var created = await api.apiFetch("/users", {
                method: "POST",
                body: JSON.stringify({
                  full_name: document.getElementById("nu-name").value.trim(),
                  email: document.getElementById("nu-email").value.trim(),
                  password: pwdVal || null,
                  role_code: document.getElementById("nu-role").value,
                }),
              });
              toast.show(
                "Account Created",
                created.email_sent
                  ? "Temporary password emailed to " + created.email + "."
                  : "Account created for " + created.email + " (email delivery skipped).",
                created.email_sent ? "success" : "info"
              );
              loadTab();
            } catch (err) {
              toast.show("Error", err.message, "danger");
              setButtonLoading(nuBtn, false, "Creating...", "Create & Email Password");
            }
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
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Source Name</th><th>Type</th><th>Status</th><th>Last Sync</th></tr></thead><tbody>' +
            srcs.map(function (s) {
              var st = s.integration_status || s.status || "active";
              return '<tr><td class="mono">' + esc(s.code || "—") + '</td><td style="font-weight:600;">' + esc(s.name) + '</td><td>' + esc(s.source_type || "API") + '</td><td>' + ui.badge(cfg.formatStatusLabel(st), cfg.statusVariant(st)) + '</td><td>' + esc(cfg.formatDateTime(s.last_synced_at)) + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "connectors" || activeTab === "sync") {
          var cons = await api.apiFetch("/admin/connectors");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Connector</th><th>Source</th><th>Enabled</th><th>Last Status</th><th>Last Run</th><th>Action</th></tr></thead><tbody>' +
            cons.map(function (c) {
              var st = c.last_run_status || c.source_status || "idle";
              return '<tr><td style="font-weight:600;">' + esc(c.display_name || c.connector_key) + '</td><td>' + esc(c.source_name || c.source_code || "—") + '</td><td>' + ui.badge(c.is_enabled ? "Enabled" : "Disabled", c.is_enabled ? "success" : "muted") + '</td><td>' + ui.badge(cfg.formatStatusLabel(st), cfg.statusVariant(st)) + '</td><td>' + esc(cfg.formatDateTime(c.last_run_at)) + '</td><td><button type="button" class="btn btn-sm btn-outline" data-sync-id="' + esc(c.id) + '">Sync Now</button></td></tr>';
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
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Connector / Source</th><th>Status</th><th>Fetched</th><th>Inserted</th><th>Updated</th><th>Started</th></tr></thead><tbody>' +
            hist.map(function (h) {
              return '<tr><td style="font-weight:600;">' + esc(h.source_name || h.source_code || h.source_id) + '</td><td>' + ui.badge(cfg.formatStatusLabel(h.status), cfg.statusVariant(h.status)) + '</td><td class="mono">' + esc(h.records_fetched ?? 0) + '</td><td class="mono">' + esc(h.records_inserted ?? 0) + '</td><td class="mono">' + esc(h.records_updated ?? 0) + '</td><td>' + esc(cfg.formatDateTime(h.started_at || h.completed_at)) + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "departments") {
          var depts = await api.apiFetch("/departments");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Department</th><th>Level</th><th>State / UT</th></tr></thead><tbody>' +
            depts.map(function (d) { return '<tr><td class="mono">' + esc(d.code || "—") + '</td><td style="font-weight:600;">' + esc(d.name) + '</td><td>' + ui.badge(cfg.formatStatusLabel(d.government_level || d.level || "Central"), "navy") + '</td><td>' + esc(d.state_name || "All India") + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "schemes") {
          var schs = await api.apiFetch("/schemes");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Scheme</th><th>Level</th><th>Department</th><th>Released</th></tr></thead><tbody>' +
            schs.map(function (s) { return '<tr><td class="mono">' + esc(s.scheme_code || s.code || "—") + '</td><td style="font-weight:600;">' + esc(s.name) + '</td><td>' + ui.badge(cfg.formatStatusLabel(s.government_level || s.level || "Central"), "navy") + '</td><td>' + esc(s.department_name || "—") + '</td><td class="mono">' + esc(cfg.formatINR(s.released)) + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "projects") {
          var projs = await api.apiFetch("/projects");
          var pItems = Array.isArray(projs) ? projs : (projs.items || []);
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Code</th><th>Project</th><th>State</th><th>Status</th><th>Released</th></tr></thead><tbody>' +
            pItems.map(function (p) { return '<tr><td class="mono">' + esc(p.project_code) + '</td><td style="font-weight:600;">' + esc(p.name) + '</td><td>' + esc(p.state_name || "—") + '</td><td>' + ui.badge(cfg.formatStatusLabel(p.status), cfg.statusVariant(p.status)) + '</td><td class="mono">' + esc(cfg.formatINR(p.released_amount ?? p.released)) + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "financial_review" || activeTab === "verification") {
          var vers = await api.apiFetch("/admin/verifications");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Entity</th><th>Previous</th><th>New Status</th><th>Review Notes</th><th>Date</th></tr></thead><tbody>' +
            vers.map(function (v) { return '<tr><td class="mono">' + esc(v.entity_type + " · " + String(v.entity_id).slice(0, 8)) + '</td><td>' + esc(v.previous_status || "—") + '</td><td>' + ui.badge(cfg.formatStatusLabel(v.new_status || v.status || "verified"), cfg.statusVariant(v.new_status || v.status || "verified")) + '</td><td>' + esc(v.review_notes || v.notes || "—") + '</td><td>' + esc(cfg.formatDateTime(v.created_at)) + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "contractors") {
          var ctrs = await api.apiFetch("/contractors");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Name</th><th>Registration</th><th>Category</th><th>Projects</th></tr></thead><tbody>' +
            ctrs.map(function (c) { return '<tr><td style="font-weight:600;">' + esc(c.name) + '</td><td class="mono">' + esc(c.registration_number || "—") + '</td><td>' + esc(c.category || c.contractor_type || "—") + '</td><td class="mono">' + esc(c.projects_count ?? "—") + '</td></tr>'; }).join("") +
            '</tbody></table></div></div>';
        } else if (activeTab === "documents") {
          var docs = await api.apiFetch("/documents");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Title</th><th>Type</th><th>Status</th><th>Action</th></tr></thead><tbody>' +
            docs.map(function (d) {
              return '<tr><td style="font-weight:600;">' + esc(d.title) + '</td><td>' + ui.badge(cfg.formatStatusLabel(d.document_type || "Report"), "navy") + '</td><td>' + ui.badge(cfg.formatStatusLabel(d.verification_status || "verified"), cfg.statusVariant(d.verification_status || "verified")) + '</td><td><button type="button" class="btn btn-sm btn-outline" data-admin-view-doc="' + esc(d.id) + '">View Evidence</button></td></tr>';
            }).join("") +
            '</tbody></table></div></div>';
          panel.querySelectorAll("[data-admin-view-doc]").forEach(function (btn) {
            btn.addEventListener("click", function () {
              ui.openDocumentModal(btn.getAttribute("data-admin-view-doc"));
            });
          });
        } else if (activeTab === "quality") {
          var qrs = await api.apiFetch("/admin/quality-reports");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Category</th><th>Entity</th><th>Severity</th><th>Summary</th><th>Status</th></tr></thead><tbody>' +
            qrs.map(function (q) {
              return '<tr><td style="font-weight:600;">' + esc(q.category || "Quality Check") + '</td><td>' + esc(q.entity_type || "—") + '</td><td>' + ui.badge(cfg.formatStatusLabel(q.severity || "info"), cfg.statusVariant(q.severity || "info")) + '</td><td>' + esc(q.summary || q.details || "—") + '</td><td>' + ui.badge(cfg.formatStatusLabel(q.status || "open"), cfg.statusVariant(q.status || "open")) + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "feedback") {
          var fbs = await api.apiFetch("/admin/feedback");
          panel.innerHTML = '<div class="stack">' + fbs.map(function (f) {
            return '<div class="card"><div class="card-header flex-between"><div><h4 class="card-title">' + esc(f.subject) + '</h4><p class="card-desc">' + esc(f.citizen_name) + ' · ' + esc(f.category) + (f.project_code ? ' · Project: ' + esc(f.project_code) : '') + '</p></div>' + ui.badge(cfg.formatStatusLabel(f.status), cfg.statusVariant(f.status)) + '</div>' +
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
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Actor</th><th>Action</th><th>Resource</th><th>Time</th></tr></thead><tbody>' +
            logs.map(function (l) {
              return '<tr><td>' + esc(l.actor_email || "System") + '</td><td class="mono">' + esc(l.action) + '</td><td>' + esc((l.resource_type || "—") + (l.resource_id ? " · " + String(l.resource_id).slice(0, 8) : "")) + '</td><td>' + esc(cfg.formatDateTime(l.created_at)) + '</td></tr>';
            }).join("") + '</tbody></table></div></div>';
        } else if (activeTab === "settings" || activeTab === "ai_config") {
          var sets = await api.apiFetch("/admin/settings");
          panel.innerHTML = '<div class="card"><div class="table-wrap"><table class="data-table"><thead><tr><th>Key</th><th>Value</th><th>Description</th></tr></thead><tbody>' +
            sets.map(function (s) {
              var valStr = s.value_json !== undefined ? JSON.stringify(s.value_json) : String(s.value ?? "—");
              return '<tr><td class="mono">' + esc(s.key) + '</td><td class="mono" style="max-width:340px;word-break:break-word;">' + esc(valStr) + '</td><td>' + esc(s.description || "—") + '</td></tr>';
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

  async function renderProfile(root) {
    if (!api.getStoredToken()) {
      root.innerHTML = "";
      global.location.hash = "#/login";
      return;
    }

    root.innerHTML = ui.pageHeader({
      badge: "My Account",
      title: "My Profile & Personal Information",
      subtitle: "Manage your personal details, local jurisdiction, preferred language, and session.",
      actions: '<button type="button" id="prof-signout-btn" class="btn btn-outline btn-sm" style="color:var(--text-danger);border-color:var(--text-danger);"><i data-lucide="log-out" style="width:14px;height:14px;"></i> Sign Out</button>',
    }) + '<div class="container section-pad" id="profile-body">' + ui.skeletonKpis(4) + '</div>';
    ui.refreshIcons(root);

    document.getElementById("prof-signout-btn").addEventListener("click", function () {
      api.clearStoredAuth();
      toast.show("Signed out", "Your session has been cleared.", "info");
      global.location.hash = "#/login";
    });

    var body = document.getElementById("profile-body");
    try {
      var me = await api.apiFetch("/auth/me");
      var editing = false;
      var pendingPhoto = me.photo_data || null;

      function renderView() {
        var avatarHtml = (pendingPhoto || me.photo_data)
          ? '<img id="prof-avatar-img" src="' + esc(pendingPhoto || me.photo_data) + '" alt="' + esc(me.full_name) + '" style="width:84px;height:84px;border-radius:50%;object-fit:cover;border:2px solid var(--border-strong);" />'
          : '<div id="prof-avatar-fallback" style="width:84px;height:84px;border-radius:50%;background:var(--bg-subtle);border:2px solid var(--border-strong);display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:800;color:var(--text-accent);">' + esc((me.full_name || "U").charAt(0).toUpperCase()) + '</div>';

        if (!editing) {
          body.innerHTML =
            '<div class="card" style="max-width:860px;margin:0 auto;">' +
              '<div class="card-header flex-between" style="flex-wrap:wrap;gap:16px;">' +
                '<div class="flex-row" style="gap:16px;align-items:center;">' +
                  avatarHtml +
                  '<div>' +
                    '<h2 style="margin:0;font-size:20px;">' + esc(me.full_name) + '</h2>' +
                    '<p class="text-muted" style="margin:4px 0 0;font-size:13px;">' + esc(me.email || "—") + ' · ' + esc(cfg.formatStatusLabel(me.role)) + '</p>' +
                  '</div>' +
                '</div>' +
                '<button type="button" id="prof-edit-btn" class="btn btn-primary btn-sm"><i data-lucide="pencil" style="width:14px;height:14px;"></i> Edit Profile</button>' +
              '</div>' +
              '<div class="card-body">' +
                '<div class="meta-grid">' +
                  '<div class="meta-item"><div class="meta-label">Full Name</div><div class="meta-value">' + esc(me.full_name || "—") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Email Address</div><div class="meta-value">' + esc(me.email || "—") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Mobile Number</div><div class="meta-value mono">' + esc(me.phone_number || "Not added") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Preferred Language</div><div class="meta-value">' + esc(me.preferred_language || "English") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">State</div><div class="meta-value">' + esc(me.state_name || "Not specified") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">District</div><div class="meta-value">' + esc(me.district_name || "Not specified") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Block</div><div class="meta-value">' + esc(me.block_name || "Not specified") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">City / Municipality</div><div class="meta-value">' + esc(me.city_municipality || "Not specified") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Village / Panchayat</div><div class="meta-value">' + esc(me.village_panchayat || "Not specified") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Ward Number</div><div class="meta-value mono">' + esc(me.ward_number || "Not specified") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Date of Birth</div><div class="meta-value mono">' + esc(me.dob || "Not specified") + '</div></div>' +
                  '<div class="meta-item"><div class="meta-label">Account Creation Date</div><div class="meta-value">' + esc(me.created_at ? cfg.formatDateTime(me.created_at) : "—") + '</div></div>' +
                '</div>' +
              '</div>' +
            '</div>';
          ui.refreshIcons(body);
          document.getElementById("prof-edit-btn").addEventListener("click", function () {
            editing = true;
            pendingPhoto = me.photo_data || null;
            renderView();
          });
          return;
        }

        body.innerHTML =
          '<form id="prof-edit-form" class="card" style="max-width:860px;margin:0 auto;">' +
            '<div class="card-header flex-between">' +
              '<h3 class="card-title" style="margin:0;">Edit Profile &amp; Jurisdiction</h3>' +
              '<button type="button" id="prof-cancel-btn" class="btn btn-outline btn-sm">Cancel</button>' +
            '</div>' +
            '<div class="card-body stack">' +
              '<div class="flex-row" style="gap:16px;align-items:center;flex-wrap:wrap;">' +
                avatarHtml +
                '<div>' +
                  '<label class="field-label" for="prof-photo">Profile Picture</label>' +
                  '<input id="prof-photo" type="file" accept="image/*" class="input" style="padding:7px 10px;" />' +
                '</div>' +
              '</div>' +
              '<div class="grid grid-2" style="gap:12px;">' +
                '<div><label class="field-label" for="prof-name">Full Name *</label><input id="prof-name" class="input" required value="' + esc(me.full_name || "") + '" /></div>' +
                '<div><label class="field-label" for="prof-email">Email Address</label><input id="prof-email" class="input" disabled value="' + esc(me.email || "") + '" /></div>' +
                '<div><label class="field-label" for="prof-phone">Mobile Number</label><input id="prof-phone" class="input mono" value="' + esc(me.phone_number || "") + '" placeholder="+91 9876543210" /></div>' +
                '<div><label class="field-label" for="prof-lang">Preferred Language</label><select id="prof-lang" class="select">' +
                  ["English", "Hindi", "Bengali", "Marathi", "Tamil", "Telugu", "Gujarati", "Kannada", "Malayalam", "Odia", "Punjabi"].map(function (lang) {
                    return '<option value="' + lang + '"' + ((me.preferred_language || "English") === lang ? " selected" : "") + '>' + lang + '</option>';
                  }).join("") +
                '</select></div>' +
                '<div><label class="field-label" for="prof-state">State</label><input id="prof-state" class="input" value="' + esc(me.state_name || "") + '" placeholder="e.g. Maharashtra" /></div>' +
                '<div><label class="field-label" for="prof-district">District</label><input id="prof-district" class="input" value="' + esc(me.district_name || "") + '" placeholder="e.g. Pune" /></div>' +
                '<div><label class="field-label" for="prof-block">Block</label><input id="prof-block" class="input" value="' + esc(me.block_name || "") + '" placeholder="e.g. Haveli" /></div>' +
                '<div><label class="field-label" for="prof-city">City / Municipality</label><input id="prof-city" class="input" value="' + esc(me.city_municipality || "") + '" placeholder="e.g. Pune Municipal Corporation" /></div>' +
                '<div><label class="field-label" for="prof-village">Village / Panchayat</label><input id="prof-village" class="input" value="' + esc(me.village_panchayat || "") + '" placeholder="e.g. Wagholi Gram Panchayat" /></div>' +
                '<div><label class="field-label" for="prof-ward">Ward Number</label><input id="prof-ward" class="input mono" value="' + esc(me.ward_number || "") + '" placeholder="e.g. Ward 14" /></div>' +
              '</div>' +
              '<div class="flex-row" style="gap:10px;justify-content:flex-end;">' +
                '<button type="submit" id="prof-save-btn" class="btn btn-primary">Save Changes</button>' +
              '</div>' +
            '</div>' +
          '</form>';
        ui.refreshIcons(body);

        document.getElementById("prof-cancel-btn").addEventListener("click", function () {
          editing = false;
          pendingPhoto = me.photo_data || null;
          renderView();
        });

        var photoInput = document.getElementById("prof-photo");
        photoInput.addEventListener("change", function () {
          var file = photoInput.files && photoInput.files[0];
          if (!file) return;
          var reader = new FileReader();
          reader.onload = function (ev) {
            var img = new Image();
            img.onload = function () {
              var maxDim = 200;
              var scale = Math.min(1, maxDim / Math.max(img.width, img.height));
              var canvas = document.createElement("canvas");
              canvas.width = Math.max(1, Math.round(img.width * scale));
              canvas.height = Math.max(1, Math.round(img.height * scale));
              canvas.getContext("2d").drawImage(img, 0, 0, canvas.width, canvas.height);
              pendingPhoto = canvas.toDataURL("image/jpeg", 0.8);
              var existingImg = document.getElementById("prof-avatar-img");
              var fallback = document.getElementById("prof-avatar-fallback");
              if (existingImg) {
                existingImg.src = pendingPhoto;
              } else if (fallback) {
                fallback.outerHTML = '<img id="prof-avatar-img" src="' + esc(pendingPhoto) + '" alt="Profile" style="width:84px;height:84px;border-radius:50%;object-fit:cover;border:2px solid var(--border-strong);" />';
              }
            };
            img.src = ev.target.result;
          };
          reader.readAsDataURL(file);
        });

        document.getElementById("prof-edit-form").addEventListener("submit", async function (e) {
          e.preventDefault();
          var saveBtn = document.getElementById("prof-save-btn");
          setButtonLoading(saveBtn, true, "Saving...", "Save Changes");
          try {
            me = await api.apiFetch("/auth/me", {
              method: "PATCH",
              body: JSON.stringify({
                full_name: document.getElementById("prof-name").value.trim(),
                phone_number: document.getElementById("prof-phone").value.trim(),
                photo_data: pendingPhoto,
                state_name: document.getElementById("prof-state").value.trim(),
                district_name: document.getElementById("prof-district").value.trim(),
                block_name: document.getElementById("prof-block").value.trim(),
                city_municipality: document.getElementById("prof-city").value.trim(),
                village_panchayat: document.getElementById("prof-village").value.trim(),
                ward_number: document.getElementById("prof-ward").value.trim(),
                preferred_language: document.getElementById("prof-lang").value,
              }),
            });
            try {
              var stored = api.getStoredUser() || {};
              stored.full_name = me.full_name;
              localStorage.setItem("jan_nidhi_user", JSON.stringify(stored));
              global.dispatchEvent(new CustomEvent("jannidhi:authchange"));
            } catch (err2) {}
            editing = false;
            toast.show("Profile Updated", "Your personal information has been saved.", "success");
            renderView();
          } catch (err) {
            toast.show("Update Failed", err.message, "danger");
            setButtonLoading(saveBtn, false, "Saving...", "Save Changes");
          }
        });
      }

      renderView();
    } catch (err) {
      body.innerHTML = toast.alert(err.message || "Unable to load profile.", "danger");
      ui.refreshIcons(body);
    }
  }

  function renderSetPassword(root) {
    var user = api.getStoredUser();
    if (!api.getStoredToken() || !user) {
      root.innerHTML = "";
      global.location.hash = "#/login";
      return;
    }
    root.innerHTML = renderAuthShell({
      iconSvg: LOCK_SVG,
      title: "Set your new password",
      subtitle: "First-time login requires setting a personal password for " + (user.email || "your account"),
      bodyHtml:
        '<form id="set-pwd-form" class="stack">' +
          renderPasswordField({ id: "sp-new", label: "New Password", placeholder: "Minimum 8 characters", autocomplete: "new-password", minlength: 8 }) +
          renderPasswordField({ id: "sp-confirm", label: "Confirm New Password", placeholder: "Re-enter new password", autocomplete: "new-password", minlength: 8 }) +
          '<div id="sp-feedback"></div>' +
          '<button type="submit" id="sp-submit-btn" class="btn btn-primary" style="width:100%;">Save Password &amp; Continue</button>' +
        '</form>',
    });
    bindAuthShellEvents(root);

    var fb = document.getElementById("sp-feedback");
    var btn = document.getElementById("sp-submit-btn");
    document.getElementById("set-pwd-form").addEventListener("submit", async function (e) {
      e.preventDefault();
      var p1 = document.getElementById("sp-new").value;
      var p2 = document.getElementById("sp-confirm").value;
      if (p1 !== p2) {
        setInlineFeedback(fb, "Passwords do not match.", "danger");
        return;
      }
      setInlineFeedback(fb, "");
      setButtonLoading(btn, true, "Saving...", "Save Password & Continue");
      try {
        var pwdRes = await api.apiFetch("/auth/change-password", {
          method: "POST",
          body: JSON.stringify({ new_password: p1 }),
        });
        if (pwdRes && pwdRes.access_token) {
          api.setStoredAuth(pwdRes, !!localStorage.getItem("jan_nidhi_access_token"));
        }
        toast.show("Password Set", "Your new password is active.", "success");
        global.location.hash = isAdminRole(user.role) ? "#/admin" : "#/dashboard";
      } catch (err) {
        setInlineFeedback(fb, err.message, "danger");
        toast.show("Error", err.message, "danger");
        setButtonLoading(btn, false, "Saving...", "Save Password & Continue");
      }
    });
  }

  global.JanNidhiPagesAuthAdmin = {
    login: renderLogin,
    signup: renderSignup,
    setPassword: renderSetPassword,
    profile: renderProfile,
    admin: renderAdmin,
    privacy: renderPrivacy,
    terms: renderTerms,
  };
})(window);
