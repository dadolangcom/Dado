// Fernhill Ops — the app. Plain DOM, no framework.
//
// Performance notes: the message list is a fixed pool of row elements (one
// per page slot) built once; filtering, sorting, paging and state changes
// only rewrite the text and classes that changed. Nothing re-renders the
// whole app; each view renders its own parts when they change.
'use strict';

(function () {
  const D = DATA;
  const ME = D.ME;

  // ── tiny helpers ──────────────────────────────────────────────────────────
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function byId(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function attr(e, name) { return e.getAttribute(name); }
  // Text for HTML markup (lists built with innerHTML).
  const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return ESC[c]; }); }
  function setText(e, t) { if (e.textContent !== t) e.textContent = t; }
  function toggle(e, cls, on) { if (e.classList.contains(cls) !== on) e.classList.toggle(cls, on); }
  function show(e, on) { if (e.hidden === on) e.hidden = !on; }
  function clear(e) { while (e.firstChild) e.removeChild(e.firstChild); }
  function initials(name) {
    const parts = String(name).trim().split(/\s+/);
    const a = parts[0] ? parts[0][0] : '?';
    const b = parts.length > 1 ? parts[parts.length - 1][0] : '';
    return (a + b).toUpperCase();
  }
  function fmtNum(n) {
    const s = String(Math.round(n));
    let out = '';
    for (let i = 0; i < s.length; i++) {
      if (i > 0 && (s.length - i) % 3 === 0) out += ',';
      out += s[i];
    }
    return out;
  }
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  function fmtTime(d) {
    let h = d.getHours();
    const m = d.getMinutes();
    const ap = h < 12 ? 'AM' : 'PM';
    h = h % 12; if (h === 0) h = 12;
    return h + ':' + (m < 10 ? '0' : '') + m + ' ' + ap;
  }
  const NOW_D = new Date(D.NOW);
  function sameDay(a, b) { return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate(); }
  function fmtShort(ts) {
    const d = new Date(ts);
    if (sameDay(d, NOW_D)) return fmtTime(d);
    const y = new Date(D.NOW - 86400000);
    if (sameDay(d, y)) return 'Yesterday';
    return MONTHS[d.getMonth()] + ' ' + d.getDate();
  }
  function fmtLong(ts) {
    const d = new Date(ts);
    return DAYS[d.getDay()] + ', ' + MONTHS[d.getMonth()] + ' ' + d.getDate() + ', ' + fmtTime(d);
  }
  // The app's clock: the fixed "now" plus the page's running time, so that
  // "Draft saved at 9:43 AM" moves on but every run is the same.
  function nowTs() { return D.NOW + Math.floor(performance.now()); }
  const EMAIL_RE = /^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]+$/;
  function splitAddrs(v) { return String(v).split(/[,;]/).map(function (s) { return s.trim(); }).filter(function (s) { return s.length > 0; }); }
  const LABEL_NAME = {};
  D.LABELS.forEach(function (l) { LABEL_NAME[l.id] = l.name; });

  // ── toast ─────────────────────────────────────────────────────────────────
  // It slides in and out with transitions (app.css .toast / .is-in): shown,
  // its out-state style is computed (a layout read) before .is-in is added
  // so the transition has a start; leaving, .is-in goes and `transitionend`
  // hides it (a timer does if no transition runs).
  const toastEl = byId('toast');
  let toastTimer = 0;
  let toastUndo = null;
  function toastIn() {
    if (toastEl.hidden) {
      show(toastEl, true);
      void toastEl.offsetWidth;
    }
    toastEl.removeAttribute('data-left');
    toggle(toastEl, 'is-in', true);
  }
  function toastGone(how) {
    if (toastEl.hidden || toastEl.classList.contains('is-in')) return;
    show(toastEl, false);
    toastEl.setAttribute('data-left', how);
  }
  function toastOut() {
    if (toastEl.hidden || !toastEl.classList.contains('is-in')) return;
    toggle(toastEl, 'is-in', false);
    setTimeout(function () { toastGone('timer'); }, 1008);
  }
  toastEl.addEventListener('transitionend', function (e) {
    if (e.target === toastEl && e.propertyName === 'opacity') toastGone('transitionend');
  });
  function toast(msg, opts) {
    opts = opts || {};
    setText(byId('toast-text'), msg);
    setText(byId('toast-ico'), opts.error ? '!' : '✓');
    toggle(toastEl, 'is-error', !!opts.error);
    toastUndo = opts.undo || null;
    show(byId('toast-undo'), !!toastUndo);
    toastIn();
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastOut(); toastUndo = null; toastTimer = 0; }, opts.ms || 4000);
  }
  byId('toast-undo').addEventListener('click', function () {
    const u = toastUndo;
    toastOut();
    if (toastTimer) { clearTimeout(toastTimer); toastTimer = 0; }
    toastUndo = null;
    if (u) u();
  });

  // ── loading ───────────────────────────────────────────────────────────────
  // The app's data is local, but views load as if it came from a server: a
  // load is a timer (LOAD_MS; virtual time in the scripted sessions), and
  // while one runs the view shows skeletons, spinners and the top progress
  // bar (unless `quiet`: the Insights chart has its own spinner).
  const LOAD_MS = 640;
  const loadbarEl = byId('loadbar');
  let loadsRunning = 0;
  function load(done, quiet) {
    if (!quiet) { loadsRunning++; show(loadbarEl, true); }
    setTimeout(function () {
      if (!quiet && --loadsRunning === 0) show(loadbarEl, false);
      done();
    }, LOAD_MS);
  }
  // A skeleton block (app.css .sk) with optional width / height.
  function sk(cls, w, h) {
    const e = el('div', 'sk ' + cls);
    if (w) e.style.width = w;
    if (h) e.style.height = h;
    return e;
  }
  // Placeholder rows for the message list (mail) or the directory (contacts).
  const SKEL_W = ['38%', '52%', '44%', '60%', '35%', '48%', '56%', '41%', '50%', '46%'];
  const SKEL_W2 = ['64%', '78%', '58%', '82%', '70%', '61%', '75%', '67%'];
  function fillSkeletonRows(list, contact) {
    if (list.firstChild) return;
    const n = contact ? 9 : 8;
    for (let i = 0; i < n; i++) {
      const row = el('div', 'skel-row' + (contact ? ' skel-contact' : ''));
      if (!contact) row.appendChild(sk('sk-mark'));
      row.appendChild(sk('sk-circle'));
      const main = el('div', 'skel-main');
      if (contact) {
        main.appendChild(sk('sk-line', SKEL_W[i % 10]));
        main.appendChild(sk('sk-small', SKEL_W[(i + 4) % 10]));
      } else {
        const top = el('div', 'skel-top');
        top.appendChild(sk('sk-line', SKEL_W[i % 10]));
        top.appendChild(sk('sk-small', '44px'));
        main.appendChild(top);
        main.appendChild(sk('sk-line', SKEL_W2[i % 8]));
        main.appendChild(sk('sk-small', '88%'));
      }
      row.appendChild(main);
      list.appendChild(row);
    }
  }

  // ── confirm dialog ────────────────────────────────────────────────────────
  const confirmEl = byId('confirm');
  let confirmYes = null;
  let confirmReturn = null;
  function confirmBox(title, text, okLabel, yes) {
    setText(byId('confirm-title'), title);
    setText(byId('confirm-text'), text);
    setText(byId('confirm-ok'), okLabel);
    confirmYes = yes;
    confirmReturn = document.activeElement;
    show(confirmEl, true);
    byId('confirm-cancel').focus();
  }
  function closeConfirm(ok) {
    show(confirmEl, false);
    const y = confirmYes;
    confirmYes = null;
    if (ok && y) y();
    else if (confirmReturn && confirmReturn.focus) confirmReturn.focus();
  }
  byId('confirm-cancel').addEventListener('click', function () { closeConfirm(false); });
  byId('confirm-ok').addEventListener('click', function () { closeConfirm(true); });
  confirmEl.addEventListener('click', function (e) { if (e.target === confirmEl) closeConfirm(false); });

  // ── field validation helpers ──────────────────────────────────────────────
  function errorElFor(input) {
    const desc = attr(input, 'aria-describedby');
    if (desc) {
      const ids = desc.split(' ');
      for (let i = 0; i < ids.length; i++) {
        const e = byId(ids[i]);
        if (e && e.classList.contains('field-error')) return e;
      }
    }
    const f = input.closest('.field');
    return f ? $('.field-error', f) : null;
  }
  function setError(input, msg) {
    const e = errorElFor(input);
    toggle(input, 'is-invalid', !!msg);
    if (msg) input.setAttribute('aria-invalid', 'true'); else input.removeAttribute('aria-invalid');
    if (e) { setText(e, msg || ''); show(e, !!msg); }
    return !msg;
  }

  // ── views ─────────────────────────────────────────────────────────────────
  const VIEWS = ['overview', 'insights', 'mail', 'compose', 'contacts', 'settings'];
  const state = {
    view: '',
    folder: 'inbox',
    query: '',
    sort: 'new',
    page: 0,
    pageSize: 50,
    openId: 0,
    cursor: -1,
    density: 'comfortable',
  };

  function go(view) {
    if (view === state.view) return;
    if (state.view === 'compose' && view !== 'compose') autosaveDraft();
    state.view = view;
    VIEWS.forEach(function (v) { show(byId('view-' + v), v === view); });
    $$('.nav [data-view]').forEach(function (b) { toggle(b, 'is-on', attr(b, 'data-view') === view); });
    $$('#folders .nav-item, .nav-labels .nav-item').forEach(function (b) {
      toggle(b, 'is-on', view === 'mail' && attr(b, 'data-folder') === state.folder);
    });
    closeMenu();
    closeRowMenu();
    if (view === 'overview') renderOverviewOnce();
    if (view === 'insights') openInsights();
    if (view === 'mail') renderList();
    if (view === 'contacts') renderContacts();
  }
  $$('.nav [data-view]').forEach(function (b) {
    b.addEventListener('click', function () { go(attr(b, 'data-view')); });
  });

  // ══ Overview ═════════════════════════════════════════════════════════════
  let overviewBuilt = false;
  function renderOverviewOnce() {
    if (overviewBuilt) return;
    overviewBuilt = true;
    // The figures (KPIs and the chart) load; the rest is here at once.
    figuresSkeleton();
    load(renderPeriod);
    renderGoals();
    renderTasks();
    renderActivity();
  }

  // Skeleton KPI cards and grey bars while the figures load.
  const SKEL_BARS = ['46%', '64%', '38%', '72%', '58%', '30%', '50%'];
  function figuresSkeleton() {
    const k = byId('kpis');
    clear(k);
    for (let i = 0; i < 4; i++) {
      const c = el('div', 'card kpi kpi-skel');
      c.appendChild(sk('sk-line sk-name'));
      c.appendChild(sk('sk-value'));
      c.appendChild(sk('sk-foot'));
      k.appendChild(c);
    }
    const chart = byId('chart');
    clear(chart);
    toggle(chart, 'is-loading', true);
    const g = el('div', 'grid-line is-base');
    g.style.bottom = '24px';
    chart.appendChild(g);
    const bars = el('div', 'bars');
    SKEL_BARS.forEach(function (h) {
      const col = el('div', 'bar-col');
      col.appendChild(sk('sk-bar', '', h));
      bars.appendChild(col);
    });
    chart.appendChild(bars);
    setText(byId('chart-meta'), '');
  }

  function renderPeriod() {
    const p = D.PERIODS[byId('period').value] || D.PERIODS['7d'];
    const k = byId('kpis');
    clear(k);
    p.kpis.forEach(function (x) {
      const c = el('div', 'card kpi');
      c.appendChild(el('div', 'kpi-name', x.name));
      c.appendChild(el('div', 'kpi-value', x.value));
      const f = el('div', 'kpi-foot');
      f.appendChild(el('span', 'delta ' + (x.good ? 'delta-good' : 'delta-bad'), (x.up ? '↑ ' : '↓ ') + x.delta.replace(/^[+−-]/, '')));
      f.appendChild(el('span', '', x.note));
      c.appendChild(f);
      k.appendChild(c);
    });
    renderChart(p);
  }

  function niceMax(v) {
    const pow = Math.pow(10, Math.floor(Math.log(v) / Math.LN10));
    // Steps whose quarters are whole numbers (the scale has four gridlines).
    const steps = [1, 2, 3, 4, 5, 6, 8, 10];
    for (let i = 0; i < steps.length; i++) if (steps[i] * pow >= v) return steps[i] * pow;
    return 10 * pow;
  }

  function renderChart(p) {
    setText(byId('chart-title'), p.chartTitle);
    const chart = byId('chart');
    clear(chart);
    toggle(chart, 'is-loading', false);
    let max = 0, total = 0, peak = 0;
    p.bars.forEach(function (b, i) { total += b[1]; if (b[1] > max) { max = b[1]; peak = i; } });
    const top = niceMax(max * 1.08);
    for (let i = 0; i <= 4; i++) {
      const g = el('div', 'grid-line' + (i === 0 ? ' is-base' : ''));
      // bottom offset: the plot area is the chart minus its 24px axis band.
      g.style.bottom = 'calc(24px + (100% - 24px) * ' + (i / 4) + ')';
      g.appendChild(el('span', 'grid-label', fmtNum(top * i / 4)));
      chart.appendChild(g);
    }
    const bars = el('div', 'bars');
    p.bars.forEach(function (b, i) {
      const col = el('div', 'bar-col');
      const pct = Math.max(1, (b[1] / top) * 100);
      const tip = el('div', 'bar-tip', fmtNum(b[1]));
      tip.style.bottom = 'calc(' + pct + '% + 6px)';
      col.appendChild(tip);
      const bar = el('div', 'bar');
      bar.style.height = pct.toFixed(2) + '%';
      bar.setAttribute('title', b[0] + ': ' + fmtNum(b[1]));
      col.appendChild(bar);
      col.appendChild(el('div', 'bar-x', b[0]));
      bars.appendChild(col);
    });
    chart.appendChild(bars);
    setText(byId('chart-meta'), 'Total ' + fmtNum(total) + ' · peak ' + p.bars[peak][0]);
  }
  byId('period').addEventListener('change', renderPeriod);
  // Refresh: the figures load again (the button's icon turns meanwhile).
  let refreshing = false;
  byId('refresh').addEventListener('click', function () {
    const b = byId('refresh');
    if (refreshing) return;
    refreshing = true;
    toggle(b, 'is-loading', true);
    b.setAttribute('aria-busy', 'true');
    figuresSkeleton();
    load(function () {
      refreshing = false;
      toggle(b, 'is-loading', false);
      b.removeAttribute('aria-busy');
      renderPeriod();
      toast('Figures refreshed at ' + fmtTime(new Date(nowTs())));
    });
  });

  function renderGoals() {
    const g = byId('goals');
    D.GOALS.forEach(function (x) {
      const row = el('div', 'goal');
      const top = el('div', 'goal-top');
      top.appendChild(el('span', 'goal-name', x.name));
      top.appendChild(el('span', 'goal-note', x.note));
      row.appendChild(top);
      const pr = el('progress');
      pr.setAttribute('max', '100');
      pr.setAttribute('value', String(x.value));
      pr.setAttribute('aria-label', x.name);
      row.appendChild(pr);
      g.appendChild(row);
    });
    // A real <table>: site, gauge, value per row (table-layout: fixed, app.css .cap-table).
    const c = byId('capacity');
    const body = el('tbody');
    D.CAPACITY.forEach(function (x) {
      const row = el('tr', 'cap');
      row.appendChild(el('th', 'cap-site', x.site));
      const cell = el('td', 'cap-gauge');
      const m = el('meter');
      m.setAttribute('min', '0'); m.setAttribute('max', '1');
      m.setAttribute('low', '0.6'); m.setAttribute('high', '0.8'); m.setAttribute('optimum', '0.3');
      m.setAttribute('value', String(x.value));
      m.setAttribute('aria-label', x.site + ' capacity');
      cell.appendChild(m);
      row.appendChild(cell);
      row.appendChild(el('td', 'cap-val' + (x.value > 0.8 ? ' is-high' : ''), Math.round(x.value * 100) + '%'));
      body.appendChild(row);
    });
    c.appendChild(body);
  }

  // Tasks
  const tasks = D.TASKS.slice();
  let taskFilter = 'all';
  let nextTaskId = 100;
  function renderTasks() {
    const ul = byId('tasks');
    clear(ul);
    const shown = tasks.filter(function (t) { return taskFilter === 'all' || (taskFilter === 'done') === t.done; });
    if (shown.length === 0) {
      ul.appendChild(el('li', 'tasks-empty', taskFilter === 'done' ? 'Nothing completed yet.' : 'All clear — nothing left to do.'));
    }
    shown.forEach(function (t) {
      const li = el('li', 'task' + (t.done ? ' is-done' : ''));
      li.setAttribute('data-id', String(t.id));
      const cb = el('input', 'checkbox task-check');
      cb.setAttribute('type', 'checkbox');
      if (t.done) cb.setAttribute('checked', '');
      cb.setAttribute('aria-label', 'Done: ' + t.text);
      li.appendChild(cb);
      li.appendChild(el('span', 'task-text', t.text));
      li.appendChild(el('span', 'prio prio-' + t.prio, t.prio === 'med' ? 'Medium' : t.prio === 'high' ? 'High' : 'Low'));
      li.appendChild(el('span', 'task-due', t.due));
      const del = el('button', 'icon-btn task-del', '×');
      del.setAttribute('type', 'button');
      del.setAttribute('aria-label', 'Delete task');
      li.appendChild(del);
      ul.appendChild(li);
    });
    const done = tasks.filter(function (t) { return t.done; }).length;
    setText(byId('task-count'), done + ' of ' + tasks.length + ' done');
    byId('task-clear').disabled = done === 0;
  }
  function taskOf(e) {
    const li = e.target.closest('.task');
    if (!li) return null;
    const id = Number(attr(li, 'data-id'));
    for (let i = 0; i < tasks.length; i++) if (tasks[i].id === id) return tasks[i];
    return null;
  }
  byId('tasks').addEventListener('click', function (e) {
    const t = taskOf(e);
    if (!t) return;
    if (e.target.closest('.task-del')) {
      const idx = tasks.indexOf(t);
      tasks.splice(idx, 1);
      renderTasks();
      toast('Task deleted', { undo: function () { tasks.splice(idx, 0, t); renderTasks(); } });
      return;
    }
    if (e.target.closest('.task-check') || e.target.closest('.task-text')) {
      t.done = !t.done;
      renderTasks();
    }
  });
  byId('task-form').addEventListener('submit', function (e) {
    e.preventDefault();
    const input = byId('task-input');
    const text = input.value.trim();
    const err = byId('task-error');
    let msg = '';
    if (!text) msg = 'Type a task first.';
    else if (tasks.some(function (t) { return t.text.toLowerCase() === text.toLowerCase(); })) msg = 'That task is already on the list.';
    toggle(input, 'is-invalid', !!msg);
    setText(err, msg);
    show(err, !!msg);
    if (msg) { input.focus(); return; }
    tasks.unshift({ id: nextTaskId++, text: text, due: 'Today', prio: byId('task-prio').value, done: false });
    input.value = '';
    if (taskFilter === 'done') setTaskFilter('all');
    renderTasks();
    input.focus();
  });
  byId('task-input').addEventListener('input', function () {
    if (!byId('task-error').hidden) { show(byId('task-error'), false); toggle(byId('task-input'), 'is-invalid', false); }
  });
  function setTaskFilter(f) {
    taskFilter = f;
    $$('#task-filter .seg-btn').forEach(function (b) { toggle(b, 'is-on', attr(b, 'data-filter') === f); });
  }
  byId('task-filter').addEventListener('click', function (e) {
    const b = e.target.closest('.seg-btn');
    if (!b) return;
    setTaskFilter(attr(b, 'data-filter'));
    renderTasks();
  });
  byId('task-clear').addEventListener('click', function () {
    const removed = tasks.filter(function (t) { return t.done; });
    for (let i = tasks.length - 1; i >= 0; i--) if (tasks[i].done) tasks.splice(i, 1);
    renderTasks();
    toast(removed.length + (removed.length === 1 ? ' task' : ' tasks') + ' cleared', {
      undo: function () { removed.forEach(function (t) { tasks.push(t); }); renderTasks(); },
    });
  });

  // The timeline is markup: one innerHTML for the whole list.
  function renderActivity() {
    byId('activity').innerHTML = D.ACTIVITY.map(function (a) {
      return '<li class="act"><span class="act-dot act-' + esc(a.kind) + '"></span><span class="act-line"></span>' +
        '<div><div class="act-text"><span class="act-who">' + esc(a.who) + '</span> ' + esc(a.what) + '</div>' +
        '<div class="act-when">' + esc(a.when) + '</div></div></li>';
    }).join('');
  }

  // ══ Mail ═════════════════════════════════════════════════════════════════
  const msgs = D.messages;
  const byMsgId = {};
  msgs.forEach(function (m) { byMsgId[m.id] = m; });
  let nextMsgId = msgs.length + 1;
  const FOLDER_TITLE = { inbox: 'Inbox', starred: 'Starred', sent: 'Sent', drafts: 'Drafts', archive: 'Archive', spam: 'Spam', trash: 'Trash' };

  function inFolder(m, f) {
    if (f === 'starred') return m.starred && m.folder !== 'trash' && m.folder !== 'spam';
    if (f.indexOf('label:') === 0) return m.label === f.slice(6) && (m.folder === 'inbox' || m.folder === 'archive');
    return m.folder === f;
  }
  function who(m) { return m.folder === 'sent' || m.folder === 'drafts' ? m.to : m.from; }
  function matches(m, words) {
    if (words.length === 0) return true;
    const p = who(m);
    const hay = (p.name + ' ' + p.email + ' ' + m.subject + ' ' + m.body[0] + ' ' + (LABEL_NAME[m.label] || '')).toLowerCase();
    for (let i = 0; i < words.length; i++) if (hay.indexOf(words[i]) < 0) return false;
    return true;
  }
  const SORTS = {
    new: function (a, b) { return b.date - a.date; },
    old: function (a, b) { return a.date - b.date; },
    unread: function (a, b) { return (b.unread - a.unread) || (b.date - a.date); },
    sender: function (a, b) { const x = who(a).name, y = who(b).name; return x < y ? -1 : x > y ? 1 : b.date - a.date; },
  };

  // The current folder ∩ search, sorted (all pages).
  let visible = [];
  function computeVisible() {
    const words = state.query.toLowerCase().split(/\s+/).filter(function (w) { return w.length > 0; });
    visible = msgs.filter(function (m) { return inFolder(m, state.folder) && matches(m, words); });
    visible.sort(SORTS[state.sort] || SORTS.new);
    const pages = Math.max(1, Math.ceil(visible.length / state.pageSize));
    if (state.page >= pages) state.page = pages - 1;
  }
  function pageItems() { return visible.slice(state.page * state.pageSize, (state.page + 1) * state.pageSize); }

  // The row pool.
  const listEl = byId('msg-list');
  const pool = [];
  function makeRow(i) {
    const row = el('div', 'msg');
    row.setAttribute('role', 'option');
    row.setAttribute('data-slot', String(i));
    const side = el('div', 'msg-side');
    const cb = el('input', 'checkbox msg-check');
    cb.setAttribute('type', 'checkbox');
    cb.setAttribute('tabindex', '-1');
    cb.setAttribute('aria-label', 'Select message');
    side.appendChild(cb);
    const star = el('button', 'star', '★');
    star.setAttribute('type', 'button');
    star.setAttribute('tabindex', '-1');
    star.setAttribute('aria-label', 'Star');
    side.appendChild(star);
    row.appendChild(side);
    const av = el('span', 'avatar');
    row.appendChild(av);
    const main = el('div', 'msg-main');
    const top = el('div', 'msg-top');
    const from = el('span', 'msg-from');
    const date = el('span', 'msg-date');
    top.appendChild(from); top.appendChild(date);
    const subj = el('div', 'msg-subject');
    const subjText = el('span', 'msg-subject-text');
    const tag = el('span', 'tag');
    const tagDot = el('span', 'dot');
    const tagText = el('span', '');
    tag.appendChild(tagDot); tag.appendChild(tagText);
    subj.appendChild(subjText); subj.appendChild(tag);
    const snip = el('div', 'msg-snippet');
    main.appendChild(top); main.appendChild(subj); main.appendChild(snip);
    row.appendChild(main);
    // `k` caches what was last written, so a refill touches only changes.
    return { row: row, cb: cb, star: star, av: av, from: from, date: date, subj: subjText, tag: tag, tagDot: tagDot, tagText: tagText, snip: snip, id: 0, k: {} };
  }
  function put(r, key, value, fn) { if (r.k[key] !== value) { r.k[key] = value; fn(value); } }
  function fillRow(r, m, slot) {
    r.id = m.id;
    r.row.setAttribute('data-id', String(m.id));
    const p = who(m);
    put(r, 'from', (m.folder === 'sent' || m.folder === 'drafts' ? 'To: ' : '') + p.name, function (v) { r.from.textContent = v; });
    put(r, 'av', initials(p.name), function (v) { r.av.textContent = v; });
    put(r, 'avc', 'avatar av-' + (p.color === undefined ? 0 : p.color), function (v) { r.av.className = v; });
    put(r, 'date', fmtShort(m.date), function (v) { r.date.textContent = v; });
    put(r, 'subj', (m.folder === 'drafts' ? '[Draft] ' : '') + (m.subject || '(no subject)'), function (v) { r.subj.textContent = v; });
    put(r, 'snip', m.body[0] || '', function (v) { r.snip.textContent = v; });
    put(r, 'label', m.label, function (v) {
      r.tag.hidden = !v;
      r.tagDot.className = 'dot dot-' + v;
      r.tagText.textContent = LABEL_NAME[v] || '';
    });
    put(r, 'unread', m.unread, function (v) { toggle(r.row, 'is-unread', v); });
    put(r, 'starred', m.starred, function (v) { toggle(r.star, 'is-on', v); r.star.setAttribute('aria-pressed', v ? 'true' : 'false'); });
    put(r, 'sel', m.selected, function (v) { toggle(r.row, 'is-checked', v); r.cb.checked = v; if (v) r.cb.setAttribute('checked', ''); else r.cb.removeAttribute('checked'); });
    put(r, 'open', m.id === state.openId, function (v) { toggle(r.row, 'is-open', v); r.row.setAttribute('aria-selected', v ? 'true' : 'false'); });
    put(r, 'cursor', slot === state.cursor, function (v) { toggle(r.row, 'is-cursor', v); });
  }

  // Each folder loads the first time it is shown (skeleton rows meanwhile).
  const folderLoaded = {};
  const folderLoading = {};
  const skelListEl = byId('msg-skel');
  function folderReady() {
    const f = state.folder;
    if (folderLoaded[f]) return true;
    if (!folderLoading[f] && state.view === 'mail') {
      folderLoading[f] = true;
      fillSkeletonRows(skelListEl, false);
      load(function () {
        folderLoaded[f] = true;
        folderLoading[f] = false;
        if (state.view === 'mail' && state.folder === f) renderList();
      });
    }
    return false;
  }

  function renderList() {
    const ready = folderReady();
    computeVisible();
    const items = pageItems();
    while (pool.length < items.length) {
      const r = makeRow(pool.length);
      pool.push(r);
      listEl.appendChild(r.row);
    }
    for (let i = 0; i < pool.length; i++) {
      if (i < items.length) { fillRow(pool[i], items[i], i); show(pool[i].row, true); }
      else { show(pool[i].row, false); pool[i].id = 0; }
    }
    if (state.cursor >= items.length) state.cursor = items.length - 1;
    // Header, pager, empty state.
    setText(byId('folder-title'), state.folder.indexOf('label:') === 0 ? LABEL_NAME[state.folder.slice(6)] : FOLDER_TITLE[state.folder]);
    const unread = visible.filter(function (m) { return m.unread; }).length;
    setText(byId('folder-meta'), state.query ? visible.length + ' found' : (unread ? unread + ' unread' : visible.length + ' messages'));
    const start = visible.length ? state.page * state.pageSize + 1 : 0;
    const end = Math.min(visible.length, (state.page + 1) * state.pageSize);
    setText(byId('pager-text'), start + '–' + end + ' of ' + visible.length);
    byId('prev-page').disabled = state.page === 0;
    byId('next-page').disabled = end >= visible.length;
    const empty = ready && visible.length === 0;
    show(byId('list-empty'), empty);
    show(listEl, ready && !empty);
    show(skelListEl, !ready);
    if (empty) {
      setText(byId('list-empty-title'), state.query ? 'No matches' : 'Nothing in ' + byId('folder-title').textContent);
      setText(byId('list-empty-text'), state.query ? 'No messages match “' + state.query + '”.' : 'Messages you move here will show up in this list.');
      show(byId('clear-search'), !!state.query);
    }
    renderBulk();
    renderCounts();
  }

  // Updates the one row showing message `m`, if it is on this page.
  function refreshRow(m) {
    for (let i = 0; i < pool.length; i++) if (pool[i].id === m.id) { fillRow(pool[i], m, i); return; }
  }
  function refreshCursor() {
    for (let i = 0; i < pool.length; i++) if (pool[i].id) put(pool[i], 'cursor', i === state.cursor, function (v) { toggle(pool[i].row, 'is-cursor', v); });
  }

  function renderCounts() {
    let inboxUnread = 0, drafts = 0, spam = 0, starred = 0;
    for (let i = 0; i < msgs.length; i++) {
      const m = msgs[i];
      if (m.folder === 'inbox' && m.unread) inboxUnread++;
      else if (m.folder === 'drafts') drafts++;
      else if (m.folder === 'spam') spam++;
      if (m.starred && m.folder !== 'trash' && m.folder !== 'spam') starred++;
    }
    const counts = { inbox: inboxUnread || '', drafts: drafts || '', spam: spam || '', starred: starred || '', sent: '', archive: '', trash: '' };
    $$('[data-count]').forEach(function (c) { setText(c, String(counts[attr(c, 'data-count')])); });
    const n = byId('nav-unread');
    setText(n, inboxUnread ? String(inboxUnread) : '');
    toggle(n, 'is-strong', inboxUnread > 0);
  }

  // Selection / bulk actions
  function selectedMsgs() { return msgs.filter(function (m) { return m.selected; }); }
  function renderBulk() {
    const sel = selectedMsgs();
    const items = pageItems();
    const n = sel.length;
    setText(byId('bulk-count'), n ? n + ' selected' : '');
    toggle(byId('bulk'), 'has-sel', n > 0);
    $$('[data-bulk]').forEach(function (b) { b.disabled = n === 0; });
    const all = byId('select-all');
    const onPage = items.filter(function (m) { return m.selected; }).length;
    const allOn = items.length > 0 && onPage === items.length;
    all.checked = allOn;
    if (allOn) all.setAttribute('checked', ''); else all.removeAttribute('checked');
    all.indeterminate = onPage > 0 && !allOn;
  }
  function setSelected(m, on) { if (m.selected !== on) { m.selected = on; refreshRow(m); } }
  byId('select-all').addEventListener('click', function () {
    const items = pageItems();
    const allOn = items.length > 0 && items.every(function (m) { return m.selected; });
    items.forEach(function (m) { setSelected(m, !allOn); });
    renderBulk();
  });
  function clearSelection() { msgs.forEach(function (m) { if (m.selected) setSelected(m, false); }); renderBulk(); }

  function moveMsgs(list, folder, verb) {
    if (list.length === 0) return;
    const before = list.map(function (m) { return m.folder; });
    const wasOpen = state.openId;
    const nextId = list.some(function (m) { return m.id === wasOpen; }) ? neighbourOf(wasOpen, list) : wasOpen;
    list.forEach(function (m) { m.folder = folder; m.selected = false; });
    renderList();
    // The next message takes the reading pane (and is read, as it is shown).
    if (nextId !== wasOpen) { openMsg(nextId, true); renderList(); }
    const n = list.length;
    toast((n === 1 ? 'Conversation' : n + ' conversations') + ' ' + verb, {
      undo: function () {
        list.forEach(function (m, i) { m.folder = before[i]; });
        renderList();
      },
    });
  }
  // The message to open after `id` leaves the list: the next one, else the previous.
  function neighbourOf(id, leaving) {
    const gone = {};
    leaving.forEach(function (m) { gone[m.id] = true; });
    const idx = visible.findIndex(function (m) { return m.id === id; });
    for (let i = idx + 1; i < visible.length; i++) if (!gone[visible[i].id]) return visible[i].id;
    for (let i = idx - 1; i >= 0; i--) if (!gone[visible[i].id]) return visible[i].id;
    return 0;
  }
  function setRead(list, unread) { list.forEach(function (m) { m.unread = unread; refreshRow(m); }); renderCounts(); updateFolderMeta(); }
  function updateFolderMeta() {
    if (state.query) return;
    const unread = visible.filter(function (m) { return m.unread; }).length;
    setText(byId('folder-meta'), unread ? unread + ' unread' : visible.length + ' messages');
  }
  function setStar(list, on) { list.forEach(function (m) { m.starred = on; refreshRow(m); }); renderCounts(); if (state.openId) renderReaderStar(); }

  byId('bulk').addEventListener('click', function (e) {
    const b = e.target.closest('[data-bulk]');
    if (!b || b.disabled) return;
    const sel = selectedMsgs();
    const act = attr(b, 'data-bulk');
    if (act === 'archive') moveMsgs(sel, 'archive', 'archived');
    else if (act === 'delete') moveMsgs(sel, 'trash', 'moved to Trash');
    else if (act === 'read') { setRead(sel, false); clearSelection(); }
    else if (act === 'unread') { setRead(sel, true); clearSelection(); }
    else if (act === 'star') { const allStarred = sel.every(function (m) { return m.starred; }); setStar(sel, !allStarred); clearSelection(); }
  });

  byId('prev-page').addEventListener('click', function () { if (state.page > 0) { state.page--; state.cursor = -1; renderList(); listEl.scrollTop = 0; } });
  byId('next-page').addEventListener('click', function () { state.page++; state.cursor = -1; renderList(); listEl.scrollTop = 0; });

  // Row clicks (one delegated listener).
  listEl.addEventListener('click', function (e) {
    const row = e.target.closest('.msg');
    if (!row) return;
    const slot = Number(attr(row, 'data-slot'));
    const r = pool[slot];
    const m = byMsgId[r.id];
    if (!m) return;
    if (e.target.closest('.msg-check')) { setSelected(m, !m.selected); renderBulk(); return; }
    if (e.target.closest('.star')) { setStar([m], !m.starred); return; }
    state.cursor = slot;
    refreshCursor();
    if (m.folder === 'drafts') { openCompose({ draft: m }); return; }
    openMsg(m.id, true);
  });

  // Folders
  function setFolder(f) {
    state.folder = f;
    state.page = 0;
    state.cursor = -1;
    clearSelection();
    if (state.view !== 'mail') go('mail');
    $$('#folders .nav-item, .nav-labels .nav-item').forEach(function (b) { toggle(b, 'is-on', attr(b, 'data-folder') === f); });
    renderList();
    listEl.scrollTop = 0;
  }
  $$('[data-folder]').forEach(function (b) { b.addEventListener('click', function () { setFolder(attr(b, 'data-folder')); }); });

  // Search and sort
  const searchEl = byId('search');
  searchEl.addEventListener('input', function () {
    state.query = searchEl.value.trim();
    state.page = 0;
    state.cursor = -1;
    renderList();
  });
  byId('clear-search').addEventListener('click', function () {
    searchEl.value = '';
    state.query = '';
    renderList();
    searchEl.focus();
  });
  byId('sort').addEventListener('change', function () {
    state.sort = byId('sort').value;
    state.page = 0;
    renderList();
  });

  // Reader
  const R = {
    empty: byId('reader-empty'), main: byId('reader-main'), subject: byId('r-subject'), tags: byId('r-tags'),
    avatar: byId('r-avatar'), from: byId('r-from'), mail: byId('r-mail'), to: byId('r-to'), date: byId('r-date'),
    body: byId('r-body'), pos: byId('reader-pos'), star: byId('reader-star'),
  };
  function openMsg(id, markRead) {
    const prev = byMsgId[state.openId];
    state.openId = id;
    if (prev) refreshRow(prev);
    const m = byMsgId[id];
    show(R.empty, !m);
    show(R.main, !!m);
    closeMenu();
    if (!m) return;
    if (markRead && m.unread) { m.unread = false; renderCounts(); updateFolderMeta(); }
    refreshRow(m);
    const p = m.from;
    setText(R.subject, m.subject || '(no subject)');
    clear(R.tags);
    if (m.label) {
      const t = el('span', 'tag');
      t.appendChild(el('span', 'dot dot-' + m.label));
      t.appendChild(el('span', '', LABEL_NAME[m.label]));
      R.tags.appendChild(t);
    }
    if (m.folder !== 'inbox') R.tags.appendChild(el('span', 'tag', FOLDER_TITLE[m.folder]));
    setText(R.avatar, initials(p.name));
    R.avatar.className = 'avatar avatar-lg ' + (p === ME ? 'av-me' : 'av-' + p.color);
    setText(R.from, p.name);
    setText(R.mail, '<' + p.email + '>');
    setText(R.to, 'to ' + (m.to === ME ? 'me' : m.to.name));
    setText(R.date, fmtLong(m.date));
    clear(R.body);
    const greet = el('p', '', 'Hi ' + (m.to.first || m.to.name.split(' ')[0]) + ',');
    R.body.appendChild(greet);
    m.body.forEach(function (para) { R.body.appendChild(el('p', '', para)); });
    R.body.appendChild(el('p', 'sig', 'Best,\n' + p.name + (p.role ? '\n' + p.role + ' · ' + p.company : '')));
    renderReaderStar();
    const idx = visible.findIndex(function (x) { return x.id === id; });
    setText(R.pos, idx >= 0 ? (idx + 1) + ' of ' + visible.length : '');
    byId('msg-prev').disabled = idx <= 0;
    byId('msg-next').disabled = idx < 0 || idx >= visible.length - 1;
    byId('reply-text').value = '';
    setText(byId('reply-hint'), 'Replying to ' + p.name);
    show(byId('reply-error'), false);
    $('.reader-scroll').scrollTop = 0;
  }
  function renderReaderStar() {
    const m = byMsgId[state.openId];
    if (!m) return;
    setText(R.star, m.starred ? '★ Starred' : '☆ Star');
    toggle(R.star, 'is-on', m.starred);
  }
  function step(delta) {
    // Moves the cursor (and the open message) by one, across pages.
    const idx = state.openId ? visible.findIndex(function (x) { return x.id === state.openId; }) : -1;
    let next = idx < 0 ? (delta > 0 ? 0 : -1) : idx + delta;
    if (state.cursor >= 0 && idx < 0) next = state.page * state.pageSize + state.cursor + delta;
    if (next < 0 || next >= visible.length) return;
    const page = Math.floor(next / state.pageSize);
    if (page !== state.page) { state.page = page; renderList(); }
    state.cursor = next - page * state.pageSize;
    openMsg(visible[next].id, true);
    refreshCursor();
    const r = pool[state.cursor];
    if (r && r.row.scrollIntoView) r.row.scrollIntoView({ block: 'nearest' });
  }
  byId('msg-prev').addEventListener('click', function () { step(-1); });
  byId('msg-next').addEventListener('click', function () { step(1); });

  function readerAct(act) {
    const m = byMsgId[state.openId];
    if (!m) return;
    if (act === 'archive') moveMsgs([m], 'archive', 'archived');
    else if (act === 'delete') moveMsgs([m], 'trash', 'moved to Trash');
    else if (act === 'unread') { m.unread = true; refreshRow(m); renderCounts(); updateFolderMeta(); toast('Marked as unread'); }
    else if (act === 'star') setStar([m], !m.starred);
  }
  $$('.reader-bar [data-act]').forEach(function (b) { b.addEventListener('click', function () { readerAct(attr(b, 'data-act')); }); });

  // Move-to menu
  const moveBtn = byId('move-btn');
  const moveMenu = byId('move-menu');
  function openMenu() {
    show(moveMenu, true);
    moveBtn.setAttribute('aria-expanded', 'true');
    const first = $('.menu-item', moveMenu);
    if (first) first.focus();
  }
  function closeMenu(refocus) {
    if (moveMenu.hidden) return false;
    show(moveMenu, false);
    moveBtn.setAttribute('aria-expanded', 'false');
    if (refocus) moveBtn.focus();
    return true;
  }
  moveBtn.addEventListener('click', function () { if (moveMenu.hidden) openMenu(); else closeMenu(true); });
  moveMenu.addEventListener('click', function (e) {
    const it = e.target.closest('.menu-item');
    if (!it) return;
    const m = byMsgId[state.openId];
    closeMenu(true);
    if (!m) return;
    const to = attr(it, 'data-move');
    const label = attr(it, 'data-label');
    if (to) { if (to !== m.folder) moveMsgs([m], to, 'moved to ' + FOLDER_TITLE[to]); }
    else if (label) {
      const old = m.label;
      m.label = label;
      refreshRow(m);
      openMsg(m.id, false);
      toast('Labelled ' + LABEL_NAME[label], { undo: function () { m.label = old; refreshRow(m); openMsg(m.id, false); } });
    }
  });
  moveMenu.addEventListener('keydown', function (e) {
    const items = $$('.menu-item', moveMenu);
    const i = items.indexOf(document.activeElement);
    if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length].focus(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
  });
  document.addEventListener('click', function (e) {
    if (!moveMenu.hidden && !e.target.closest('.menu-wrap')) closeMenu(false);
  });

  // A row's context menu: right-click a message (contextmenu, placed at the
  // pointer's clientX/Y and kept inside the window); its items are rendered
  // with innerHTML for that message.
  const rowMenu = byId('row-menu');
  let rowMenuId = 0;
  function openRowMenu(m, x, y) {
    rowMenuId = m.id;
    rowMenu.innerHTML = [
      ['open', 'Open', 'Enter'],
      m.unread ? ['read', 'Mark as read', ''] : ['unread', 'Mark as unread', 'U'],
      ['star', m.starred ? 'Remove star' : 'Add star', 'S'],
      null,
      ['archive', 'Archive', 'E'],
      ['delete', 'Delete', '#'],
    ].map(function (it) {
      if (!it) return '<div class="menu-sep"></div>';
      return '<button type="button" class="menu-item' + (it[0] === 'delete' ? ' is-danger' : '') + '" role="menuitem" data-row-act="' + it[0] + '">' +
        esc(it[1]) + '<span class="menu-key">' + esc(it[2]) + '</span></button>';
    }).join('');
    show(rowMenu, true);
    const w = rowMenu.offsetWidth, h = rowMenu.offsetHeight;
    rowMenu.style.left = Math.max(4, Math.min(x, innerWidth - w - 4)) + 'px';
    rowMenu.style.top = Math.max(4, Math.min(y, innerHeight - h - 4)) + 'px';
  }
  function closeRowMenu() {
    if (rowMenu.hidden) return false;
    show(rowMenu, false);
    rowMenuId = 0;
    return true;
  }
  listEl.addEventListener('contextmenu', function (e) {
    const row = e.target.closest('.msg');
    if (!row) return;
    const r = pool[Number(attr(row, 'data-slot'))];
    const m = r && byMsgId[r.id];
    if (!m) return;
    e.preventDefault();
    closeMenu(false);
    openRowMenu(m, e.clientX, e.clientY);
  });
  rowMenu.addEventListener('click', function (e) {
    const it = e.target.closest('[data-row-act]');
    if (!it) return;
    const m = byMsgId[rowMenuId];
    closeRowMenu();
    if (!m) return;
    const act = attr(it, 'data-row-act');
    if (act === 'open') { if (m.folder === 'drafts') openCompose({ draft: m }); else openMsg(m.id, true); }
    else if (act === 'read') setRead([m], false);
    else if (act === 'unread') setRead([m], true);
    else if (act === 'star') setStar([m], !m.starred);
    else if (act === 'archive') moveMsgs([m], 'archive', 'archived');
    else if (act === 'delete') moveMsgs([m], 'trash', 'moved to Trash');
  });
  rowMenu.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  // A press anywhere else, or the list scrolling, closes it.
  document.addEventListener('pointerdown', function (e) { if (!rowMenu.hidden && !rowMenu.contains(e.target)) closeRowMenu(); });
  listEl.addEventListener('scroll', closeRowMenu);

  // Quick reply
  byId('reply-form').addEventListener('submit', function (e) {
    e.preventDefault();
    const m = byMsgId[state.openId];
    const ta = byId('reply-text');
    const text = ta.value.trim();
    const err = byId('reply-error');
    if (!text) { setText(err, 'Write something before sending.'); show(err, true); toggle(ta, 'is-invalid', true); ta.focus(); return; }
    show(err, false); toggle(ta, 'is-invalid', false);
    addSent(m.from, 'Re: ' + m.subject.replace(/^Re:\s*/, ''), text, m.label);
    ta.value = '';
    toast('Reply sent to ' + m.from.name);
  });
  byId('reply-text').addEventListener('input', function () {
    if (!byId('reply-error').hidden) { show(byId('reply-error'), false); toggle(byId('reply-text'), 'is-invalid', false); }
  });
  byId('reply-full').addEventListener('click', function () {
    const m = byMsgId[state.openId];
    if (!m) return;
    const typed = byId('reply-text').value;
    openCompose({
      to: m.from.email,
      subject: 'Re: ' + m.subject.replace(/^Re:\s*/, ''),
      body: typed + '\n\n> On ' + fmtLong(m.date) + ', ' + m.from.name + ' wrote:\n> ' + m.body.join('\n> '),
    });
  });

  function addSent(person, subject, text, label) {
    const paras = text.split(/\n\s*\n/);
    const m = { id: nextMsgId++, folder: 'sent', label: label || '', from: ME, to: person, subject: subject, body: paras, date: nowTs(), unread: false, starred: false, selected: false };
    msgs.push(m);
    byMsgId[m.id] = m;
    if (state.view === 'mail') renderList();
    return m;
  }

  // ══ Compose ══════════════════════════════════════════════════════════════
  const C = { to: byId('c-to'), cc: byId('c-cc'), subject: byId('c-subject'), body: byId('c-body'), status: byId('draft-status') };

  // The message body is a rich-text editor (a contenteditable <div>):
  // `C.body.value` reads its plain text (paragraphs and <br> as line feeds,
  // list items with their bullet) and sets it from text (one paragraph per
  // line, as Enter makes them). The form carries the text and the HTML in
  // hidden inputs, kept up to date on every edit.
  const NBSP = String.fromCharCode(160);
  const BLOCKS = { DIV: 1, P: 1, LI: 1, UL: 1, OL: 1, BLOCKQUOTE: 1, H1: 1, H2: 1, H3: 1, PRE: 1 };
  function editorText(root) {
    let out = '';
    (function walk(n) {
      for (let c = n.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) { out += c.data.split(NBSP).join(' '); continue; }
        if (c.nodeType !== 1) continue;
        const t = c.tagName;
        if (t === 'BR') {
          // A <br> that ends its paragraph only keeps an empty one open.
          if (c.nextSibling || !BLOCKS[c.parentNode.tagName] || out === '' || out.endsWith('\n')) out += '\n';
          continue;
        }
        if (BLOCKS[t] && out !== '' && !out.endsWith('\n')) out += '\n';
        if (t === 'LI') {
          const items = Array.prototype.filter.call(c.parentNode.children, function (x) { return x.tagName === 'LI'; });
          out += c.parentNode.tagName === 'OL' ? (items.indexOf(c) + 1) + '. ' : '• ';
        }
        walk(c);
      }
    })(root);
    return out;
  }
  function escapeHtml(t) { return t.split('&').join('&amp;').split('<').join('&lt;').split('>').join('&gt;').split(NBSP).join('&nbsp;'); }
  function editorHtml(root) {
    let out = '';
    for (let c = root.firstChild; c; c = c.nextSibling) {
      if (c.nodeType === 3) out += escapeHtml(c.data);
      else if (c.nodeType === 1) {
        const t = c.tagName.toLowerCase();
        out += t === 'br' ? '<br>' : '<' + t + '>' + editorHtml(c) + '</' + t + '>';
      }
    }
    return out;
  }
  function setBodyText(text) {
    clear(C.body);
    if (!text) return;
    String(text).split('\n').forEach(function (line, i) {
      if (i === 0) { if (line) C.body.appendChild(document.createTextNode(line)); return; }
      const d = document.createElement('div');
      if (line) d.textContent = line; else d.appendChild(document.createElement('br'));
      C.body.appendChild(d);
    });
  }
  function syncBody() {
    byId('c-body-text').value = editorText(C.body);
    byId('c-body-html').value = editorHtml(C.body);
  }
  Object.defineProperty(C.body, 'value', {
    get() { return editorText(C.body); },
    set(v) { setBodyText(v); syncBody(); },
    configurable: true,
  });
  C.body.addEventListener('input', syncBody);
  let draft = null;       // the drafts-folder message being edited, if any
  let composeTried = false;
  let composeSnapshot = '';
  function composeValue() { return [C.to.value, C.cc.value, C.subject.value, C.body.value].join('\u0001'); }
  function composeEmpty() { return !C.to.value.trim() && !C.cc.value.trim() && !C.subject.value.trim() && !C.body.value.trim(); }

  function openCompose(o) {
    o = o || {};
    composeTried = false;
    draft = o.draft || null;
    if (draft) {
      C.to.value = draft.to.email || '';
      C.cc.value = '';
      C.subject.value = draft.subject;
      C.body.value = draft.body.join('\n\n');
    } else {
      C.to.value = o.to || '';
      C.cc.value = '';
      C.subject.value = o.subject || '';
      C.body.value = o.body || '';
    }
    show(byId('cc-row'), false);
    [C.to, C.cc, C.subject, C.body].forEach(function (i) { setError(i, ''); });
    setText(byId('compose-title'), draft ? 'Edit draft' : (o.subject ? o.subject : 'New message'));
    setText(C.status, draft ? 'Draft from ' + fmtShort(draft.date) : 'Not saved yet');
    composeSnapshot = composeValue();
    updateWordCount();
    go('compose');
    (C.to.value ? (C.subject.value ? C.body : C.subject) : C.to).focus();
  }
  byId('new-message').addEventListener('click', function () { openCompose(); });
  byId('show-cc').addEventListener('click', function () { show(byId('cc-row'), true); C.cc.focus(); });

  function validateCompose() {
    let ok = true;
    const to = splitAddrs(C.to.value);
    let msg = '';
    if (to.length === 0) msg = 'Add at least one recipient.';
    else {
      const bad = to.filter(function (a) { return !EMAIL_RE.test(a); });
      if (bad.length) msg = '“' + bad[0] + '” is not a valid email address.';
    }
    ok = setError(C.to, msg) && ok;
    const cc = splitAddrs(C.cc.value).filter(function (a) { return !EMAIL_RE.test(a); });
    if (cc.length) show(byId('cc-row'), true);
    ok = setError(C.cc, cc.length ? '“' + cc[0] + '” is not a valid email address.' : '') && ok;
    ok = setError(C.subject, C.subject.value.trim() ? '' : 'Add a subject so people know what this is about.') && ok;
    ok = setError(C.body, C.body.value.trim() ? '' : 'The message is empty.') && ok;
    return ok;
  }
  [C.to, C.cc, C.subject, C.body].forEach(function (i) {
    i.addEventListener('input', function () { if (composeTried) validateCompose(); });
  });
  C.body.addEventListener('input', updateWordCount);
  function updateWordCount() {
    const w = C.body.value.trim() ? C.body.value.trim().split(/\s+/).length : 0;
    setText(byId('c-count'), w + (w === 1 ? ' word' : ' words') + ' · ' + C.body.value.length + ' characters');
  }

  function personFor(addr) {
    for (let i = 0; i < D.people.length; i++) if (D.people[i].email === addr) return D.people[i];
    return { name: addr, email: addr, first: addr.split('@')[0], color: 4 };
  }

  byId('compose-form').addEventListener('submit', function (e) {
    e.preventDefault();
    sendCompose();
  });
  function sendCompose() {
    composeTried = true;
    if (!validateCompose()) {
      const first = $('#compose-form .is-invalid');
      if (first) first.focus();
      toast('Check the highlighted fields', { error: true });
      return;
    }
    const to = splitAddrs(C.to.value);
    const m = addSent(personFor(to[0]), C.subject.value.trim(), C.body.value.trim(), '');
    if (draft) { const i = msgs.indexOf(draft); if (i >= 0) msgs.splice(i, 1); draft = null; }
    resetCompose();
    state.folder = state.folder || 'inbox';
    go('mail');
    renderList();
    toast('Message sent to ' + (to.length > 1 ? to.length + ' people' : to[0]), {
      undo: function () {
        const i = msgs.indexOf(m);
        if (i >= 0) msgs.splice(i, 1);
        openCompose({ to: to.join(', '), subject: m.subject, body: m.body.join('\n\n') });
      },
    });
  }
  function resetCompose() {
    C.to.value = ''; C.cc.value = ''; C.subject.value = ''; C.body.value = '';
    composeSnapshot = composeValue();
    composeTried = false;
  }
  function saveDraft(quiet) {
    if (composeEmpty()) { if (!quiet) toast('Nothing to save yet', { error: true }); return; }
    const to = splitAddrs(C.to.value);
    const person = to.length ? personFor(to[0]) : { name: '(no recipient)', email: '', first: '' };
    if (!draft) {
      draft = { id: nextMsgId++, folder: 'drafts', label: '', from: ME, to: person, subject: '', body: [''], date: 0, unread: false, starred: false, selected: false };
      msgs.push(draft);
      byMsgId[draft.id] = draft;
    }
    draft.to = person;
    draft.subject = C.subject.value.trim();
    draft.body = C.body.value.split(/\n\s*\n/);
    draft.date = nowTs();
    composeSnapshot = composeValue();
    setText(C.status, 'Draft saved at ' + fmtTime(new Date(draft.date)));
    renderCounts();
    if (!quiet) toast('Draft saved');
  }
  function autosaveDraft() { if (composeValue() !== composeSnapshot && !composeEmpty()) saveDraft(true); }
  byId('c-save').addEventListener('click', function () { saveDraft(false); });
  function discardCompose() {
    if (composeEmpty() && !draft) { resetCompose(); go('mail'); return; }
    confirmBox('Discard this message?', 'The draft and everything you typed will be lost. This can’t be undone.', 'Discard', function () {
      if (draft) { const i = msgs.indexOf(draft); if (i >= 0) msgs.splice(i, 1); draft = null; }
      resetCompose();
      go('mail');
      renderList();
      toast('Draft discarded');
    });
  }
  byId('c-discard').addEventListener('click', discardCompose);
  byId('compose-close').addEventListener('click', function () { go('mail'); });

  // Formatting toolbar: document.execCommand on the editor's selection; a
  // tool shows `is-on` while its command's state is on (queryCommandState).
  const TOOL_CMD = { bold: 'bold', italic: 'italic', underline: 'underline', ul: 'insertUnorderedList', ol: 'insertOrderedList', clear: 'removeFormat' };
  function inEditor() {
    const sel = getSelection();
    return sel.rangeCount > 0 && C.body.contains(sel.anchorNode) && C.body.contains(sel.focusNode);
  }
  function updateTools() {
    const tools = $$('#fmt-bar [data-fmt]');
    const inside = inEditor();
    tools.forEach(function (b) {
      const cmd = TOOL_CMD[attr(b, 'data-fmt')];
      const on = !!cmd && cmd !== 'removeFormat' && inside && document.queryCommandState(cmd);
      if (b.classList.contains('is-on') !== on) b.classList.toggle('is-on', on);
    });
  }
  function caretToEnd() {
    const r = document.createRange();
    r.selectNodeContents(C.body);
    r.collapse(false);
    const sel = getSelection();
    sel.removeAllRanges();
    sel.addRange(r);
  }
  function applyFormat(kind) {
    if (!inEditor()) C.body.focus();
    if (kind === 'sig') {
      // The signature as paragraphs after the text, the caret after it.
      const lines = ['', '-- '].concat(byId('s-sig').value.split('\n'));
      if (!C.body.firstChild) lines.shift();
      lines.forEach(function (line) {
        const d = document.createElement('div');
        if (line) d.textContent = line; else d.appendChild(document.createElement('br'));
        C.body.appendChild(d);
      });
      caretToEnd();
    } else if (TOOL_CMD[kind]) {
      document.execCommand(TOOL_CMD[kind]);
    }
    syncBody();
    updateWordCount();
    updateTools();
    if (composeTried) validateCompose();
  }
  byId('fmt-bar').addEventListener('click', function (e) {
    const b = e.target.closest('[data-fmt]');
    if (b) applyFormat(attr(b, 'data-fmt'));
  });
  // Keep the editor's focus and selection when a toolbar button is pressed.
  byId('fmt-bar').addEventListener('mousedown', function (e) { if (e.target.closest('[data-fmt]')) e.preventDefault(); });
  document.addEventListener('selectionchange', updateTools);
  C.body.addEventListener('input', updateTools);

  // ══ Contacts ═════════════════════════════════════════════════════════════
  const people = D.people.slice().sort(function (a, b) { return a.last < b.last ? -1 : a.last > b.last ? 1 : 0; });
  let contactFilter = 'all';
  let contactId = people[0].id;
  let contactsBuilt = false;
  const contactRows = {};
  function personById(id) { for (let i = 0; i < people.length; i++) if (people[i].id === id) return people[i]; return null; }
  function buildContacts() {
    const list = byId('contact-list');
    people.forEach(function (p) {
      const b = el('button', 'contact');
      b.setAttribute('type', 'button');
      b.setAttribute('data-id', String(p.id));
      const av = el('span', 'avatar av-' + p.color, initials(p.name));
      const t = el('span', 'contact-text');
      const n = el('span', 'contact-name', p.name);
      const s = el('span', 'contact-sub', p.role + ' · ' + p.company);
      t.appendChild(n); t.appendChild(s);
      const fav = el('span', 'contact-fav', '★');
      fav.hidden = !p.favorite;
      b.appendChild(av); b.appendChild(t); b.appendChild(fav);
      list.appendChild(b);
      contactRows[p.id] = { row: b, av: av, name: n, sub: s, fav: fav };
    });
  }
  function refreshContactRow(p) {
    const r = contactRows[p.id];
    setText(r.name, p.name);
    setText(r.av, initials(p.name));
    setText(r.sub, p.role + ' · ' + p.company);
    show(r.fav, p.favorite);
  }
  // The directory loads the first time Contacts opens (skeleton cards meanwhile).
  let contactsLoading = false;
  let contactsLoaded = false;
  function renderContacts() {
    if (!contactsLoaded && !contactsLoading) {
      if (state.view !== 'contacts') return;
      contactsLoading = true;
      const skel = byId('contact-skel');
      fillSkeletonRows(skel, true);
      show(skel, true);
      show(byId('contact-list'), false);
      toggle(byId('contact-form'), 'is-loading', true);
      load(function () {
        contactsLoading = false;
        contactsLoaded = true;
        show(skel, false);
        toggle(byId('contact-form'), 'is-loading', false);
        renderContacts();
      });
      return;
    }
    if (contactsLoading) return;
    if (!contactsBuilt) { buildContacts(); contactsBuilt = true; loadContact(contactId); }
    const words = byId('contact-search').value.toLowerCase().split(/\s+/).filter(function (w) { return w; });
    let n = 0;
    people.forEach(function (p) {
      const hay = (p.name + ' ' + p.email + ' ' + p.company + ' ' + p.role).toLowerCase();
      let ok = words.every(function (w) { return hay.indexOf(w) >= 0; });
      if (contactFilter === 'fav') ok = ok && p.favorite;
      else if (contactFilter === 'internal') ok = ok && p.company === 'Fernhill Supply';
      else if (contactFilter === 'external') ok = ok && p.company !== 'Fernhill Supply';
      show(contactRows[p.id].row, ok);
      toggle(contactRows[p.id].row, 'is-open', p.id === contactId);
      if (ok) n++;
    });
    setText(byId('contact-meta'), n + (n === 1 ? ' person' : ' people'));
    show(byId('contact-empty'), n === 0);
    show(byId('contact-list'), n > 0);
  }
  byId('contact-search').addEventListener('input', renderContacts);
  byId('contact-filter').addEventListener('click', function (e) {
    const b = e.target.closest('.chip');
    if (!b) return;
    contactFilter = attr(b, 'data-cfilter');
    $$('#contact-filter .chip').forEach(function (c) { toggle(c, 'is-on', c === b); });
    renderContacts();
  });
  byId('contact-list').addEventListener('click', function (e) {
    const b = e.target.closest('.contact');
    if (!b) return;
    const id = Number(attr(b, 'data-id'));
    if (id === contactId) return;
    const prev = contactRows[contactId];
    if (prev) toggle(prev.row, 'is-open', false);
    contactId = id;
    toggle(b, 'is-open', true);
    loadContact(id);
  });
  const CF = { first: byId('cf-first'), last: byId('cf-last'), email: byId('cf-email-in'), phone: byId('cf-phone'), company: byId('cf-company'), role: byId('cf-role'), notes: byId('cf-notes') };
  function loadContact(id) {
    const p = personById(id);
    if (!p) return;
    CF.first.value = p.first; CF.last.value = p.last; CF.email.value = p.email; CF.phone.value = p.phone;
    CF.company.value = p.company; CF.role.value = p.role; CF.notes.value = p.notes;
    [CF.first, CF.last, CF.email, CF.phone].forEach(function (i) { setError(i, ''); });
    setText(byId('cf-title'), p.name);
    setText(byId('cf-sub'), p.role + ' at ' + p.company);
    const av = byId('cf-avatar');
    setText(av, initials(p.name));
    av.className = 'avatar avatar-xl av-' + p.color;
    setText(byId('cf-fav'), p.favorite ? '★ Favorite' : '☆ Favorite');
    setText(byId('cf-status'), '');
    updateNotesCount();
  }
  function updateNotesCount() { setText(byId('cf-notes-count'), CF.notes.value.length + ' / 400'); }
  CF.notes.addEventListener('input', updateNotesCount);
  const PHONE_RE = /^\+?[0-9 ()\-.]{7,20}$/;
  function validateContact() {
    let ok = true;
    ok = setError(CF.first, CF.first.value.trim() ? '' : 'First name is required.') && ok;
    ok = setError(CF.last, CF.last.value.trim() ? '' : 'Last name is required.') && ok;
    const em = CF.email.value.trim();
    ok = setError(CF.email, !em ? 'Email is required.' : EMAIL_RE.test(em) ? '' : 'Enter an address like name@company.example.') && ok;
    const ph = CF.phone.value.trim();
    ok = setError(CF.phone, ph && !PHONE_RE.test(ph) ? 'Use digits, spaces and an optional leading +.' : '') && ok;
    return ok;
  }
  byId('contact-form').addEventListener('submit', function (e) {
    e.preventDefault();
    if (!validateContact()) { const f = $('#contact-form .is-invalid'); if (f) f.focus(); return; }
    const p = personById(contactId);
    p.first = CF.first.value.trim(); p.last = CF.last.value.trim();
    p.name = p.first + ' ' + p.last;
    p.email = CF.email.value.trim(); p.phone = CF.phone.value.trim();
    p.company = CF.company.value; p.role = CF.role.value.trim(); p.notes = CF.notes.value;
    refreshContactRow(p);
    loadContact(p.id);
    setText(byId('cf-status'), 'Saved at ' + fmtTime(new Date(nowTs())));
    toast('Contact saved');
  });
  byId('contact-form').addEventListener('reset', function (e) { e.preventDefault(); loadContact(contactId); });
  [CF.first, CF.last, CF.email, CF.phone].forEach(function (i) {
    i.addEventListener('input', function () { if (i.classList.contains('is-invalid')) validateContact(); });
  });
  byId('cf-fav').addEventListener('click', function () {
    const p = personById(contactId);
    p.favorite = !p.favorite;
    setText(byId('cf-fav'), p.favorite ? '★ Favorite' : '☆ Favorite');
    refreshContactRow(p);
    if (contactFilter === 'fav') renderContacts();
  });
  byId('cf-email').addEventListener('click', function () {
    const p = personById(contactId);
    openCompose({ to: p.email });
  });

  // ══ Settings ═════════════════════════════════════════════════════════════
  const form = byId('settings-form');
  const S = {
    first: byId('s-first'), last: byId('s-last'), email: byId('s-email'), phone: byId('s-phone'), web: byId('s-web'),
    dept: byId('s-dept'), tz: byId('s-tz'), start: byId('s-start'), bio: byId('s-bio'),
    cur: byId('s-cur'), nw: byId('s-new'), confirm: byId('s-confirm'), tfa: byId('s-2fa'), timeout: byId('s-timeout'),
    nMail: byId('s-n-mail'), nShip: byId('s-n-ship'), nCap: byId('s-n-cap'), volume: byId('s-volume'),
    dKpi: byId('s-d-kpi'), dTasks: byId('s-d-tasks'), dTeam: byId('s-d-team'),
    page: byId('s-page'), sort: byId('s-sort'), snippets: byId('s-snippets'), avatars: byId('s-avatars'), sig: byId('s-sig'),
  };
  const CHECKS = ['tfa', 'nMail', 'nShip', 'nCap', 'dKpi', 'dTasks', 'dTeam', 'snippets', 'avatars'];
  function radioValue(name) {
    const r = $$('input[name="' + name + '"]').filter(function (x) { return x.checked; })[0];
    return r ? r.value : '';
  }
  function setRadio(name, v) {
    $$('input[name="' + name + '"]').forEach(function (x) {
      x.checked = x.value === v;
      if (x.value === v) x.setAttribute('checked', ''); else x.removeAttribute('checked');
    });
  }
  function readSettings() {
    const o = {};
    Object.keys(S).forEach(function (k) { o[k] = CHECKS.indexOf(k) >= 0 ? S[k].checked : S[k].value; });
    o.digest = radioValue('digest');
    o.density = radioValue('density');
    return o;
  }
  function writeSettings(o) {
    Object.keys(S).forEach(function (k) {
      if (CHECKS.indexOf(k) >= 0) {
        S[k].checked = o[k];
        if (o[k]) S[k].setAttribute('checked', ''); else S[k].removeAttribute('checked');
      } else S[k].value = o[k];
    });
    setRadio('digest', o.digest);
    setRadio('density', o.density);
    updateSettingsLive();
  }
  let saved = null;
  function sameSettings(a, b) { return Object.keys(a).every(function (k) { return a[k] === b[k]; }); }
  function markDirty() {
    const dirty = !sameSettings(readSettings(), saved);
    const st = byId('s-status');
    setText(st, dirty ? 'You have unsaved changes' : 'All changes saved');
    toggle(st, 'is-dirty', dirty);
  }
  function updateSettingsLive() {
    const name = (S.first.value.trim() + ' ' + S.last.value.trim()).trim() || 'Your name';
    setText(byId('s-preview-name'), name);
    setText(byId('s-avatar'), initials(name));
    setText(byId('s-bio-count'), String(S.bio.value.length));
    setText(byId('s-volume-out'), S.volume.value + '%');
    strength();
  }
  function strength() {
    const v = S.nw.value;
    let score = 0;
    if (v.length >= 10) score++;
    if (/[a-z]/.test(v) && /[A-Z]/.test(v)) score++;
    if (/[0-9]/.test(v)) score++;
    if (/[^A-Za-z0-9]/.test(v)) score++;
    if (v.length > 0 && v.length < 10) score = Math.min(score, 1);
    byId('s-strength').setAttribute('value', String(score));
    setText(byId('s-strength-text'), v.length === 0 ? 'Use at least 10 characters' : ['Too short', 'Weak', 'Fair', 'Good', 'Strong'][score]);
  }
  form.addEventListener('input', function (e) {
    updateSettingsLive();
    markDirty();
    if (e.target.classList && e.target.classList.contains('is-invalid')) validateSettings(false);
  });
  form.addEventListener('change', function () { updateSettingsLive(); markDirty(); });

  const URL_RE = /^https?:\/\/[^\s/$.?#][^\s]*\.[^\s]+$/i;
  function validateSettings(focusFirst) {
    const errs = [];
    function check(input, msg) { setError(input, msg); if (msg) errs.push(input); }
    check(S.first, S.first.value.trim() ? '' : 'First name is required.');
    check(S.last, S.last.value.trim() ? '' : 'Last name is required.');
    const em = S.email.value.trim();
    check(S.email, !em ? 'Work email is required.' : EMAIL_RE.test(em) ? '' : 'Enter an address like name@fernhill.example.');
    const ph = S.phone.value.trim();
    check(S.phone, ph && !PHONE_RE.test(ph) ? 'Use digits, spaces and an optional leading +.' : '');
    const web = S.web.value.trim();
    check(S.web, web && !URL_RE.test(web) ? 'Enter a full address starting with https://' : '');
    const changingPw = S.cur.value || S.nw.value || S.confirm.value;
    check(S.cur, changingPw && !S.cur.value ? 'Enter your current password to change it.' : '');
    check(S.nw, changingPw && S.nw.value.length < 10 ? 'Use at least 10 characters.' : '');
    check(S.confirm, changingPw && S.confirm.value !== S.nw.value ? 'Passwords don’t match.' : '');
    const t = Number(S.timeout.value);
    check(S.timeout, S.timeout.value === '' || isNaN(t) || t < 5 || t > 240 || t % 5 !== 0 ? 'Choose 5 to 240 minutes, in steps of 5.' : '');
    const pg = Number(S.page.value);
    check(S.page, S.page.value === '' || isNaN(pg) || pg < 10 || pg > 100 || pg % 10 !== 0 ? 'Choose 10 to 100, in steps of 10.' : '');
    // Mark the tabs that hold errors.
    $$('#settings-tabs .tab').forEach(function (tab) {
      const panel = $('[data-panel="' + attr(tab, 'data-tab') + '"]', form);
      toggle(tab, 'has-error', errs.some(function (i) { return panel.contains(i); }));
    });
    if (errs.length && focusFirst) {
      const panel = errs[0].closest('.tab-panel');
      setTab(attr(panel, 'data-panel'));
      errs[0].focus();
    }
    return errs.length === 0;
  }
  function setTab(name) {
    $$('#settings-tabs .tab').forEach(function (t) {
      const on = attr(t, 'data-tab') === name;
      toggle(t, 'is-on', on);
      t.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    $$('.tab-panel', form).forEach(function (p) { show(p, attr(p, 'data-panel') === name); });
  }
  byId('settings-tabs').addEventListener('click', function (e) {
    const t = e.target.closest('.tab');
    if (t) setTab(attr(t, 'data-tab'));
  });
  byId('settings-tabs').addEventListener('keydown', function (e) {
    if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
    const tabs = $$('#settings-tabs .tab');
    const i = tabs.indexOf(document.activeElement);
    if (i < 0) return;
    const n = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
    setTab(attr(n, 'data-tab'));
    n.focus();
    e.preventDefault();
  });
  byId('s-show').addEventListener('click', function () {
    const b = byId('s-show');
    const showing = attr(S.nw, 'type') === 'text';
    S.nw.setAttribute('type', showing ? 'password' : 'text');
    setText(b, showing ? 'Show' : 'Hide');
    b.setAttribute('aria-pressed', showing ? 'false' : 'true');
  });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!validateSettings(true)) { toast('Some settings need attention', { error: true }); return; }
    const pwChanged = !!S.nw.value;
    S.cur.value = ''; S.nw.value = ''; S.confirm.value = '';
    saved = readSettings();
    applySettings(saved);
    markDirty();
    updateSettingsLive();
    toast(pwChanged ? 'Settings saved · password changed' : 'Settings saved');
  });
  form.addEventListener('reset', function (e) {
    e.preventDefault();
    writeSettings(saved);
    validateSettings(false);
    $$('.is-invalid', form).forEach(function (i) { setError(i, ''); });
    $$('#settings-tabs .tab').forEach(function (t) { toggle(t, 'has-error', false); });
    markDirty();
    toast('Changes discarded');
  });
  function applySettings(o) {
    const name = o.first.trim() + ' ' + o.last.trim();
    ME.name = name;
    ME.first = o.first.trim();
    ME.email = o.email.trim();
    setText(byId('me-name'), name);
    setText(byId('me-avatar'), initials(name));
    setText(byId('greeting'), 'Good morning, ' + ME.first);
    const app = byId('app');
    toggle(app, 'density-compact', o.density === 'compact');
    toggle(app, 'no-snippets', !o.snippets);
    toggle(app, 'no-avatars', !o.avatars);
    const ps = Number(o.page);
    const sortChanged = state.defaultSort !== o.sort;
    state.defaultSort = o.sort;
    if (sortChanged) { state.sort = o.sort; byId('sort').value = o.sort; }
    if (ps !== state.pageSize || sortChanged) { state.pageSize = ps; state.page = 0; state.cursor = -1; }
    if (state.view === 'mail') renderList();
  }

  // ══ Keyboard ═════════════════════════════════════════════════════════════
  function typing(t) {
    if (!t || !t.tagName) return false;
    const n = t.tagName;
    return n === 'INPUT' || n === 'TEXTAREA' || n === 'SELECT' || t.isContentEditable;
  }
  document.addEventListener('keydown', function (e) {
    const k = e.key;
    if (k === 'Escape') {
      if (!confirmEl.hidden) { closeConfirm(false); e.preventDefault(); return; }
      if (closeRowMenu()) { e.preventDefault(); return; }
      if (closeMenu(true)) { e.preventDefault(); return; }
      if (e.target === searchEl && searchEl.value) { searchEl.value = ''; state.query = ''; renderList(); return; }
      if (typing(e.target)) { e.target.blur(); return; }
      if (state.view === 'mail' && selectedMsgs().length) { clearSelection(); return; }
      return;
    }
    if (!confirmEl.hidden) {
      // Keep focus inside the dialog.
      if (k === 'Tab') {
        e.preventDefault();
        const a = byId('confirm-cancel'), b = byId('confirm-ok');
        (document.activeElement === a ? b : a).focus();
      }
      return;
    }
    if (k === 'Enter' && (e.ctrlKey || e.metaKey) && state.view === 'compose') { e.preventDefault(); sendCompose(); return; }
    if (typing(e.target) || e.ctrlKey || e.metaKey || e.altKey) return;
    if (k === 'c') { e.preventDefault(); openCompose(); return; }
    if (k === 'g') { go('overview'); return; }
    if (state.view !== 'mail') return;
    const items = pageItems();
    const cur = state.cursor >= 0 ? items[state.cursor] : byMsgId[state.openId];
    if (k === 'j' || k === 'ArrowDown') { e.preventDefault(); step(1); }
    else if (k === 'k' || k === 'ArrowUp') { e.preventDefault(); step(-1); }
    else if (k === '/') { e.preventDefault(); searchEl.focus(); }
    else if (k === 'Enter' && cur && !e.target.closest('button')) { openMsg(cur.id, true); }
    else if (k === 'x' && cur) { setSelected(cur, !cur.selected); renderBulk(); }
    else if (k === 's' && cur) { setStar([cur], !cur.starred); }
    else if (k === 'e' && cur) { moveMsgs(selectedMsgs().length ? selectedMsgs() : [cur], 'archive', 'archived'); }
    else if ((k === '#' || k === 'Delete') && cur) { moveMsgs(selectedMsgs().length ? selectedMsgs() : [cur], 'trash', 'moved to Trash'); }
    else if (k === 'u' && cur) { setRead([cur], true); }
  });

  // ══ Insights: a line chart and a sketch pad on <canvas> ═══════════════════
  // Both canvases keep a bitmap of devicePixelRatio × their CSS size and draw
  // in CSS px through setTransform(dpr, …), as real apps do.
  const dpr = function () { return window.devicePixelRatio || 1; };
  function fitCanvas(cv, w, h) {
    const r = dpr();
    const bw = Math.round(w * r), bh = Math.round(h * r);
    if (cv.width !== bw) cv.width = bw;
    if (cv.height !== bh) cv.height = bh;
    const ctx = cv.getContext('2d');
    ctx.setTransform(r, 0, 0, r, 0, 0);
    return ctx;
  }

  // Orders per hour, 06:00 to 21:00 (a fixed, invented series).
  const TREND = [12, 18, 31, 47, 66, 72, 81, 77, 69, 74, 88, 96, 91, 83, 71, 58];
  const trend = { cv: byId('trend-canvas'), ctx: null, w: 0, h: 0, start: -1, progress: 0, hover: -1, raf: 0, grad: null, top: 100 };
  const T_PAD = { l: 44, r: 16, t: 14, b: 28 };
  const REVEAL_MS = 700;
  function trendX(i) { return T_PAD.l + (trend.w - T_PAD.l - T_PAD.r) * i / (TREND.length - 1); }
  function trendY(v) { return T_PAD.t + (trend.h - T_PAD.t - T_PAD.b) * (1 - v / trend.top); }
  function hourText(i) { const h = 6 + i; return (h < 10 ? '0' : '') + h + ':00'; }

  function drawTrend() {
    const x = trend.ctx, w = trend.w, h = trend.h;
    x.clearRect(0, 0, w, h);
    // grid and scale
    x.font = '11px Inter, sans-serif';
    x.textAlign = 'right';
    x.textBaseline = 'middle';
    x.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const v = trend.top * i / 4, y = Math.round(trendY(v)) + 0.5;
      x.strokeStyle = i === 0 ? '#cfd4dc' : '#eef0f3';
      x.beginPath(); x.moveTo(T_PAD.l, y); x.lineTo(w - T_PAD.r, y); x.stroke();
      x.fillStyle = '#98a2b3';
      x.fillText(fmtNum(v), T_PAD.l - 8, y);
    }
    x.textAlign = 'center';
    x.textBaseline = 'alphabetic';
    x.fillStyle = '#667085';
    x.font = '12px Inter, sans-serif';
    for (let i = 0; i < TREND.length; i += 3) x.fillText(hourText(i), trendX(i), h - 8);
    // the series, revealed left to right
    const p = trend.progress;
    x.save();
    x.beginPath();
    x.rect(0, 0, T_PAD.l + (w - T_PAD.l) * p, h);
    x.clip();
    x.beginPath();
    x.moveTo(trendX(0), trendY(0));
    for (let i = 0; i < TREND.length; i++) x.lineTo(trendX(i), trendY(TREND[i]));
    x.lineTo(trendX(TREND.length - 1), trendY(0));
    x.closePath();
    x.fillStyle = trend.grad;
    x.fill();
    x.beginPath();
    for (let i = 0; i < TREND.length; i++) {
      if (i === 0) x.moveTo(trendX(i), trendY(TREND[i])); else x.lineTo(trendX(i), trendY(TREND[i]));
    }
    x.strokeStyle = '#3a5ccc';
    x.lineWidth = 2.5;
    x.lineJoin = 'round';
    x.lineCap = 'round';
    x.stroke();
    x.restore();
    // points (shown once revealed), the hovered one larger with a guide
    for (let i = 0; i < TREND.length; i++) {
      const px = trendX(i);
      if (px > T_PAD.l + (w - T_PAD.l) * p + 0.5) break;
      const py = trendY(TREND[i]);
      if (i === trend.hover) {
        x.strokeStyle = 'rgba(58, 92, 204, 0.35)';
        x.lineWidth = 1;
        x.setLineDash([4, 3]);
        x.beginPath(); x.moveTo(Math.round(px) + 0.5, T_PAD.t); x.lineTo(Math.round(px) + 0.5, h - T_PAD.b); x.stroke();
        x.setLineDash([]);
      }
      x.beginPath();
      x.arc(px, py, i === trend.hover ? 6 : 3.5, 0, Math.PI * 2);
      x.fillStyle = '#ffffff';
      x.fill();
      x.lineWidth = 2;
      x.strokeStyle = '#3a5ccc';
      x.stroke();
    }
  }

  function trendFrame(now) {
    if (trend.start < 0) trend.start = now;
    const t = Math.min(1, (now - trend.start) / REVEAL_MS);
    trend.progress = 1 - Math.pow(1 - t, 3);
    drawTrend();
    trend.raf = t < 1 ? requestAnimationFrame(trendFrame) : 0;
  }

  // The series loads the first time (and on Refresh): a spinner over the
  // blank chart, then the reveal.
  let trendLoaded = false;
  let trendLoading = false;
  function trendLoad() {
    if (trendLoading) return;
    trendLoading = true;
    if (trend.raf) cancelAnimationFrame(trend.raf);
    trend.raf = 0;
    trend.progress = 0;
    trend.hover = -1;
    show(byId('trend-tip'), false);
    trend.ctx.clearRect(0, 0, trend.w, trend.h);
    setText(byId('trend-meta'), 'Loading…');
    show(byId('trend-loading'), true);
    byId('trend-refresh').disabled = true;
    load(function () {
      trendLoading = false;
      trendLoaded = true;
      show(byId('trend-loading'), false);
      byId('trend-refresh').disabled = false;
      trendMeta();
      if (state.view === 'insights') trendReveal();
    }, true);
  }
  function trendMeta() {
    let max = 0, total = 0;
    TREND.forEach(function (v) { total += v; if (v > max) max = v; });
    setText(byId('trend-meta'), 'Total ' + fmtNum(total) + ' · peak ' + hourText(TREND.indexOf(max)));
  }
  // The reveal starts at the next animation frame.
  function trendReveal() {
    trend.start = -1;
    trend.progress = 0;
    trend.hover = -1;
    show(byId('trend-tip'), false);
    if (trend.raf) cancelAnimationFrame(trend.raf);
    trend.raf = requestAnimationFrame(trendFrame);
  }
  byId('trend-refresh').addEventListener('click', trendLoad);

  function openInsights() {
    trend.w = trend.cv.clientWidth;
    trend.h = trend.cv.clientHeight;
    trend.ctx = fitCanvas(trend.cv, trend.w, trend.h);
    let max = 0;
    TREND.forEach(function (v) { if (v > max) max = v; });
    trend.top = niceMax(max * 1.08);
    trend.grad = trend.ctx.createLinearGradient(0, T_PAD.t, 0, trend.h - T_PAD.b);
    trend.grad.addColorStop(0, 'rgba(58, 92, 204, 0.32)');
    trend.grad.addColorStop(1, 'rgba(58, 92, 204, 0.02)');
    if (trendLoaded) { trendMeta(); trendReveal(); }
    else trendLoad();
    sketchOpen();
  }

  // Hover: the nearest point by x (hit-tested in CSS px from offsetX).
  trend.cv.addEventListener('pointermove', function (e) {
    if (!trend.ctx || trend.progress < 1) return;
    let best = -1, bestD = Infinity;
    for (let i = 0; i < TREND.length; i++) {
      const d = Math.abs(trendX(i) - e.offsetX);
      if (d < bestD) { bestD = d; best = i; }
    }
    if (bestD > (trend.w - T_PAD.l - T_PAD.r) / (TREND.length - 1)) best = -1;
    if (best === trend.hover) return;
    trend.hover = best;
    drawTrend();
    const tip = byId('trend-tip');
    if (best < 0) { show(tip, false); return; }
    setText(byId('trend-tip-x'), hourText(best) + '–' + hourText(best + 1));
    setText(byId('trend-tip-v'), fmtNum(TREND[best]) + ' orders');
    const px = trendX(best), py = trendY(TREND[best]);
    tip.style.left = Math.round(px < trend.w - 140 ? px + 12 : px - 124) + 'px';
    tip.style.top = Math.round(Math.max(0, py - 48)) + 'px';
    show(tip, true);
  });
  trend.cv.addEventListener('pointerleave', function () {
    if (trend.hover < 0) return;
    trend.hover = -1;
    drawTrend();
    show(byId('trend-tip'), false);
  });

  // ── the sketch pad ──
  const sketch = { cv: byId('sketch'), ctx: null, w: 520, h: 240, strokes: [], cur: null, color: '#1b2230', size: 5 };
  function sketchOpen() {
    sketch.ctx = fitCanvas(sketch.cv, sketch.w, sketch.h);
    sketchRedraw();
  }
  function strokeSeg(s, a, b) {
    const x = sketch.ctx;
    x.strokeStyle = s.color;
    x.lineWidth = s.size;
    x.lineCap = 'round';
    x.lineJoin = 'round';
    x.beginPath();
    x.moveTo(a[0], a[1]);
    x.lineTo(b[0], b[1]);
    x.stroke();
  }
  function strokeAll(s) {
    const x = sketch.ctx;
    x.strokeStyle = s.color;
    x.lineWidth = s.size;
    x.lineCap = 'round';
    x.lineJoin = 'round';
    x.beginPath();
    x.moveTo(s.pts[0][0], s.pts[0][1]);
    if (s.pts.length === 1) x.lineTo(s.pts[0][0] + 0.01, s.pts[0][1]);
    for (let i = 1; i < s.pts.length; i++) x.lineTo(s.pts[i][0], s.pts[i][1]);
    x.stroke();
  }
  function sketchRedraw() {
    sketch.ctx.clearRect(0, 0, sketch.w, sketch.h);
    sketch.strokes.forEach(strokeAll);
    sketchStatus();
  }
  function sketchStatus() {
    const n = sketch.strokes.length;
    setText(byId('sketch-count'), n === 0 ? 'No strokes' : n === 1 ? '1 stroke' : n + ' strokes');
    byId('sketch-undo').disabled = n === 0;
    byId('sketch-clear').disabled = n === 0;
  }
  sketch.cv.addEventListener('pointerdown', function (e) {
    if (e.button !== 0 || !sketch.ctx) return;
    sketch.cv.setPointerCapture(e.pointerId);
    sketch.cur = { color: sketch.color, size: sketch.size, pts: [[e.offsetX, e.offsetY]] };
    strokeAll(sketch.cur);
    e.preventDefault();
  });
  sketch.cv.addEventListener('pointermove', function (e) {
    const s = sketch.cur;
    if (!s) return;
    const last = s.pts[s.pts.length - 1];
    const p = [e.offsetX, e.offsetY];
    if (p[0] === last[0] && p[1] === last[1]) return;
    s.pts.push(p);
    strokeSeg(s, last, p);
  });
  function endStroke() {
    if (!sketch.cur) return;
    sketch.strokes.push(sketch.cur);
    sketch.cur = null;
    sketchStatus();
  }
  sketch.cv.addEventListener('pointerup', endStroke);
  sketch.cv.addEventListener('lostpointercapture', endStroke);
  $$('#sketch-colors .swatch').forEach(function (b) {
    b.addEventListener('click', function () {
      sketch.color = attr(b, 'data-brush-color');
      $$('#sketch-colors .swatch').forEach(function (o) { toggle(o, 'is-on', o === b); });
    });
  });
  $$('#sketch-sizes .seg-btn').forEach(function (b) {
    b.addEventListener('click', function () {
      sketch.size = Number(attr(b, 'data-brush-size'));
      $$('#sketch-sizes .seg-btn').forEach(function (o) { toggle(o, 'is-on', o === b); });
    });
  });
  byId('sketch-undo').addEventListener('click', function () {
    if (!sketch.strokes.length) return;
    sketch.strokes.pop();
    sketchRedraw();
  });
  byId('sketch-clear').addEventListener('click', function () {
    sketch.strokes = [];
    sketchRedraw();
  });
  byId('sketch-export').addEventListener('click', function () {
    byId('sketch-img').setAttribute('src', sketch.cv.toDataURL('image/png'));
    setText(byId('sketch-caption'), 'Exported PNG · ' + sketch.cv.width + ' × ' + sketch.cv.height + ' px');
  });

  // ══ Start ════════════════════════════════════════════════════════════════
  saved = readSettings();
  state.defaultSort = saved.sort;
  updateSettingsLive();
  markDirty();
  renderCounts();
  const start = (location.hash || '').replace('#', '');
  if (start === 'compose') { go('mail'); openCompose(); }
  else go(VIEWS.indexOf(start) >= 0 ? start : 'overview');
  if (state.view === 'mail') {
    // Open the newest message so the reading pane is not empty on arrival.
    computeVisible();
    if (visible.length) { state.cursor = 0; openMsg(visible[0].id, true); refreshCursor(); }
  }
  console.log('Fernhill Ops ready: ' + msgs.length + ' messages, ' + D.people.length + ' contacts');
})();
