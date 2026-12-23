/* İlanPazar statik (GitHub Pages) sürümü: sunucusuz etkileşimler
   - Favoriler ve demo oturumu localStorage'da tutulur
   - POST formları yakalanır; giriş/telefon/çıkış dışındakiler bilgi mesajı gösterir */
(function () {
  "use strict";

  var ROOT = window.SITE_ROOT || "./";
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ------------------------------------------------------------------ Toast */
  var toastTimer = null;
  function toast(message, kind) {
    var el = $("#toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "toast";
      el.className = "toast";
      el.setAttribute("role", "status");
      el.setAttribute("aria-live", "polite");
      document.body.appendChild(el);
    }
    el.textContent = message;
    el.className = "toast is-visible" + (kind ? " is-" + kind : "");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.className = "toast"; }, 3200);
  }

  /* ------------------------------------------------------------------ Demo oturum */
  var USERS = [
    { email: "demo@ilanpazar.demo", name: "Ahmet Yılmaz", password: "demo1234", role: "Üye" },
    { email: "admin@ilanpazar.demo", name: "Site Yöneticisi", password: "admin1234", role: "Yönetici" },
    { email: "bogaz@ilanpazar.demo", name: "Boğaz Otomotiv", password: "store1234", role: "Mağaza" }
  ];
  function getUser() {
    try { return JSON.parse(localStorage.getItem("ilanpazar_user") || "null"); } catch (e) { return null; }
  }
  function setUser(user) {
    if (user) localStorage.setItem("ilanpazar_user", JSON.stringify(user));
    else localStorage.removeItem("ilanpazar_user");
  }

  /* ------------------------------------------------------------------ Favoriler */
  function favIds() {
    try { return JSON.parse(localStorage.getItem("ilanpazar_favs") || "[]"); } catch (e) { return []; }
  }
  function isFav(id) { return favIds().indexOf(String(id)) !== -1; }
  function toggleFav(id) {
    var ids = favIds(), key = String(id), i = ids.indexOf(key);
    if (i === -1) ids.push(key); else ids.splice(i, 1);
    localStorage.setItem("ilanpazar_favs", JSON.stringify(ids));
    return i === -1;
  }
  function applyFavState(btn, active) {
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-pressed", active ? "true" : "false");
    var label = btn.querySelector(".fav-label");
    if (label) {
      label.textContent = active
        ? (btn.getAttribute("data-label-on") || "Favorilerde")
        : (btn.getAttribute("data-label-off") || "Favorilere Ekle");
    }
    btn.title = active ? "Favorilerden çıkar" : "Favorilere ekle";
  }
  function refreshFavs(root) {
    $$("[data-fav]", root || document).forEach(function (btn) {
      applyFavState(btn, isFav(btn.getAttribute("data-fav")));
    });
  }

  /* ------------------------------------------------------------------ Yardımcı biçimler */
  function escapeHtml(value) {
    return String(value == null ? "" : value)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }
  function tl(value) {
    var n = Number(value) || 0;
    var text = (Math.abs(n - Math.round(n)) < 0.005)
      ? Math.round(n).toLocaleString("tr-TR")
      : n.toLocaleString("tr-TR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    return text + " TL";
  }
  function timeAgo(value) {
    if (!value) return "";
    var dt = new Date(String(value).replace(" ", "T") + "Z");
    if (isNaN(dt.getTime())) return String(value);
    var sec = (Date.now() - dt.getTime()) / 1000;
    if (sec < 60) return "az önce";
    if (sec < 3600) return Math.floor(sec / 60) + " dakika önce";
    if (sec < 86400) return Math.floor(sec / 3600) + " saat önce";
    if (sec < 7 * 86400) return Math.floor(sec / 86400) + " gün önce";
    var d = new Date(dt.getTime() + 3 * 3600 * 1000); // Türkiye saati
    var pad = function (x) { return (x < 10 ? "0" : "") + x; };
    return pad(d.getUTCDate()) + "." + pad(d.getUTCMonth() + 1) + "." + d.getUTCFullYear();
  }

  /* ------------------------------------------------------------------ Favori tıklaması (app.js'ten önce) */
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-fav]");
    if (!btn) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    var active = toggleFav(btn.getAttribute("data-fav"));
    applyFavState(btn, active);
    toast(active ? "Favorilere eklendi." : "Favorilerden çıkarıldı.", active ? "success" : "");
  }, true);

  /* ------------------------------------------------------------------ POST formları */
  function doLogin(form) {
    var email = (form.querySelector("[name=email]") || {}).value || "";
    var password = (form.querySelector("[name=password]") || {}).value || "";
    var user = USERS.filter(function (u) { return u.email.toLowerCase() === email.trim().toLowerCase(); })[0];
    if (!user) {
      toast("Demo hesabı bulunamadı. Giriş sayfasındaki demo hesaplardan birini kullanın.", "error");
      return;
    }
    if (user.password !== password) {
      toast("Şifre hatalı. Demo hesap şifresi sayfada yazıyor.", "error");
      return;
    }
    setUser(user);
    toast("Giriş yapıldı: " + user.name, "success");
    setTimeout(function () { window.location.href = ROOT + "hesabim/"; }, 400);
  }
  function showPhone(form) {
    var box = document.getElementById("seller-phone");
    var phone = form.getAttribute("data-demo-phone") || "0555 000 00 00";
    if (box) {
      box.textContent = phone;
      box.hidden = false;
    }
    form.hidden = true;
  }

  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (!form || !form.matches || !form.matches("form")) return;
    var method = (form.getAttribute("method") || "get").toLowerCase();
    if (method !== "post") return; // arama/filtre gibi GET formları normal çalışır
    e.preventDefault();
    e.stopImmediatePropagation();
    var action = form.getAttribute("action") || "";
    if (/giris\.html/.test(action)) { doLogin(form); return; }
    if (/kayit\.html/.test(action)) {
      toast("Statik sürümde yeni kayıt açılmaz; hazır demo hesabıyla giriş yapabilirsiniz.", "info");
      return;
    }
    if (/cikis/.test(action)) { setUser(null); window.location.href = ROOT; return; }
    if (form.hasAttribute("data-phone-form")) { showPhone(form); return; }
    toast("Bu işlem statik sürümde kaydedilmez (canlı Flask sürümünde çalışır).", "info");
  }, true);

  /* ------------------------------------------------------------------ Başlıktaki oturum göstergesi */
  function renderHeader() {
    var actions = $(".header-actions");
    if (!actions) return;
    var auth = $$(".header-login, .header-register", actions);
    if (!auth.length) return; // sayfa sunucudan girişli gelmiş
    var user = getUser();
    if (!user) return;
    auth.forEach(function (el) { el.remove(); });
    var wrap = document.createElement("div");
    wrap.className = "demo-user";
    wrap.innerHTML =
      '<span class="avatar">' + escapeHtml(user.name.charAt(0).toUpperCase()) + "</span>" +
      '<a class="btn btn-ghost" href="' + ROOT + 'hesabim/">Hesabım</a>' +
      (user.role === "Yönetici" ? '<a class="btn btn-outline" href="' + ROOT + 'admin/">Yönetim</a>' : "") +
      '<button class="btn btn-outline" type="button" id="demo-logout">Çıkış</button>';
    actions.appendChild(wrap);
    var out = document.getElementById("demo-logout");
    if (out) out.addEventListener("click", function () { setUser(null); window.location.reload(); });
  }

  /* ------------------------------------------------------------------ Hesap sayfalarında demo notu */
  function demoNote() {
    var holder = $(".account-main") || $(".admin-main .container") || $(".admin-main");
    if (!holder) return;
    var note = document.createElement("div");
    note.className = "notice notice-info demo-note";
    note.innerHTML = "<span><strong>Demo sürüm:</strong> Bu sayfa örnek hesap verisiyle statik olarak yayınlanıyor; form işlemleri kaydedilmez. Tam işlev için projeyi Flask sunucusunda çalıştırın.</span>";
    holder.insertBefore(note, holder.firstChild);
  }

  document.addEventListener("DOMContentLoaded", function () {
    refreshFavs();
    renderHeader();
    demoNote();
  });

  window.StaticDemo = {
    toast: toast, tl: tl, timeAgo: timeAgo, escapeHtml: escapeHtml,
    isFav: isFav, applyFavState: applyFavState, refreshFavs: refreshFavs,
    getUser: getUser, setUser: setUser
  };
})();
