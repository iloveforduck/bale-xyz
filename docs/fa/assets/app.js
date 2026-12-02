/* ===================================================================
   bale xyz — documentation runtime
   Plain ES2017, no dependencies, works offline from file://
   =================================================================== */
(function () {
  "use strict";

  var html = document.documentElement;
  var SITE = "bale xyz";

  /* ---------------- theme ---------------- */
  var THEME_KEY = "balexyz-theme";

  function applyTheme(theme) {
    html.setAttribute("data-theme", theme);
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#0e1116" : "#ffffff");
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.setAttribute("aria-label", theme === "dark" ? "Switch to light theme" : "Switch to dark theme");
      btn.innerHTML = theme === "dark" ? SUN : MOON;
    });
  }

  var MOON =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
  var SUN =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';

  function initTheme() {
    var stored = null;
    try { stored = localStorage.getItem(THEME_KEY); } catch (e) {}
    if (!stored) {
      stored = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
        ? "dark" : "light";
    }
    applyTheme(stored);
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = html.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(next);
        try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
      });
    });
  }

  /* ---------------- sidebar (mobile) ---------------- */
  function initSidebar() {
    var sidebar = document.querySelector(".sidebar");
    var menuBtn = document.querySelector("[data-menu-toggle]");
    if (!sidebar || !menuBtn) return;

    var scrim = document.createElement("div");
    scrim.className = "scrim";
    document.body.appendChild(scrim);

    function close() {
      sidebar.classList.remove("open");
      scrim.classList.remove("show");
    }
    function toggle() {
      var open = !sidebar.classList.contains("open");
      sidebar.classList.toggle("open", open);
      scrim.classList.toggle("show", open);
    }
    menuBtn.addEventListener("click", toggle);
    scrim.addEventListener("click", close);
    sidebar.addEventListener("click", function (e) {
      if (e.target.tagName === "A" && window.innerWidth <= 1024) close();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { close(); hideSearch(); }
    });
  }

  /* ---------------- copy buttons ---------------- */
  function initCopyButtons() {
    var rtl = document.documentElement.getAttribute("dir") === "rtl";
    var copyLabel = rtl ? "کپی" : "Copy";
    var doneLabel = rtl ? "کپی شد" : "Copied";

    document.querySelectorAll("pre").forEach(function (pre) {
      var btn = document.createElement("button");
      btn.className = "copy-btn";
      btn.type = "button";
      btn.textContent = copyLabel;
      btn.addEventListener("click", function () {
        var code = pre.querySelector("code");
        var text = (code ? code.textContent : pre.textContent) || "";
        var done = function () {
          btn.textContent = doneLabel;
          btn.classList.add("done");
          setTimeout(function () {
            btn.textContent = copyLabel;
            btn.classList.remove("done");
          }, 1600);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () { fallback(text, done); });
        } else {
          fallback(text, done);
        }
      });
      pre.appendChild(btn);
    });

    function fallback(text, done) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); done(); } catch (e) {}
      document.body.removeChild(ta);
    }
  }

  /* ---------------- in-page TOC ---------------- */
  function initToc() {
    var toc = document.querySelector(".toc");
    if (!toc) return;
    var headings = document.querySelectorAll(".content h2[id], .content h3[id]");
    if (!headings.length) return;

    headings.forEach(function (h) {
      var a = document.createElement("a");
      a.href = "#" + h.id;
      a.textContent = h.textContent.replace(/¶$/, "").trim();
      a.className = "lvl" + h.tagName[1];
      toc.appendChild(a);
    });

    var links = toc.querySelectorAll("a");
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          links.forEach(function (l) {
            l.classList.toggle("active", l.getAttribute("href") === "#" + entry.target.id);
          });
        });
      },
      { rootMargin: "-70px 0px -72% 0px", threshold: 0 }
    );
    headings.forEach(function (h) { observer.observe(h); });
  }

  /* ---------------- search ---------------- */
  var INDEX = null;
  var resultsEl = null;
  var inputEl = null;
  var cursor = -1;

  /* The search index lives next to the page's own folder, so the Persian
     pages read the Persian index and the English pages the English one. */
  var INDEX_URL = "assets/search-index.json";

  function loadIndex() {
    if (INDEX) return Promise.resolve(INDEX);
    return fetch(INDEX_URL, { cache: "no-store" })
      .then(function (r) { return r.json(); })
      .then(function (data) { INDEX = data; return data; })
      .catch(function () { INDEX = []; return INDEX; });
  }

  function hideSearch() {
    if (resultsEl) resultsEl.classList.remove("open");
    cursor = -1;
  }

  function renderResults(items, query) {
    if (!resultsEl) return;
    if (!items.length) {
      resultsEl.innerHTML = '<div class="empty">' + noResultsText(query) + "</div>";
    } else {
      resultsEl.innerHTML = items
        .slice(0, 12)
        .map(function (it, i) {
          return (
            '<a href="' + it.href + '" data-i="' + i + '">' + highlight(it.title, query) +
            "<span>" + escapeHtml(it.section || "") + "</span></a>"
          );
        })
        .join("");
    }
    resultsEl.classList.add("open");
    cursor = -1;
  }

  function noResultsText(query) {
    var rtl = document.documentElement.getAttribute("dir") === "rtl";
    var msg = rtl ? "نتیجه‌ای برای “" : "No results for “";
    var tail = rtl ? "” پیدا نشد" : "”";
    return escapeHtml(msg) + escapeHtml(query) + escapeHtml(tail);
  }

  function highlight(text, query) {
    var q = query.trim().split(/\s+/).filter(Boolean);
    var out = escapeHtml(text);
    q.forEach(function (term) {
      var re = new RegExp("(" + escapeRegex(term) + ")", "gi");
      out = out.replace(re, "<mark>$1</mark>");
    });
    return out;
  }

  function escapeRegex(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function score(item, q) {
    var title = item.title.toLowerCase();
    var body = (item.body || "").toLowerCase();
    var s = 0;
    if (title === q) s += 100;
    if (title.indexOf(q) === 0) s += 55;
    if (title.indexOf(q) > -1) s += 30;
    if (item.href.indexOf(q) > -1) s += 12;
    if (body.indexOf(q) > -1) s += 8;
    return s;
  }

  function initSearch() {
    inputEl = document.querySelector("[data-search-input]");
    resultsEl = document.querySelector("[data-search-results]");
    if (!inputEl || !resultsEl) return;

    inputEl.addEventListener("focus", function () { loadIndex(); });
    inputEl.addEventListener("input", function () {
      var q = inputEl.value.trim().toLowerCase();
      if (!q) { hideSearch(); return; }
      loadIndex().then(function (data) {
        var hits = data
          .map(function (it) { return { it: it, s: score(it, q) }; })
          .filter(function (h) { return h.s > 0; })
          .sort(function (a, b) { return b.s - a.s; })
          .map(function (h) { return h.it; });
        renderResults(hits, q);
      });
    });

    inputEl.addEventListener("keydown", function (e) {
      var links = resultsEl.querySelectorAll("a");
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (!links.length) return;
        cursor += e.key === "ArrowDown" ? 1 : -1;
        if (cursor < 0) cursor = links.length - 1;
        if (cursor >= links.length) cursor = 0;
        links.forEach(function (l, i) { l.classList.toggle("sel", i === cursor); });
        links[cursor].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter") {
        if (cursor >= 0 && links[cursor]) { window.location.href = links[cursor].href; }
        else if (links.length) { window.location.href = links[0].href; }
      } else if (e.key === "Escape") {
        hideSearch();
        inputEl.blur();
      }
    });

    document.addEventListener("click", function (e) {
      if (!resultsEl.contains(e.target) && e.target !== inputEl) hideSearch();
    });

    // "/" focuses search, like the big doc sites
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && !/^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) {
        e.preventDefault();
        inputEl.focus();
      }
    });
  }

  /* ---------------- syntax highlighting (tiny, regex-based) ---------------- */
  var PY_KW = /\b(async|await|def|class|return|if|elif|else|for|while|try|except|finally|with|as|import|from|pass|raise|yield|lambda|not|and|or|in|is|None|True|False|global|nonlocal|assert|del|break|continue)\b/g;

  function highlightCode() {
    document.querySelectorAll("pre code").forEach(function (code) {
      if (code.dataset.hl) return;
      code.dataset.hl = "1";
      var text = code.textContent;

      // Split out strings and comments first so keywords inside them are safe.
      var parts = [];
      var re = /("""[\s\S]*?"""|'''[\s\S]*?'''|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*'|#[^\n]*)/g;
      var last = 0, m;
      while ((m = re.exec(text)) !== null) {
        parts.push({ t: text.slice(last, m.index), c: null });
        parts.push({ t: m[0], c: m[0][0] === "#" ? "tok-com" : "tok-str" });
        last = m.index + m[0].length;
      }
      parts.push({ t: text.slice(last), c: null });

      var out = parts.map(function (p) {
        var escaped = escapeHtml(p.t);
        if (p.c) return '<span class="' + p.c + '">' + escaped + "</span>";
        escaped = escaped.replace(/\b(\d+(?:\.\d+)?)\b/g, '<span class="tok-num">$1</span>');
        escaped = escaped.replace(PY_KW, '<span class="tok-key">$1</span>');
        return escaped;
      });
      code.innerHTML = out.join("");
    });
  }

  /* ---------------- active nav link ---------------- */
  function initActiveNav() {
    var here = window.location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll(".nav a").forEach(function (a) {
      var href = a.getAttribute("href") || "";
      var target = href.split("%23")[0].split("#")[0].split("?")[0].split("/").pop();
      if (target === here) a.classList.add("active");
    });
  }

  /* ---------------- boot ---------------- */
  function boot() {
    initTheme();
    initSidebar();
    initCopyButtons();
    initToc();
    initSearch();
    initActiveNav();
    highlightCode();
    var y = document.querySelector("[data-year]");
    if (y) y.textContent = new Date().getFullYear();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
