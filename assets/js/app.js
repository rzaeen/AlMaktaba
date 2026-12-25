/* المكتبة العلمية — البحث والتصفية والواجهة (بلا اعتماديات خارجية) */
(function () {
  'use strict';

  var payload = window.ALMAKTABA;
  var grid = document.getElementById('cardsGrid');
  var emptyState = document.getElementById('emptyState');
  var loadMoreBtn = document.getElementById('loadMoreBtn');
  var resultsInfo = document.getElementById('resultsInfo');
  var chipsEl = document.getElementById('categoryChips');
  var searchInput = document.getElementById('searchInput');
  var clearSearch = document.getElementById('clearSearch');
  var sortSelect = document.getElementById('sortSelect');
  var resetBtn = document.getElementById('resetFilters');
  var themeBtn = document.getElementById('themeToggle');
  var toastEl = document.getElementById('toast');
  var PAGE = 24;
  var AR_DIGITS = '٠١٢٣٤٥٦٧٨٩';
  var MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];

  var state = { cat: 'all', q: '', sort: 'curated', limit: PAGE };
  var items = [];
  var categories = [];
  var catMap = {};
  var icons = { grid: 'grid', sparkles: 'sparkles', shield: 'shield', languages: 'languages', cpu: 'cpu', usb: 'usb', book: 'book', monitor: 'monitor' };
  var toastTimer = null;

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (ch) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch];
    });
  }
  function icon(name, cls) {
    return '<svg class="icon ' + (cls || '') + '" aria-hidden="true"><use href="#i-' + name + '"></use></svg>';
  }
  function ar(n) {
    return String(n).replace(/\d/g, function (d) { return AR_DIGITS[Number(d)]; });
  }
  function fmtNum(n) {
    return ar(Number(n || 0).toLocaleString('en-US').replace(/,/g, '٬'));
  }
  function norm(s) {
    return String(s == null ? '' : s)
      .toLowerCase()
      .replace(/[\u064B-\u065F\u0670\u0640\u06D6-\u06ED]/g, '')
      .replace(/[أإآٱ]/g, 'ا')
      .replace(/ى/g, 'ي')
      .replace(/ة/g, 'ه')
      .replace(/ؤ/g, 'و')
      .replace(/ئ/g, 'ي')
      .replace(/\s+/g, ' ')
      .trim();
  }
  function normalizeForSearch(s) {
    // إزالة التشكيل مع إبقاء الهمزات للتطابق العربي المرن
    return norm(s);
  }
  function formatDate(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    if (!m) return '';
    return ar(Number(m[3])) + ' ' + MONTHS[Number(m[2]) - 1] + ' ' + ar(m[1]);
  }
  function showToast(msg, ms) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, ms || 2200);
  }

  // ===== الثيم =====
  function applyTheme(theme, persist) {
    document.documentElement.setAttribute('data-theme', theme);
    if (persist) { try { localStorage.setItem('almaktaba_theme', theme); } catch (e) {} }
    var dark = theme === 'dark';
    if (themeBtn) {
      themeBtn.setAttribute('aria-label', dark ? 'تبديل الوضع الفاتح' : 'تبديل الوضع الليلي');
      themeBtn.setAttribute('title', dark ? 'الوضع الفاتح' : 'الوضع الليلي');
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', dark ? '#0b151d' : '#122B3E');
  }
  (function initTheme() {
    var saved = null;
    try { saved = localStorage.getItem('almaktaba_theme'); } catch (e) {}
    var dark = saved ? saved === 'dark' : (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    applyTheme(dark ? 'dark' : 'light', false);
  })();
  if (themeBtn) themeBtn.addEventListener('click', function () {
    applyTheme(document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true);
  });

  // ===== البحث والتصفية =====
  function matchesQuery(item, q) {
    if (!q) return true;
    var tokens = norm(q).split(' ').filter(Boolean);
    if (!tokens.length) return true;
    for (var i = 0; i < tokens.length; i++) {
      if (item._hay.indexOf(tokens[i]) === -1) return false;
    }
    return true;
  }

  function filtered() {
    var out = items.filter(function (it) {
      return (state.cat === 'all' || it.category === state.cat) && matchesQuery(it, state.q);
    });
    var s = state.sort;
    out.sort(function (a, b) {
      if (s === 'stars') return (b.stars - a.stars) || a.title.localeCompare(b.title, 'ar');
      if (s === 'updated') return String(b.pushed_at).localeCompare(String(a.pushed_at));
      if (s === 'title') return a.title.localeCompare(b.title, 'ar');
      // ترتيب مختار بعناية: المميز أولًا ثم النجوم ثم العنوان
      if (a.featured !== b.featured) return a.featured ? -1 : 1;
      if (s === 'curated' && a.category === 'mine' && b.category !== 'mine') return -1;
      if (s === 'curated' && b.category === 'mine' && a.category !== 'mine') return 1;
      return (b.stars - a.stars) || a.title.localeCompare(b.title, 'ar');
    });
    return out;
  }

  // ===== بناء الواجهة =====
  function renderHero() {
    var total = items.length;
    var inAcc = items.filter(function (x) { return x.in_account; }).length;
    var catCount = categories.filter(function (c) { return c.id !== 'all'; }).length;
    var statsEl = document.getElementById('heroStats');
    if (statsEl) {
      statsEl.innerHTML =
        '<div class="hero-stat"><strong>' + ar(total) + '</strong><small>مشروعًا موثقًا</small></div>' +
        '<div class="hero-stat"><strong>' + ar(inAcc) + '</strong><small>في حسابك على GitHub</small></div>' +
        '<div class="hero-stat"><strong>' + ar(catCount) + '</strong><small>أقسام معرفية</small></div>';
    }
    var shelf = document.getElementById('featuredShelf');
    if (shelf) {
      var pinned = items.filter(function (x) { return x.category === 'mine' && x.featured; });
      if (!pinned.length) pinned = items.filter(function (x) { return x.category === 'mine'; }).slice(0, 3);
      shelf.innerHTML = pinned.slice(0, 3).map(function (x) {
        var href = x.site_url || x.repo_url;
        return '<a class="shelf-item" href="' + esc(href) + '"' + (x.site_url ? ' target="_blank" rel="noopener"' : ' target="_blank" rel="noopener"') + '>' +
          '<span class="shelf-ico">' + icon('book') + '</span>' +
          '<span style="min-width:0"><strong>' + esc(x.title.split('—')[0].trim()) + '</strong><small>' + esc(x.desc) + '</small></span>' +
          '<span class="shelf-arrow">' + icon('external') + '</span>' +
        '</a>';
      }).join('');
    }
    var footerMeta = document.getElementById('footerMeta');
    if (footerMeta) {
      footerMeta.textContent = 'بيانات GitHub محدّثة في ' + formatDate(payload.generated_at) + ' • ' + ar(total) + ' مشروعًا موثقًا، منها ' + ar(inAcc) + ' في حسابك.';
    }
  }

  function renderChips() {
    if (!chipsEl) return;
    var total = items.length;
    var counts = { all: total };
    items.forEach(function (x) { counts[x.category] = (counts[x.category] || 0) + 1; });
    chipsEl.innerHTML = categories.map(function (c) {
      var pressed = state.cat === c.id ? 'true' : 'false';
      return '<button type="button" class="chip" data-cat="' + esc(c.id) + '" aria-pressed="' + pressed + '">' +
        icon(icons[c.icon] || 'grid') +
        '<span>' + esc(c.title) + '</span>' +
        '<span class="chip-count">' + ar(counts[c.id] || 0) + '</span>' +
      '</button>';
    }).join('');
    $all('.chip', chipsEl).forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.cat = btn.getAttribute('data-cat');
        state.limit = PAGE;
        renderChips();
        renderList();
      });
    });
  }

  function setCategory(cat, q) {
    state.cat = cat;
    state.q = q || '';
    if (searchInput) searchInput.value = state.q;
    if (clearSearch) clearSearch.hidden = !state.q;
    state.limit = PAGE;
    renderChips();
    renderList();
  }

  function cardHTML(x) {
    var cat = catMap[x.category] || { title: x.category, icon: 'grid' };
    var badge = '';
    if (x.own) {
      badge = '<span class="account-badge own">' + icon('check') + ' مشروعك</span>';
    } else if (x.in_account) {
      badge = '<a class="account-badge fork" href="' + esc(x.account_url) + '" target="_blank" rel="noopener" title="نسخة Fork في حسابك">' + icon('check') + ' نسخة في حسابك</a>';
    }
    var tags = (x.tags || []).slice(0, 3).map(function (t) { return '<span class="tag">' + esc(t) + '</span>'; }).join('');
    var meta = '<span class="meta-item meta-stars" title="عدد النجوم على GitHub">' + icon('star') + ' ' + fmtNum(x.stars) + '</span>' +
      '<span class="meta-item meta-license" title="الترخيص">' + esc(x.license) + '</span>' +
      (x.language ? '<span class="meta-item" title="لغة البرمجة">' + esc(x.language) + '</span>' : '') +
      (x.archived ? '<span class="meta-item">مؤرشف</span>' : '');
    var actions = '<a class="btn btn-outline btn-sm btn-repo" href="' + esc(x.repo_url) + '" target="_blank" rel="noopener">' + icon('github') + ' GitHub</a>';
    if (x.site_url) {
      actions += '<a class="btn btn-soft btn-sm" href="' + esc(x.site_url) + '" target="_blank" rel="noopener">' + icon('external') + ' الموقع</a>';
    }
    var ethics = x.ethics
      ? '<div class="ethics-line">' + icon('shield') + '<span>للتعلم والاختبار الأمني المصرح به فقط.</span></div>'
      : '';
    return '<article class="project-card" data-cat="' + esc(x.category) + '">' +
      '<div class="card-top">' +
        '<span class="cat-badge">' + icon(icons[cat.icon] || 'grid') + esc(cat.title) + '</span>' +
        badge +
      '</div>' +
      '<h3 class="card-title">' + esc(x.title) + '</h3>' +
      '<div class="repo-path" dir="ltr" title="' + esc(x.full_name) + '">' + esc(x.full_name) + '</div>' +
      '<p class="card-desc">' + esc(x.desc) + '</p>' +
      (tags ? '<div class="card-tags">' + tags + '</div>' : '') +
      ethics +
      '<div class="card-foot">' +
        '<div class="card-meta">' + meta + '</div>' +
        '<div class="card-actions">' + actions + '</div>' +
      '</div>' +
    '</article>';
  }

  function renderList() {
    if (!grid) return;
    var list = filtered();
    var total = list.length;
    var shown = list.slice(0, state.limit);

    if (resultsInfo) {
      var parts = ['عرض <strong>' + ar(shown.length) + '</strong> من <strong>' + ar(total) + '</strong> مشروعًا'];
      if (state.cat !== 'all') {
        var c = catMap[state.cat];
        if (c) parts.push('في قسم «' + esc(c.title) + '»');
      }
      if (state.q.trim()) parts.push('للبحث عن «' + esc(state.q.trim()) + '»');
      resultsInfo.innerHTML = parts.join(' ');
    }

    if (!total) {
      grid.innerHTML = '';
      grid.hidden = true;
      if (emptyState) emptyState.hidden = false;
      if (loadMoreBtn) loadMoreBtn.hidden = true;
      return;
    }
    grid.hidden = false;
    if (emptyState) emptyState.hidden = true;
    grid.innerHTML = shown.map(cardHTML).join('');

    if (loadMoreBtn) {
      var rest = total - shown.length;
      if (rest > 0) {
        loadMoreBtn.hidden = false;
        loadMoreBtn.textContent = 'عرض المزيد (' + ar(rest) + ' متبقيًا)';
      } else {
        loadMoreBtn.hidden = true;
      }
    }
  }

  function resetAll() {
    state.cat = 'all';
    state.q = '';
    state.sort = 'curated';
    state.limit = PAGE;
    if (searchInput) searchInput.value = '';
    if (clearSearch) clearSearch.hidden = true;
    if (sortSelect) sortSelect.value = 'curated';
    renderChips();
    renderList();
  }

  function bindEvents() {
    if (searchInput) {
      searchInput.addEventListener('input', function () {
        state.q = searchInput.value;
        state.limit = PAGE;
        if (clearSearch) clearSearch.hidden = !state.q;
        renderList();
      });
      searchInput.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && searchInput.value) {
          e.preventDefault();
          searchInput.value = '';
          state.q = '';
          if (clearSearch) clearSearch.hidden = true;
          state.limit = PAGE;
          renderList();
        }
      });
    }
    if (clearSearch) {
      clearSearch.addEventListener('click', function () {
        if (searchInput) { searchInput.value = ''; searchInput.focus(); }
        state.q = '';
        state.limit = PAGE;
        clearSearch.hidden = true;
        renderList();
      });
    }
    if (sortSelect) {
      sortSelect.addEventListener('change', function () {
        state.sort = sortSelect.value;
        state.limit = PAGE;
        renderList();
      });
    }
    if (loadMoreBtn) {
      loadMoreBtn.addEventListener('click', function () {
        state.limit += PAGE;
        renderList();
      });
    }
    if (resetBtn) resetBtn.addEventListener('click', resetAll);
    $all('.qp-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        setCategory(btn.getAttribute('data-path'), btn.getAttribute('data-q') || '');
        var browse = document.getElementById('browse');
        if (browse && browse.scrollIntoView) browse.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
    document.addEventListener('keydown', function (e) {
      var tag = (e.target && e.target.tagName) || '';
      var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(tag);
      if (e.key === '/' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) {
        e.preventDefault();
        if (searchInput) { searchInput.focus(); searchInput.select(); }
      }
    });
  }

  function init() {
    if (!payload || !Array.isArray(payload.items)) {
      if (grid) grid.innerHTML = '<div class="empty-state" style="grid-column:1/-1"><h3>تعذّر تحميل الفهرس</h3><p>ملف البيانات <code>data/catalog.js</code> غير موجود. أعد توليده عبر <code>python tools/fetch_catalog.py</code>.</p></div>';
      return;
    }
    categories = payload.categories || [];
    categories.forEach(function (c) { catMap[c.id] = c; });
    items = payload.items.map(function (x) {
      var cat = catMap[x.category] || { title: '' };
      var hay = normalizeForSearch([x.title, x.desc, x.tags ? x.tags.join(' ') : '', x.full_name, x.name, x.language || '', x.license || '', x.description_en || '', cat.title].join(' '));
      return Object.assign({}, x, { _hay: hay });
    });
    renderHero();
    renderChips();
    bindEvents();
    renderList();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
