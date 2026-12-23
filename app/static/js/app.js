/* İlanPazar — arayüz etkileşimleri (bağımlılık yok) */
(function () {
  "use strict";

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  var csrfMeta = $('meta[name="csrf-token"]');
  var CSRF = csrfMeta ? csrfMeta.getAttribute("content") : "";
  var loginUrl = ($('meta[name="login-url"]') || {}).content || "/giris";
  var page = document.body.getAttribute("data-page") || "";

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

  /* ------------------------------------------------------------------ Fetch */
  function postForm(url, formData, opts) {
    opts = opts || {};
    var headers = { "X-Requested-With": "fetch", "X-CSRF-Token": CSRF };
    if (!(formData instanceof FormData)) {
      headers["Content-Type"] = "application/json";
      formData = JSON.stringify(formData || {});
    }
    return fetch(url, {
      method: "POST",
      body: formData,
      headers: headers,
      credentials: "same-origin"
    }).then(function (res) {
      return res.json().catch(function () { return {}; }).then(function (data) {
        return { ok: res.ok, status: res.status, data: data };
      });
    });
  }

  function redirectToLogin() {
    var next = window.location.pathname + window.location.search;
    window.location.href = loginUrl + "?next=" + encodeURIComponent(next);
  }

  /* ------------------------------------------------------------------ Flash */
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-dismiss]");
    if (btn) {
      var flash = btn.closest(".flash");
      if (flash) flash.remove();
    }
  });

  /* ------------------------------------------------- Details: dışına tıklayınca kapan */
  document.addEventListener("click", function (e) {
    $$("details.mega-wrap[open], details.user-menu[open]").forEach(function (d) {
      if (!d.contains(e.target)) d.removeAttribute("open");
    });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      $$("details.mega-wrap[open], details.user-menu[open]").forEach(function (d) { d.removeAttribute("open"); });
    }
  });

  /* ------------------------------------------------------------------ Favoriler */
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

  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-fav]");
    if (!btn) return;
    e.preventDefault();
    if (btn.dataset.busy === "1") return;
    btn.dataset.busy = "1";
    btn.disabled = true;

    postForm("/ilan/" + encodeURIComponent(btn.dataset.fav) + "/favori", {}).then(function (r) {
      if (r.status === 401 && r.data && r.data.login) {
        redirectToLogin();
        return;
      }
      if (!r.ok || !r.data.ok) {
        toast((r.data && r.data.message) || "İşlem tamamlanamadı.", "error");
        return;
      }
      var active = !!r.data.favorited;
      applyFavState(btn, active);
      toast(r.data.message || (active ? "Favorilere eklendi." : "Favorilerden çıkarıldı."), active ? "success" : "");

      // Ana menüdeki favori sayacını güncelle
      var fm = $(".user-menu a[href$='/favoriler'] .menu-count");
      if (fm && typeof r.data.count === "number") fm.textContent = r.data.count;

      // Favoriler sayfasındaysak kartı listeden kaldır
      if (page === "favorites" && !active) {
        var card = btn.closest(".listing-card");
        if (card) {
          card.style.transition = "opacity .2s, transform .2s";
          card.style.opacity = "0";
          card.style.transform = "scale(.96)";
          setTimeout(function () {
            card.remove();
            var grid = $("#fav-grid");
            if (grid && !grid.querySelector(".listing-card")) window.location.reload();
          }, 200);
        }
      }
    }).catch(function () {
      toast("Bağlantı hatası. Lütfen tekrar deneyin.", "error");
    }).finally(function () {
      btn.dataset.busy = "";
      btn.disabled = false;
    });
  });

  /* ------------------------------------------------------------------ Telefon göster */
  $$("[data-phone-form]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var btn = form.querySelector("button[type=submit]");
      var box = $("#seller-phone");
      if (btn) btn.disabled = true;
      postForm(form.dataset.url, form).then(function (r) {
        if (r.status === 401) { redirectToLogin(); return; }
        if (!r.ok || !r.data.ok) {
          toast((r.data && r.data.message) || "Telefon numarası alınamadı.", "error");
          if (btn) btn.disabled = false;
          return;
        }
        if (box) {
          box.textContent = r.data.phone;
          box.hidden = false;
        }
        form.hidden = true;
        if (box) {
          box.setAttribute("tabindex", "-1");
          box.focus({ preventScroll: true });
        }
      }).catch(function () {
        toast("Bağlantı hatası. Lütfen tekrar deneyin.", "error");
        if (btn) btn.disabled = false;
      });
    });
  });

  $$("[data-reveal-phone]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var shown = btn.getAttribute("data-revealed") === "1";
      var label = btn.querySelector("span");
      if (shown) {
        btn.setAttribute("data-revealed", "0");
        if (label) label.textContent = "Telefonu Göster";
      } else {
        btn.setAttribute("data-revealed", "1");
        if (label) label.textContent = btn.dataset.revealPhone;
      }
    });
  });

  /* ------------------------------------------------------------------ Galeri */
  $$("[data-gallery]").forEach(function (gal) {
    var main = gal.querySelector("#gallery-main-img");
    var count = gal.querySelector("[data-gallery-count]");
    var thumbs = $$("[data-gallery-thumb]", gal);
    var prev = gal.querySelector("[data-gallery-prev]");
    var next = gal.querySelector("[data-gallery-next]");
    if (!main || thumbs.length < 2) return;
    var index = 0;

    function show(i) {
      index = (i + thumbs.length) % thumbs.length;
      var t = thumbs[index];
      main.src = t.dataset.src;
      main.alt = main.alt.replace(/fotoğraf \d+/, "fotoğraf " + (index + 1));
      thumbs.forEach(function (th, k) { th.classList.toggle("is-active", k === index); });
      if (count) count.textContent = (index + 1) + " / " + thumbs.length;
    }
    thumbs.forEach(function (t, k) {
      t.addEventListener("click", function () { show(k); });
    });
    if (prev) prev.addEventListener("click", function () { show(index - 1); });
    if (next) next.addEventListener("click", function () { show(index + 1); });
    gal.setAttribute("tabindex", "0");
    gal.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { e.preventDefault(); show(index - 1); }
      if (e.key === "ArrowRight") { e.preventDefault(); show(index + 1); }
    });
  });

  /* ------------------------------------------------------------------ İlçe doldurma */
  var districtsDataEl = $("#districts-data");
  var districtsData = null;
  if (districtsDataEl) {
    try { districtsData = JSON.parse(districtsDataEl.textContent); } catch (err) { districtsData = null; }
  }
  function fillDistricts(citySelect, target, selected) {
    if (!target) return;
    var cityId = citySelect.value;
    var placeholder = target.dataset.placeholder || (target.id === "filter-district" ? "Tüm ilçeler" : "İlçe seçin (isteğe bağlı)");
    function render(list) {
      target.innerHTML = "";
      var first = document.createElement("option");
      first.value = "";
      first.textContent = placeholder;
      target.appendChild(first);
      (list || []).forEach(function (d) {
        var o = document.createElement("option");
        o.value = String(d.id);
        o.textContent = d.name;
        if (selected && String(selected) === String(d.id)) o.selected = true;
        target.appendChild(o);
      });
    }
    if (!cityId) { render([]); return; }
    if (districtsData && districtsData[cityId]) {
      render(districtsData[cityId]);
      return;
    }
    fetch("/api/ilceler/" + encodeURIComponent(cityId), { headers: { "X-Requested-With": "fetch" } })
      .then(function (r) { return r.json(); })
      .then(function (d) { render(d.districts || []); })
      .catch(function () { render([]); });
  }
  $$("[data-district-target]").forEach(function (sel) {
    var target = $(sel.dataset.districtTarget);
    if (!target) return;
    var selected = sel.dataset.selectedDistrict || "";
    // İlk yüklemede sunucudan gelen seçenekler zaten basılı; yalnızca seçimi koru
    sel.addEventListener("change", function () {
      selected = "";
      fillDistricts(sel, target, "");
    });
    sel.dataset.selectedDistrict = selected;
  });

  /* ------------------------------------------------------------------ Otomatik gönder */
  $$("[data-autosubmit]").forEach(function (el) {
    el.addEventListener("change", function () {
      if (el.form) el.form.submit();
    });
  });

  /* ------------------------------------------------------------------ Onay isteyen formlar */
  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (form.matches && form.matches("[data-confirm]")) {
      if (!window.confirm(form.getAttribute("data-confirm"))) e.preventDefault();
    }
  }, true);

  /* ------------------------------------------------------------------ Bağlantı kopyala */
  $$("[data-copy-url]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var url = btn.dataset.copyUrl || window.location.href;
      function done() { toast("İlan bağlantısı kopyalandı.", "success"); }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(done, function () { window.prompt("Bağlantıyı kopyalayın:", url); });
      } else {
        window.prompt("Bağlantıyı kopyalayın:", url);
      }
    });
  });

  /* ------------------------------------------------------------------ Fotoğraf yükleme önizleme */
  var photoInput = $("#photo-input");
  var previewBox = $("#photo-preview");
  if (photoInput && previewBox) {
    var maxFiles = parseInt(photoInput.dataset.max, 10) || 8;
    var selectedFiles = [];
    var fileError = null;

    // Düzenleme sayfasında kaldırılmak üzere işaretlenen mevcut fotoğraflar yer açmaz
    var existingCount = function () {
      var boxes = $$(".existing-photo input[type=checkbox]", previewBox.closest("form") || document);
      if (!boxes.length) return parseInt(photoInput.dataset.existing, 10) || 0;
      return boxes.filter(function (cb) { return !cb.checked; }).length;
    };

    var syncInput = function () {
      if (typeof DataTransfer === "undefined") return;
      var dt = new DataTransfer();
      selectedFiles.forEach(function (f) { dt.items.add(f); });
      photoInput.files = dt.files;
    };

    var renderPreview = function () {
      previewBox.innerHTML = "";
      var room = Math.max(0, maxFiles - existingCount() - selectedFiles.length);
      if (fileError) {
        var w = document.createElement("div");
        w.className = "preview-warn";
        w.textContent = fileError;
        previewBox.appendChild(w);
        fileError = null;
      }
      if (selectedFiles.length > room) {
        var w2 = document.createElement("div");
        w2.className = "preview-warn";
        w2.textContent = "En fazla " + maxFiles + " fotoğraf yükleyebilirsiniz. Fazla olanlar çıkarıldı.";
        previewBox.appendChild(w2);
        selectedFiles = selectedFiles.slice(0, room);
        syncInput();
      }
      selectedFiles.forEach(function (file, i) {
        var item = document.createElement("div");
        item.className = "preview-item";
        var img = document.createElement("img");
        img.alt = "Seçilen fotoğraf " + (i + 1);
        img.src = URL.createObjectURL(file);
        img.onload = function () { URL.revokeObjectURL(img.src); };
        var meta = document.createElement("div");
        meta.className = "preview-meta";
        var name = document.createElement("span");
        name.textContent = file.name;
        var size = document.createElement("span");
        size.textContent = (file.size / 1024 / 1024).toFixed(1).replace(".", ",") + " MB";
        meta.appendChild(name);
        meta.appendChild(size);
        var rm = document.createElement("button");
        rm.type = "button";
        rm.className = "preview-remove";
        rm.setAttribute("aria-label", "Fotoğrafı kaldır");
        rm.innerHTML = '<svg class="icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>';
        rm.addEventListener("click", function () {
          selectedFiles.splice(i, 1);
          syncInput();
          renderPreview();
        });
        item.appendChild(img);
        item.appendChild(meta);
        item.appendChild(rm);
        previewBox.appendChild(item);
      });
    };

    var addFiles = function (list) {
      var room = Math.max(0, maxFiles - existingCount() - selectedFiles.length);
      var incoming = Array.prototype.slice.call(list || []);
      var accepted = [];
      incoming.forEach(function (f) {
        var isImage = /^image\/(jpeg|png|webp)$/i.test(f.type);
        if (!isImage) {
          fileError = "Yalnızca JPG, PNG ve WEBP formatındaki fotoğraflar yüklenebilir.";
          return;
        }
        if (f.size > 6 * 1024 * 1024) {
          fileError = "“" + f.name + "” 6 MB sınırını aşıyor ve eklenmedi.";
          return;
        }
        accepted.push(f);
      });
      if (accepted.length > room) {
        fileError = "En fazla " + maxFiles + " fotoğraf ekleyebilirsiniz. Fazla fotoğraflar eklenmedi.";
        accepted = accepted.slice(0, room);
      }
      selectedFiles = selectedFiles.concat(accepted);
      syncInput();
      renderPreview();
    };

    photoInput.addEventListener("change", function () {
      addFiles(photoInput.files);
    });

    var dz = $("#dropzone");
    if (dz) {
      ["dragenter", "dragover"].forEach(function (ev) {
        dz.addEventListener(ev, function (e) { e.preventDefault(); dz.classList.add("is-drag"); });
      });
      ["dragleave", "drop"].forEach(function (ev) {
        dz.addEventListener(ev, function (e) { e.preventDefault(); dz.classList.remove("is-drag"); });
      });
      dz.addEventListener("drop", function (e) {
        if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
          addFiles(e.dataTransfer.files);
        }
      });
    }

    // Mevcut fotoğraflarda "Kaldır" işaretini görselleştir; kaldırılan fotoğraf yeni yükleme için yer açar
    $$(".existing-photo input[type=checkbox]").forEach(function (cb) {
      cb.addEventListener("change", function () {
        cb.closest(".existing-photo").classList.toggle("is-removed", cb.checked);
        renderPreview();
      });
    });

    // Gönderim öncesi temel kontrol (tarayıcı doğrulaması kapalı olabilir)
    var form = $("#listing-form");
    if (form) {
      form.addEventListener("submit", function (e) {
        if (form.dataset.submitting === "1") { e.preventDefault(); return; }
        // Hatalıysa formu göndermeye devam et; sunucu ayrıntılı mesaj döner.
        form.dataset.submitting = "1";
        var sb = $("#submit-btn");
        if (sb) setTimeout(function () { sb.disabled = true; }, 0);
      });
    }
  }

  /* ------------------------------------------------------------------ Karakter sayaçları */
  var countEls = $$("[data-count]");
  if (countEls.length) {
    var updateCounts = function (el) {
      var target = document.querySelector('[data-count-for="' + el.id + '"]');
      if (!target) return;
      var max = el.getAttribute("maxlength");
      target.textContent = el.value.length + (max ? " / " + max + " karakter" : " karakter");
      target.classList.toggle("is-over", !!(max && el.value.length > parseInt(max, 10)));
    };
    countEls.forEach(function (el) {
      updateCounts(el);
      el.addEventListener("input", function () { updateCounts(el); });
    });
  }

  /* ------------------------------------------------------------------ Sohbet: en alta kaydır */
  var chatBody = $("#chat-body");
  if (chatBody) chatBody.scrollTop = chatBody.scrollHeight;

  /* ------------------------------------------------------------------ Mobilde filtreleri kapat */
  var filters = $("#filters");
  if (filters && window.matchMedia && window.matchMedia("(max-width: 900px)").matches) {
    filters.removeAttribute("open");
  }
})();
