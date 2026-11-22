/* FRB Workshop 2027 — main.js(依存なし) */
(function () {
  "use strict";
  var root = document.documentElement;
  var script = document.currentScript || document.querySelector("script[data-ja-title]");

  /* ---- 言語切替 ---- */
  function setLang(l, persist) {
    root.dataset.lang = l;
    root.lang = l;
    document.querySelectorAll("[data-set-lang]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.setLang === l));
    });
    var t = script && script.getAttribute("data-" + l + "-title");
    if (t) document.title = t;
    var m = document.querySelector('meta[name="description"]');
    if (m && m.getAttribute("data-" + l)) m.setAttribute("content", m.getAttribute("data-" + l));
    if (persist) { try { localStorage.setItem("lang", l); } catch (e) {} }
  }
  document.querySelectorAll("[data-set-lang]").forEach(function (b) {
    b.addEventListener("click", function () { setLang(b.dataset.setLang, true); });
  });
  setLang(root.dataset.lang === "en" ? "en" : "ja", false);

  /* ---- メニュー ---- */
  var mb = document.getElementById("menu-btn"), menu = document.getElementById("menu");
  if (mb && menu) {
    function toggle(open) {
      menu.hidden = !open;
      mb.setAttribute("aria-expanded", String(open));
      document.body.style.overflow = open ? "hidden" : "";
    }
    mb.addEventListener("click", function () { toggle(menu.hidden); });
    menu.addEventListener("click", function (e) { if (e.target.closest("a")) toggle(false); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !menu.hidden) { toggle(false); mb.focus(); }
    });
  }

  /* ---- カルーセル ---- */
  var car = document.getElementById("carousel");
  if (car) {
    var prev = document.getElementById("car-prev"), next = document.getElementById("car-next");
    function step() { var c = car.querySelector(".rcard"); return c ? c.getBoundingClientRect().width + 20 : 320; }
    function upd() {
      prev.disabled = car.scrollLeft <= 4;
      next.disabled = car.scrollLeft + car.clientWidth >= car.scrollWidth - 4;
    }
    var rm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    prev.addEventListener("click", function () { car.scrollBy({ left: -step(), behavior: rm ? "auto" : "smooth" }); });
    next.addEventListener("click", function () { car.scrollBy({ left: step(), behavior: rm ? "auto" : "smooth" }); });
    car.addEventListener("scroll", upd, { passive: true });
    car.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { e.preventDefault(); next.click(); }
      if (e.key === "ArrowLeft") { e.preventDefault(); prev.click(); }
    });
    window.addEventListener("resize", upd);
    upd();
  }

  /* ---- プログラムのタブ ---- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.tabs [role="tab"]'));
  if (tabs.length) {
    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
      });
      if (focus) tab.focus();
      if (history.replaceState) history.replaceState(null, "", "#program-" + tab.id.replace("tab-", ""));
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(t, false); });
      t.addEventListener("keydown", function (e) {
        var k = e.key, n = tabs.length;
        if (k === "ArrowRight") { e.preventDefault(); select(tabs[(i + 1) % n], true); }
        if (k === "ArrowLeft") { e.preventDefault(); select(tabs[(i - 1 + n) % n], true); }
        if (k === "Home") { e.preventDefault(); select(tabs[0], true); }
        if (k === "End") { e.preventDefault(); select(tabs[n - 1], true); }
      });
    });
    var m = /^#program-(day\d)$/.exec(location.hash);
    var start = m && document.getElementById("tab-" + m[1]);
    select(start || tabs[0], false);
    if (m) { var el = document.getElementById("program"); if (el) el.scrollIntoView(); }
  }

  /* ---- カウントダウン(日程確定後のみ表示される) ---- */
  var cd = document.getElementById("countdown");
  if (cd) {
    var target = new Date(cd.dataset.start).getTime(), live = cd.querySelector(".cd-live");
    function tick() {
      var d = target - Date.now();
      if (d <= 0) { live.textContent = ""; return; }
      var days = Math.floor(d / 864e5), h = Math.floor(d % 864e5 / 36e5), mi = Math.floor(d % 36e5 / 6e4);
      live.textContent = days + "d " + String(h).padStart(2, "0") + "h " + String(mi).padStart(2, "0") + "m";
    }
    tick(); setInterval(tick, 60000);
  }

  /* ---- ヒーロー: 模擬ダイナミックスペクトル ----
     時間(横)×周波数(縦)の画像に、分散(到着時刻 ∝ 周波数^-2)したパルスを1本置く。
     実データではない。画面には「イラスト」の注記が出る。 */
  var cv = document.getElementById("spectrum");
  if (cv && cv.getContext) {
    var ctx = cv.getContext("2d");
    var CELL = 7, W, H, cols, rows, field, rafId;
    function rng(seed) { return function () { seed |= 0; seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
    function build() {
      var r = cv.getBoundingClientRect();
      W = Math.max(320, Math.floor(r.width)); H = Math.max(320, Math.floor(r.height));
      var dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      cv.width = W * dpr; cv.height = H * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      cols = Math.ceil(W / CELL); rows = Math.ceil(H / CELL);
      var rand = rng(20270217);
      field = new Float32Array(cols * rows);
      for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) {
        var n = rand() * rand(); // 低めに偏ったノイズ
        field[y * cols + x] = n * 0.55;
      }
      // 狭帯域の干渉(横縞)
      for (var k = 0; k < 6; k++) { var yy = Math.floor(rand() * rows); for (var x2 = 0; x2 < cols; x2++) field[yy * cols + x2] += 0.18 + rand() * 0.12; }
      // 分散パルス: 画面の右上寄りから左下へ(周波数が高いほど早い)
      var fMax = 1.0, fMin = 0.38;
      var x0 = cols * 0.32, span = cols * 0.55;
      for (var j = 0; j < rows; j++) {
        var f = fMax - (fMax - fMin) * (j / rows);
        var dx = (1 / (f * f) - 1 / (fMax * fMax)) / (1 / (fMin * fMin) - 1 / (fMax * fMax)) * span;
        var cx = x0 + dx, amp = 1.1 - 0.4 * (j / rows);
        for (var i = -5; i <= 5; i++) {
          var px = Math.round(cx) + i;
          if (px < 0 || px >= cols) continue;
          field[j * cols + px] += amp * Math.exp(-(i * i) / 5.5) * (0.75 + 0.25 * rand());
        }
      }
    }
    function color(v) {
      v = Math.max(0, Math.min(1, v));
      // 深いネイビー → ブルー → シアン → 白
      var r, g, b;
      if (v < 0.5) { var t = v / 0.5; r = 6 + t * 10; g = 11 + t * 70; b = 26 + t * 120; }
      else { var u = (v - 0.5) / 0.5; r = 16 + u * 230; g = 81 + u * 170; b = 146 + u * 100; }
      return "rgb(" + (r | 0) + "," + (g | 0) + "," + (b | 0) + ")";
    }
    function draw(upto) {
      ctx.fillStyle = "#060b1a"; ctx.fillRect(0, 0, W, H);
      var limit = Math.min(cols, upto);
      for (var y = 0; y < rows; y++) for (var x = 0; x < limit; x++) {
        var v = field[y * cols + x];
        if (v < 0.04) continue;
        ctx.fillStyle = color(v);
        ctx.fillRect(x * CELL, y * CELL, CELL - 1, CELL - 1);
      }
      // 文字の読みやすさのための暗い覆い(左下)
      var g = ctx.createLinearGradient(0, H * 0.25, 0, H);
      g.addColorStop(0, "rgba(6,11,26,0)"); g.addColorStop(1, "rgba(6,11,26,.82)");
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    }
    function run() {
      cancelAnimationFrame(rafId);
      build();
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) { draw(cols); return; }
      var t0 = null, dur = 1800;
      function frame(ts) {
        if (t0 === null) t0 = ts;
        var p = Math.min(1, (ts - t0) / dur), e = 1 - Math.pow(1 - p, 3);
        draw(Math.ceil(cols * e));
        if (p < 1) rafId = requestAnimationFrame(frame);
      }
      rafId = requestAnimationFrame(frame);
    }
    run();
    var rt; window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { build(); draw(cols); }, 200); });
  }
})();

/* 参加者一覧: endpoint(Google Apps Script)があれば、掲載に同意した人の氏名・所属を読み込む */
(function () {
  var box = document.getElementById("plist");
  if (!box || !box.dataset.endpoint || !window.fetch) return;
  var done = false;
  setTimeout(function () { done = true; }, 10000);
  fetch(box.dataset.endpoint, { cache: "no-store" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) {
      if (done || !d || !Array.isArray(d.participants) || !d.participants.length) return;
      var body = document.getElementById("p-body");
      body.textContent = "";
      d.participants.forEach(function (p) {
        var tr = document.createElement("tr"), th = document.createElement("th"), td = document.createElement("td");
        var tt = document.createElement("td");
        th.scope = "row"; th.textContent = String(p.name || ""); td.textContent = String(p.affiliation || ""); tt.textContent = String(p.title || "");
        tr.appendChild(th); tr.appendChild(td); tr.appendChild(tt); body.appendChild(tr);
      });
      document.getElementById("p-count").textContent = d.participants.length;
      document.getElementById("p-empty").hidden = true;
      document.getElementById("p-live").hidden = false;
    })
    .catch(function () { /* 失敗しても、ページに載っている一覧(または案内文)のまま */ });
})();
