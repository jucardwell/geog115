// Fills in the parts of the site that depend on today's date or on the course
// data in course.js: This Week, slide links, and the title-band background.
(function () {
  var C = window.COURSE;
  if (!C) return;

  function el(tag, attrs, html) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (html != null) e.innerHTML = html;
    return e;
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function iso(d) {
    return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  }
  function parse(s) { var p = s.split('-'); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function addDays(d, n) { var x = new Date(d); x.setDate(x.getDate() + n); return x; }
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var DAY = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  function label(d) { return DAY[d.getDay()] + ' ' + MON[d.getMonth()] + ' ' + d.getDate(); }
  function link(it) { return it.href ? '<a href="' + esc(it.href) + '">' + esc(it.title) + '</a>' : esc(it.title); }

  // Today in Chapel Hill, so the week flips at the same moment for everyone.
  // Add ?today=2027-02-15 to any page to preview another week.
  var today = (function () {
    var q = new URLSearchParams(location.search).get('today');
    if (q) return parse(q);
    try {
      return parse(new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date()));
    } catch (e) { var n = new Date(); return new Date(n.getFullYear(), n.getMonth(), n.getDate()); }
  })();
  var todayIso = iso(today);
  var rows = C.rows;
  function rowFor(dIso) {
    for (var i = 0; i < rows.length; i++) if (rows[i].date === dIso) return rows[i];
    return null;
  }

  document.querySelectorAll('table.schedule tr[data-date="' + todayIso + '"]').forEach(function (tr) { tr.classList.add('today'); });

  // Everything a student needs for the week, grouped. Links only.
  function weekList(wrows, monIso, friIso) {
    var groups = [];
    function item(when, body) { return '<li><span class="wl-when">' + esc(when) + '</span><span class="wl-what">' + body + '</span></li>'; }

    var listen = [];
    wrows.forEach(function (r) { (r.before || []).forEach(function (it) { listen.push(item('Before ' + r.label, link(it))); }); });
    if (!listen.length) {
      listen.push('<li><span class="wl-when"></span><span class="wl-what">Nothing to listen to this week.</span></li>');
      var nxt = rows.filter(function (r) { return r.date > friIso && (r.before || []).length; })[0];
      if (nxt) nxt.before.forEach(function (it) { listen.push(item('Before ' + nxt.label, link(it))); });
    }
    groups.push(['Listen', listen]);

    var due = [];
    rows.forEach(function (r) {
      if (r.date && r.date >= monIso && r.date <= friIso) (r.due || []).forEach(function (it) { due.push(item('Due ' + r.label, link(it))); });
    });
    if (!due.length) {
      var nd = rows.filter(function (r) { return r.date > friIso && (r.due || []).length; })[0];
      if (nd) nd.due.forEach(function (it) { due.push(item('Due ' + nd.label, link(it))); });
    }
    if (due.length) groups.push(['Due', due]);

    var act = [];
    wrows.forEach(function (r) { if (r.link) act.push(item(r.label, '<a href="' + esc(r.link) + '">' + esc(r.topic) + '</a>')); });
    if (act.length) groups.push(['In Class', act]);

    var sl = [];
    wrows.forEach(function (r) { if (r.slides && r.date <= todayIso) sl.push(item(r.label, '<a href="' + esc(r.slides) + '">' + esc(r.topic) + '</a>')); });
    if (sl.length) groups.push(['Slides', sl]);

    var box = el('div', { 'class': 'week-list' });
    groups.forEach(function (g) {
      box.appendChild(el('section', { 'class': 'wl-group' }, '<h2>' + g[0] + '</h2><ul>' + g[1].join('') + '</ul>'));
    });
    return box;
  }

  // ---- This week ---------------------------------------------------------
  var wk = document.getElementById('this-week');
  if (wk) {
    var dated = rows.filter(function (r) { return r.date; });
    var first = parse(dated[0].date), last = parse(dated[dated.length - 1].date);
    var d = today;
    if (d.getDay() === 6) d = addDays(d, 2);
    if (d.getDay() === 0) d = addDays(d, 1);
    if (d < first) d = first;
    var monday = addDays(d, 1 - d.getDay());
    var days = wk.querySelector('.week-days');
    var head = wk.querySelector('.week-label');
    if (d > last) {
      var fin = rows.filter(function (r) { return r.kind === 'final'; })[0];
      head.textContent = 'After the last class';
      days.style.gridTemplateColumns = '1fr';
      days.appendChild(el('div', { 'class': 'day' },
        '<span class="day-date">Exam period</span><span class="day-topic">' + esc(fin ? fin.topic : 'Final exam') + '</span>' +
        (fin && fin.note ? '<span class="day-sub">' + esc(fin.note) + '</span>' : '')));
    } else {
      var fri = addDays(monday, 4);
      var weekRows = [];
      [0, 2, 4].forEach(function (off) {
        var day = addDays(monday, off);
        var r = rowFor(iso(day));
        var cls = 'day', html = '<span class="day-date">' + label(day) + '</span>';
        if (!r) {
          cls += ' off';
          html += '<span class="day-topic">No class</span>';
        } else if (r.kind === 'off') {
          cls += ' off';
          var m = /^No class \((.*)\)$/.exec(r.topic);
          html += m ? '<span class="day-topic">No class</span><span class="day-sub">' + esc(m[1]) + '</span>'
            : '<span class="day-topic">' + esc(r.topic) + '</span>';
        } else {
          if (r.kind === 'activity' || r.kind === 'project') cls += ' activity';
          html += '<span class="day-topic">' + esc(r.topic) + '</span>';
          if (r.link) html += '<span class="day-links"><a href="' + esc(r.link) + '">' +
            (r.link === 'final_project.html' ? 'Final project' : 'Activity instructions') + '</a></span>';
          weekRows.push(r);
        }
        if (r && r.due && r.due.length) html += '<span class="day-due">Due: ' + r.due.map(link).join(', ') + '</span>';
        days.appendChild(el('div', { 'class': cls }, html));
      });
      var range = MON[monday.getMonth()] + ' ' + monday.getDate() + '–' +
        (fri.getMonth() !== monday.getMonth() ? MON[fri.getMonth()] + ' ' : '') + fri.getDate();
      head.textContent = range;
      wk.appendChild(weekList(weekRows, iso(monday), iso(fri)));
    }
  }

  // ---- Table of contents: drop a lone top entry (the page's own title) ----
  var tocList = document.querySelector('#TOC > ul');
  if (tocList && tocList.children.length === 1) {
    var sub = tocList.children[0].querySelector('ul');
    if (sub) { sub.classList.remove('collapse'); tocList.replaceWith(sub); }
  }

  // The This Week band on the Schedule page uses the Schedule page's ink.
  var wkSvg = document.querySelector('#this-week .contours');
  if (wkSvg && C.pageInk && C.pageInk['index.html']) wkSvg.style.stroke = C.pageInk['index.html'];

  // ---- Rhumb-line band behind every page title, in one of the map inks ----
  var tb = document.querySelector('#title-block-header');
  if (tb && tb.querySelector('h1') && C.background) {
    var name = (location.pathname.split('/').pop() || 'index.html');
    var hsh = 0;
    for (var ci = 0; ci < name.length; ci++) hsh = (hsh * 31 + name.charCodeAt(ci)) >>> 0;
    var col = (C.pageInk && C.pageInk[name]) || C.bandColors[hsh % C.bandColors.length];
    var holder = document.createElement('div');
    holder.innerHTML = C.background;
    var svgEl = holder.firstElementChild;
    if (svgEl) {
      svgEl.style.stroke = col;
      // Show a different piece of the pattern on each page.
      var dx = (hsh % 9 - 4) * 110, dy = ((hsh >>> 4) % 5 - 2) * 45;
      svgEl.setAttribute('viewBox', dx + ' ' + dy + ' 1200 320');
      tb.classList.add('has-contours');
      tb.insertBefore(svgEl, tb.firstChild);
    }
  }


  // ---- Semester progress: one segment per week, in the ink of its part ----
  var pg = document.getElementById('progress');
  if (pg) {
    var pd = rows.filter(function (r) { return r.date; });
    var pStart = parse(pd[0].date), pEnd = parse(pd[pd.length - 1].date);
    var wk = {}, order = [];
    pd.forEach(function (r) { if (!wk[r.week]) { wk[r.week] = []; order.push(r.week); } wk[r.week].push(r); });
    var units = C.units || [];
    var curWeek = null;
    order.forEach(function (w) {
      var mon = addDays(parse(wk[w][0].date), 1 - parse(wk[w][0].date).getDay());
      if (today >= mon && today <= addDays(mon, 6)) curWeek = w;
    });
    var track = pg.querySelector('.pb-track'), partsRow = pg.querySelector('.pb-parts');
    track.style.gridTemplateColumns = partsRow.style.gridTemplateColumns = 'repeat(' + order.length + ', minmax(0, 1fr))';
    var spans = [];
    order.forEach(function (w, i) {
      var rs = wk[w], cnt = {}, u = rs[0].unit;
      rs.forEach(function (r) { if (r.kind !== 'off') cnt[r.unit] = (cnt[r.unit] || 0) + 1; });
      Object.keys(cnt).forEach(function (k) { if (cnt[k] > (cnt[u] || 0)) u = +k; });
      var ink = units[u] ? units[u].color : '#1A1A1A';
      var off = rs.every(function (r) { return r.kind === 'off'; });
      var lastDay = parse(rs[rs.length - 1].date);
      var state = curWeek === w ? 'now' : (lastDay < today ? 'done' : 'ahead');
      var seg = el('div', { 'class': 'pb-seg ' + state + (off ? ' off' : ''), title: 'Week ' + w + (off ? ' (no class)' : '') });
      seg.style.setProperty('--ink', ink);
      seg.innerHTML = '<span>' + esc(w) + '</span>';
      track.appendChild(seg);
      if (!off) {
        if (spans.length && spans[spans.length - 1].u === u) spans[spans.length - 1].end = i;
        else spans.push({ u: u, start: i, end: i });
      }
    });
    spans.forEach(function (sp) {
      var unit = units[sp.u]; if (!unit) return;
      var lab = el('div', { 'class': 'pb-part' }, '<b>' + esc(unit.part) + '</b> <span>' + esc(unit.name) + '</span>');
      lab.style.gridColumn = (sp.start + 1) + ' / ' + (sp.end + 2);
      lab.style.setProperty('--ink', unit.color);
      partsRow.appendChild(lab);
    });
    var cap = pg.querySelector('.pb-cap');
    if (today < pStart) cap.remove();
    else if (today > pEnd) cap.innerHTML = '<b>Classes are over.</b> All ' + order.length + ' weeks done.';
    else {
      var cr = wk[curWeek] || [], cu = units[(cr.filter(function (r) { return r.kind !== 'off'; })[0] || cr[0] || {}).unit];
      var isOff = cr.length && cr.every(function (r) { return r.kind === 'off'; });
      cap.innerHTML = '<b>Week ' + esc(curWeek) + ' of ' + order.length + '</b>' +
        (isOff ? ' · No class this week' : (cu ? ' · ' + esc(cu.part) + ': ' + esc(cu.name) : ''));
    }
  }

  // ---- Draft pages (course/drafts.txt): tag in the menu, banner on the page ----
  var drafts = C.drafts || [];
  if (drafts.length) {
    var slugOf = function (href) { return (href || '').split('#')[0].split('?')[0].split('/').pop().replace(/\.html$/, '') || 'index'; };
    document.querySelectorAll('.course-nav a, .plain-list a').forEach(function (a) {
      if (a.closest('.episodes')) return;
      if (drafts.indexOf(slugOf(a.getAttribute('href'))) >= 0 && !a.querySelector('.draft-tag')) {
        a.insertAdjacentHTML('beforeend', ' <span class="draft-tag">Draft</span>');
      }
    });
    if (drafts.indexOf(slugOf(location.pathname)) >= 0) {
      var main = document.querySelector('main') || document.body;
      main.insertBefore(el('div', { 'class': 'draft-banner', role: 'note' },
        '<b>Draft.</b>'), main.firstChild);
    }
  }
})();
