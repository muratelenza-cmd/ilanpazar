/* İlanPazar statik sürümü: /ara sayfasında sunucusuz arama ve filtreleme.
   Veri, sayfaya gömülü #static-data JSON'undan okunur. */
(function () {
  "use strict";

  var dataEl = document.getElementById("static-data");
  if (!dataEl) return;
  var DATA = JSON.parse(dataEl.textContent);
  var ROOT = window.SITE_ROOT || "./";
  var SD = window.StaticDemo || {};
  var esc = SD.escapeHtml || function (s) { return String(s == null ? "" : s); };
  var PER = 12;

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  var CAT = {}, CITY = {};
  DATA.categories.forEach(function (c) { CAT[c.id] = c; });
  DATA.cities.forEach(function (c) { CITY[c.id] = c; });

  var params = new URLSearchParams(window.location.search);

  /* ------------------------------------------------------------------ İkonlar */
  var ICONS = {
    heart: '<path d="M12 20.5S3.5 15.5 3.5 9.3A4.8 4.8 0 0 1 12 6.2a4.8 4.8 0 0 1 8.5 3.1c0 6.2-8.5 11.2-8.5 11.2Z"/>',
    heart_fill: '<path fill="currentColor" d="M12 20.5S3.5 15.5 3.5 9.3A4.8 4.8 0 0 1 12 6.2a4.8 4.8 0 0 1 8.5 3.1c0 6.2-8.5 11.2-8.5 11.2Z"/>',
    "map-pin": '<path d="M12 21s7-6 7-11.2A7 7 0 0 0 5 9.8C5 15 12 21 12 21Z"/><circle cx="12" cy="9.8" r="2.5"/>',
    clock: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    crown: '<path d="M4 18h16M4.5 15.5 3 7.5l5 3.5 4-6 4 6 5-3.5-1.5 8H4.5Z"/>',
    bolt: '<path fill="currentColor" d="M13.5 2 5 13.5h6l-1 8.5 9-12h-6.2l.7-8Z"/>',
    image: '<rect x="3" y="4.5" width="18" height="15" rx="2"/><circle cx="8.5" cy="9.5" r="1.6"/><path d="m4 17 5-5 4 4 2.5-2.5L20 18"/>',
    "chevron-left": '<path d="m15 6-6 6 6 6"/>',
    "chevron-right": '<path d="m9 6 6 6-6 6"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20.5 20.5-4.2-4.2"/>',
    x: '<path d="M6 6l12 12M18 6 6 18"/>'
  };
  function icon(name, size) {
    return '<svg class="icon" width="' + size + '" height="' + size + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
      'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' +
      (ICONS[name] || "") + "</svg>";
  }

  /* ------------------------------------------------------------------ Yardımcılar */
  var FOLD = { "ç": "c", "ğ": "g", "ı": "i", "ö": "o", "ş": "s", "ü": "u", "â": "a", "î": "i", "û": "u" };
  function fold(text) {
    return String(text == null ? "" : text).toLowerCase()
      .replace(/[çğıöşüâîû]/g, function (ch) { return FOLD[ch] || ch; })
      .replace(/[\u0300-\u036f]/g, "");
  }
  function thumb(name) { return name && name.indexOf("l_") === 0 ? "t_" + name.slice(2) : name; }
  function chainIds(catId) {
    var ids = {}, cur = CAT[catId];
    while (cur) { ids[cur.id] = true; cur = CAT[cur.parent]; }
    return ids;
  }
  function descendants(catId) {
    var ids = {}, stack = [Number(catId)];
    while (stack.length) {
      var cur = stack.pop();
      if (ids[cur]) continue;
      ids[cur] = true;
      DATA.categories.forEach(function (c) { if (c.parent === cur) stack.push(c.id); });
    }
    return ids;
  }
  function attrDefs(catId) {
    var chain = chainIds(catId);
    return DATA.attrs.filter(function (a) {
      return chain[a.cat] && a.filterable && (a.type === "select" || a.type === "number");
    }).sort(function (a, b) { return (a.sort - b.sort) || (a.id - b.id); });
  }

  /* ------------------------------------------------------------------ Filtreleme */
  function currentFilters() {
    var catId = parseInt(params.get("cat") || "0", 10) || 0;
    var defs = catId ? attrDefs(catId) : [];
    var attrSel = {}, attrRange = {};
    defs.forEach(function (a) {
      if (a.type === "select") {
        var v = params.get("attr_" + a.key);
        if (v && a.options.indexOf(v) !== -1) attrSel[a.key] = v;
      } else {
        var lo = parseFloat(params.get("attr_" + a.key + "_min"));
        var hi = parseFloat(params.get("attr_" + a.key + "_max"));
        if (!isNaN(lo) || !isNaN(hi)) attrRange[a.key] = [isNaN(lo) ? null : lo, isNaN(hi) ? null : hi];
      }
    });
    return {
      catId: catId, defs: defs, attrSel: attrSel, attrRange: attrRange,
      ids: catId ? descendants(catId) : null,
      city: parseInt(params.get("city") || "0", 10) || 0,
      district: parseInt(params.get("district") || "0", 10) || 0,
      priceMin: parseFloat(params.get("price_min")),
      priceMax: parseFloat(params.get("price_max")),
      tokens: params.get("q") ? fold(params.get("q")).split(/\s+/).filter(Boolean).slice(0, 6) : []
    };
  }

  function filterItems() {
    var f = currentFilters();
    return DATA.listings.filter(function (l) {
      if (f.ids && !f.ids[l.cat]) return false;
      if (f.city && l.city !== f.city) return false;
      if (f.district && l.district !== f.district) return false;
      if (!isNaN(f.priceMin) && l.price < f.priceMin) return false;
      if (!isNaN(f.priceMax) && l.price > f.priceMax) return false;
      for (var i = 0; i < f.tokens.length; i++) {
        if (String(l.st).indexOf(f.tokens[i]) === -1) return false;
      }
      var key;
      for (key in f.attrSel) {
        if (String(l.attrs[key] == null ? "" : l.attrs[key]) !== f.attrSel[key]) return false;
      }
      for (key in f.attrRange) {
        var raw = l.attrs[key];
        if (raw == null || raw === "") return false;
        var num = parseFloat(String(raw).replace(",", "."));
        if (isNaN(num)) return false;
        if (f.attrRange[key][0] != null && num < f.attrRange[key][0]) return false;
        if (f.attrRange[key][1] != null && num > f.attrRange[key][1]) return false;
      }
      return true;
    });
  }

  function sortItems(items) {
    var sort = params.get("sort") || "default";
    var stamp = function (l) { return l.bumped || l.created || ""; };
    return items.slice().sort(function (a, b) {
      if (sort === "price_asc") return a.price - b.price || b.id - a.id;
      if (sort === "price_desc") return b.price - a.price || b.id - a.id;
      if (sort === "date_desc") return stamp(b) < stamp(a) ? -1 : stamp(b) > stamp(a) ? 1 : b.id - a.id;
      if (a.featured !== b.featured) return b.featured - a.featured;
      if (stamp(a) !== stamp(b)) return stamp(a) < stamp(b) ? 1 : -1;
      return b.id - a.id;
    });
  }

  /* ------------------------------------------------------------------ Kart / sayfalama */
  function card(item) {
    var url = ROOT + "ilan/" + item.id + "/";
    var cover = item.cover ? ROOT + "static/uploads/" + thumb(item.cover) : "";
    var badges = "";
    if (item.featured) badges += '<span class="badge badge-featured">' + icon("crown", 13) + " Vitrin</span>";
    if (item.urgent) badges += '<span class="badge badge-urgent">' + icon("bolt", 12) + " Acil</span>";
    var fav = SD.isFav ? SD.isFav(item.id) : false;
    return '<article class="card listing-card" data-listing="' + item.id + '">' +
      '<a class="card-media" href="' + url + '" aria-label="' + esc(item.title) + '">' +
      (cover
        ? '<img src="' + cover + '" alt="' + esc(item.title) + '" loading="lazy" width="480" height="360">'
        : '<span class="card-noimg">' + icon("image", 36) + "</span>") +
      '<span class="card-badges">' + badges + "</span></a>" +
      '<button type="button" class="fav-btn' + (fav ? " is-active" : "") + '" data-fav="' + item.id + '" aria-pressed="' + fav + '" aria-label="Favorilere ekle veya çıkar" title="Favorilere ekle">' +
      '<span class="fav-off">' + icon("heart", 19) + "</span>" +
      '<span class="fav-on">' + icon("heart_fill", 19) + "</span></button>" +
      '<div class="card-body"><div class="card-cat">' + esc(item.cat_name) + "</div>" +
      '<h3 class="card-title"><a href="' + url + '">' + esc(item.title) + "</a></h3>" +
      '<div class="card-loc">' + icon("map-pin", 14) + "<span>" + esc(item.city_name) +
      (item.district_name ? " · " + esc(item.district_name) : "") + "</span></div>" +
      '<div class="card-foot"><span class="card-price">' + SD.tl(item.price) + "</span>" +
      '<span class="card-time">' + icon("clock", 13) + " " + SD.timeAgo(item.created) + "</span></div></div></article>";
  }

  function pageHref(page) {
    var q = new URLSearchParams(params.toString());
    q.set("page", page);
    return "ara.html?" + q.toString();
  }
  function pageLink(page, label, aria) {
    return '<a class="page-btn" data-page="' + page + '" href="' + esc(pageHref(page)) + '"' +
      (aria ? ' aria-label="' + aria + '"' : "") + ">" + label + "</a>";
  }
  function paginationHtml(page, pages) {
    if (pages <= 1) return "";
    var nums = [];
    for (var p = Math.max(1, page - 2); p <= Math.min(pages, page + 2); p++) nums.push(p);
    var html = '<nav class="pagination" aria-label="Sayfalar">';
    html += page > 1 ? pageLink(page - 1, icon("chevron-left", 17), "Önceki sayfa")
      : '<span class="page-btn is-disabled" aria-hidden="true">' + icon("chevron-left", 17) + "</span>";
    if (nums[0] > 1) {
      html += pageLink(1, "1");
      if (nums[0] > 2) html += '<span class="page-gap">…</span>';
    }
    nums.forEach(function (n) {
      html += n === page ? '<span class="page-btn is-active" aria-current="page">' + n + "</span>" : pageLink(n, String(n));
    });
    if (nums[nums.length - 1] < pages) {
      if (nums[nums.length - 1] < pages - 1) html += '<span class="page-gap">…</span>';
      html += pageLink(pages, String(pages));
    }
    html += page < pages ? pageLink(page + 1, icon("chevron-right", 17), "Sonraki sayfa")
      : '<span class="page-btn is-disabled" aria-hidden="true">' + icon("chevron-right", 17) + "</span>";
    return html + "</nav>";
  }

  /* ------------------------------------------------------------------ Çipler */
  function chip(label, removeKeys) {
    return '<span class="chip">' + esc(label) + ' <a class="chip-x" href="#" data-remove="' + esc(removeKeys) +
      '" aria-label="Filtreyi kaldır">' + icon("x", 13) + "</a></span>";
  }
  function chipsHtml() {
    var out = [], f = currentFilters();
    if (params.get("q")) out.push(chip("“" + params.get("q") + "”", "q"));
    if (f.catId && CAT[f.catId]) out.push(chip(CAT[f.catId].name, "cat"));
    if (f.city && CITY[f.city]) out.push(chip(CITY[f.city].name, "city"));
    if (f.district) {
      var dEl = document.getElementById("filter-district");
      var opt = dEl && dEl.querySelector('option[value="' + f.district + '"]');
      out.push(chip(opt ? opt.textContent : "İlçe", "district"));
    }
    if (!isNaN(f.priceMin)) out.push(chip("Min. " + SD.tl(f.priceMin), "price_min"));
    if (!isNaN(f.priceMax)) out.push(chip("Maks. " + SD.tl(f.priceMax), "price_max"));
    f.defs.forEach(function (a) {
      if (f.attrSel[a.key]) out.push(chip(a.label + ": " + f.attrSel[a.key], "attr_" + a.key));
      if (f.attrRange[a.key]) {
        var lo = f.attrRange[a.key][0], hi = f.attrRange[a.key][1];
        var text = lo != null && hi != null ? lo + " – " + hi : lo != null ? "≥ " + lo : "≤ " + hi;
        out.push(chip(a.label + ": " + text, "attr_" + a.key + "_min,attr_" + a.key + "_max"));
      }
    });
    return out.join("") + (out.length ? '<a class="chip-clear" href="ara.html">Tümünü temizle</a>' : "");
  }

  /* ------------------------------------------------------------------ Form senkronu */
  function setSelect(id, value) {
    var el = document.getElementById(id);
    if (el) el.value = value == null ? "" : String(value);
  }
  function fillDistrict(selected) {
    var citySel = document.getElementById("filter-city");
    var distSel = document.getElementById("filter-district");
    if (!citySel || !distSel) return;
    var distData = null;
    var dEl = document.getElementById("districts-data");
    if (dEl) { try { distData = JSON.parse(dEl.textContent); } catch (e) { distData = null; } }
    var list = (distData && distData[citySel.value]) || [];
    distSel.innerHTML = '<option value="">Tüm ilçeler</option>' + list.map(function (d) {
      return '<option value="' + d.id + '"' + (String(selected) === String(d.id) ? " selected" : "") + ">" + esc(d.name) + "</option>";
    }).join("");
  }
  function syncForm() {
    var q = $("#filter-form [name=q]");
    if (q) q.value = params.get("q") || "";
    setSelect("filter-city", params.get("city") || "");
    fillDistrict(params.get("district") || "");
    var pmin = $("#filter-form [name=price_min]"), pmax = $("#filter-form [name=price_max]");
    if (pmin) pmin.value = params.get("price_min") || "";
    if (pmax) pmax.value = params.get("price_max") || "";
    var sort = $("#sort-select");
    if (sort) sort.value = params.get("sort") || "default";
  }

  /* ------------------------------------------------------------------ Özellik filtreleri */
  var attrGroup = null, attrFields = null;
  function ensureAttrGroup() {
    attrGroup = document.getElementById("js-attr-group");
    attrFields = document.getElementById("js-attr-fields");
    if (attrGroup || !filterForm) return;
    var groups = $$(".filter-group", filterForm);
    var priceGroup = groups.filter(function (g) { return /Fiyat aralığı/.test(g.textContent); })[0];
    if (!priceGroup) return;
    priceGroup.insertAdjacentHTML("afterend",
      '<div class="filter-group" id="js-attr-group" hidden><h3>Kategori özellikleri</h3><div id="js-attr-fields"></div></div>');
    attrGroup = document.getElementById("js-attr-group");
    attrFields = document.getElementById("js-attr-fields");
  }
  function renderAttrFilters() {
    if (!attrGroup || !attrFields) return;
    var catId = parseInt(params.get("cat") || "0", 10) || 0;
    var defs = catId ? attrDefs(catId) : [];
    attrGroup.hidden = !defs.length;
    attrFields.innerHTML = defs.map(function (a) {
      if (a.type === "select") {
        var cur = params.get("attr_" + a.key) || "";
        return '<div class="attr-filter"><label for="js-f-' + a.key + '">' + esc(a.label) + "</label>" +
          '<select class="input" name="attr_' + a.key + '" id="js-f-' + a.key + '"><option value="">Tümü</option>' +
          (a.options || []).map(function (o) {
            return '<option value="' + esc(o) + '"' + (o === cur ? " selected" : "") + ">" + esc(o) + "</option>";
          }).join("") + "</select></div>";
      }
      var lo = params.get("attr_" + a.key + "_min") || "", hi = params.get("attr_" + a.key + "_max") || "";
      return '<div class="attr-filter"><label>' + esc(a.label) + '</label><div class="range-row">' +
        '<input class="input" type="number" step="any" min="0" name="attr_' + a.key + '_min" placeholder="En az" value="' + esc(lo) + '" aria-label="' + esc(a.label) + ' en az">' +
        "<span>–</span>" +
        '<input class="input" type="number" step="any" min="0" name="attr_' + a.key + '_max" placeholder="En çok" value="' + esc(hi) + '" aria-label="' + esc(a.label) + ' en çok"></div>' +
        (a.unit ? '<span class="hint">Birim: ' + esc(a.unit) + "</span>" : "") + "</div>";
    }).join("");
  }

  /* ------------------------------------------------------------------ Çizim */
  var results = $(".results");
  var grid = results ? $(".grid.grid-3", results) : null;
  var countEl = $(".results-count");
  var chipsEl = $(".chip-row");
  var titleEl = $(".search-head h1");
  var subEl = $(".search-head p");
  var filterForm = document.getElementById("filter-form");
  var sortForm = $(".sort-form");

  function renderSubcats() {
    var catId = parseInt(params.get("cat") || "0", 10) || 0;
    var bar = $(".subcat-bar");
    var subs = catId ? DATA.categories.filter(function (c) {
      return c.parent === catId && c.active;
    }).sort(function (a, b) { return (a.sort - b.sort) || (a.id - b.id); }) : [];
    if (!subs.length) { if (bar) bar.remove(); return; }
    if (!bar) {
      bar = document.createElement("div");
      bar.className = "subcat-bar";
      var head = $(".search-head");
      if (head) head.insertAdjacentElement("afterend", bar); else return;
    }
    bar.innerHTML = '<span class="subcat-label">Alt kategoriler:</span>' + subs.map(function (c) {
      return '<a class="chip chip-plain" href="ara.html?cat=' + c.id + '">' + esc(c.name) + "</a>";
    }).join("");
  }

  function render() {
    if (!results) return;
    var items = sortItems(filterItems());
    var total = items.length;
    var pages = Math.max(1, Math.ceil(total / PER));
    var page = Math.min(Math.max(1, parseInt(params.get("page") || "1", 10) || 1), pages);
    var slice = items.slice((page - 1) * PER, page * PER);

    var catId = parseInt(params.get("cat") || "0", 10) || 0;
    var title = CAT[catId] ? CAT[catId].name + " ilanları"
      : params.get("q") ? "“" + params.get("q") + "” için ilanlar"
        : CITY[parseInt(params.get("city") || "0", 10)] ? CITY[parseInt(params.get("city") || "0", 10)].name + " ilanları"
          : "Tüm ilanlar";
    if (titleEl) titleEl.textContent = title;
    document.title = title + " — İlanPazar";
    if (subEl) {
      var city = CITY[parseInt(params.get("city") || "0", 10)];
      subEl.textContent = total + " ilan bulundu" + (city ? " · " + city.name : "");
    }
    if (countEl) {
      countEl.innerHTML = "<strong>" + total + "</strong> ilan listeleniyor" +
        (pages > 1 ? " · Sayfa " + page + " / " + pages : "");
    }

    if (!grid) {
      grid = document.createElement("div");
      grid.className = "grid grid-3";
      var emptyBox = $(".empty", results);
      if (emptyBox) emptyBox.remove();
      results.insertBefore(grid, results.querySelector(".pagination"));
    }
    renderSubcats();
    grid.innerHTML = slice.length
      ? slice.map(card).join("")
      : '<div class="empty" style="grid-column:1/-1"><span class="empty-icon">' + icon("search", 32) + "</span>" +
        "<h3>Aradığınız kriterlere uygun ilan bulunamadı</h3>" +
        "<p>Filtreleri gevşetmeyi ya da farklı kelimelerle aramayı deneyin.</p>" +
        '<div class="empty-actions"><a class="btn btn-navy" href="ara.html">Tüm ilanlara göz at</a></div></div>';

    var oldPag = results.querySelector(".pagination");
    if (oldPag) oldPag.remove();
    if (pages > 1) results.insertAdjacentHTML("beforeend", paginationHtml(page, pages));

    if (!chipsEl) {
      chipsEl = document.createElement("div");
      chipsEl.className = "chip-row";
      var bar = $(".results-bar");
      if (bar) bar.insertAdjacentElement("afterend", chipsEl);
      else results.insertBefore(chipsEl, results.firstChild);
    }
    chipsEl.innerHTML = chipsHtml();
    chipsEl.hidden = !chipsEl.innerHTML;
    if (SD.refreshFavs) SD.refreshFavs(grid);
  }

  function updateParams(next) {
    params = next;
    var qs = params.toString();
    try { history.replaceState(null, "", "ara.html" + (qs ? "?" + qs : "")); } catch (e) { /* file:// */ }
    syncForm();
    renderAttrFilters();
    render();
  }
  function paramsFromForm(form) {
    var next = new URLSearchParams();
    new FormData(form).forEach(function (value, key) {
      if (value !== "" && value != null) next.append(key, value);
    });
    // Formda alanı olmayan ama adreste duran filtreleri koru (ör. kategori bağlantısıyla seçilmiş cat)
    ["cat"].forEach(function (key) {
      if (params.get(key) && !next.get(key)) next.set(key, params.get(key));
    });
    if (params.get("sort") && params.get("sort") !== "default") next.set("sort", params.get("sort"));
    return next;
  }

  if (filterForm) {
    ensureAttrGroup();
    filterForm.addEventListener("submit", function (e) {
      e.preventDefault();
      updateParams(paramsFromForm(filterForm));
    });
  }
  if (sortForm) {
    sortForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var next = new URLSearchParams(params.toString());
      var sel = $("#sort-select");
      if (sel && sel.value && sel.value !== "default") next.set("sort", sel.value); else next.delete("sort");
      next.delete("page");
      updateParams(next);
    });
  }
  document.addEventListener("click", function (e) {
    var pageBtn = e.target.closest("[data-page]");
    if (pageBtn) {
      e.preventDefault();
      var next = new URLSearchParams(params.toString());
      next.set("page", pageBtn.getAttribute("data-page"));
      updateParams(next);
      if (results) results.scrollIntoView({ behavior: "smooth", block: "start" });
      return;
    }
    var rm = e.target.closest("[data-remove]");
    if (rm) {
      e.preventDefault();
      var reset = new URLSearchParams(params.toString());
      rm.getAttribute("data-remove").split(",").forEach(function (key) { reset.delete(key); });
      reset.delete("page");
      updateParams(reset);
    }
  });

  /* İlk yükleme */
  syncForm();
  ensureAttrGroup();
  renderAttrFilters();
  render();
})();
