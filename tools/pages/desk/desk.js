/* What the sidebar and the search do, on a window from 600px up, and where what a pressed cell or work says is read. */
(() => {
  'use strict';
  const root = document.documentElement, phone = matchMedia('(max-width: 599.98px), (max-height: 499px) and (pointer: coarse)'), mq = { get matches() { return !phone.matches; }, addEventListener: (...a) => phone.addEventListener(...a) };
  const $ = (s, el = document) => el.querySelector(s), $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const ME = $('.app') ? 'index' : (location.pathname.split('/').pop() || 'guide.html').replace('.html', '');
  const FILE = { guide: 'guide.html', index: 'index.html', philosophy: 'philosophy.html', benchmark: 'benchmark.html' };
  const PAGES = [['guide', 'menu_book', 'ガイド', 'Guide'], ['index', 'account_tree', 'ワークフロー', 'Workflow'], ['philosophy', 'lightbulb', '考え方', 'Ideas'], ['benchmark', 'monitoring', 'ベンチマーク', 'Benchmark']];
  const en = () => root.lang === 'en', both = (j, e) => `<span lang="ja">${j}</span><span lang="en">${e}</span>`;
  const ic = n => `<span class="icon" aria-hidden="true">${n}</span>`;
  const make = (tag, cls, html) => { const e = document.createElement(tag); e.className = cls; if (html) e.innerHTML = html; return e; };
  const withPlace = (page, at) => FILE[page] + '#lang=' + root.lang + (root.dataset.theme ? '&theme=' + root.dataset.theme : '') + (at ? '&' + at : '');

  /* The sidebar stands in the page itself; its width is side.js's */
  const bar = $('.dk-bar'), tree = $('.dk-tree', bar), side = window.DD_SIDE, line = matchMedia('(max-width: 899px)');
  const said = () => {   // what each button does, in the language shown, for the pointer that rests on it
    $$('[data-label-ja]', bar).forEach(b => { b.title = b.dataset[en() ? 'labelEn' : 'labelJa']; });
    $('[data-dk="side"]', bar).setAttribute('aria-expanded', String(line.matches ? root.classList.contains('dk-toc') : !root.classList.contains('dk-min')));
  };
  const row = (html, on, press, cls = '') => { const b = make('button', 'dk-row sl ' + cls, html); b.type = 'button'; if (on) b.setAttribute('aria-current', 'true'); b.addEventListener('click', press); return b; };
  const sight = () => { const at = $('[aria-current]', tree); if (at) at.scrollIntoView({ block: 'nearest' }); };

  let place = () => {};   // opens a place of this page by its key
  if (ME === 'index') {
    /* The workflow: its own controls move it; the sidebar shows where it is and names every step */
    const WAYS = [['aria', 'Aria', 'Aria'], ['sonata', 'Sonata', 'Sonata'], ['symphony', 'Symphony', 'Symphony'], ['shape', 'DDLが監視するプロジェクト', 'Projects DDL watches'], ['project', 'プロジェクトの1日', 'The project’s day'], ['ddl', 'DDLの1日', 'DDL’s day']];
    const TIMES = [[1, '朝', 'Morning'], [3, '昼', 'Daytime'], [10, 'リリース', 'Release'], [14, '夜', 'Night']];
    const now = () => { const a = $('.pswitch [data-go][aria-current]'); return a && a.dataset.go; };
    const enter = (w, n) => { if (now() !== w) $(`.pswitch [data-go="${w}"]`).click(); if (n) { const p = $(`#step-row .sp[data-n="${n}"]`); if (p) p.click(); } else if (!$('#to-ov').disabled) $('#to-ov').click(); };
    place = k => { const [w, n] = k.split(':'); enter(w === 'forms' ? (['aria', 'sonata'].includes(now()) ? now() : 'aria') : w, +n || 0); };
    let last = '';
    const draw = () => {
      const w = now(), cur = $('#step-row .sp[aria-current]'), n = cur ? +cur.dataset.n : 0, key = [w, n, root.lang, $$('#step-row .sp').length].join();
      if (key === last) return;
      last = key;
      tree.replaceChildren(...WAYS.flatMap(([id]) => {
        const rows = [];
        if (id !== w || !['aria', 'sonata', 'project', 'ddl'].includes(id)) return rows;
        const long = id === 'project' || id === 'ddl';
        $$('#step-row .sp').forEach(p => {
          const k = +p.dataset.n, t = long && TIMES.find(x => x[0] === k);
          if (t) rows.push(make('p', 'dk-kind', both(t[1], t[2])));
          rows.push(row(`<span class="dk-n">${k}</span><span>${p.title}</span>`, k === n, () => enter(id, k)));
        });
        return rows;
      }));
      sight();
    };
    new MutationObserver(draw).observe($('#step-row'), { subtree: true, childList: true, attributes: true, attributeFilter: ['aria-current'] });
    new MutationObserver(draw).observe($('.pswitch'), { subtree: true, attributes: true, attributeFilter: ['aria-current'] });
    new MutationObserver(() => { last = ''; draw(); }).observe(root, { attributes: true, attributeFilter: ['lang'] });
    draw();
  } else {
    /* A page that is read, from top to bottom; its chapters are links in the sidebar */
    const stage = $('.dk-stage'), main = $('main', stage);   // a page opened as a phone's has another <main> before it
    // A figure whose letters would be too small is told from top to bottom, as it is on a phone; a table too wide for
    // the room is read a row at a time, each cell with its column's name
    const drawn = document.getElementById('dd-phone-figures');
    if (drawn && window.PH && PH.figure) {
      const told = JSON.parse(drawn.textContent);
      $$('figure.fig', main).forEach((fig, i) => {
        const f = told.find(x => x.n === i + 1), svg = $('svg', fig);
        if (!f || !svg) return;
        const t = PH.figure(f, '');
        t.className = 'dk-told';
        (svg.closest('.scroll') || svg).after(t);
        fig.classList.add('dk-two');
        const picks = $$('#chain-picks button'), has = b => b.groups.some(g => g.items.some(x => (x.ideas || []).includes(now())));
        const now = () => picks.findIndex(b => b.getAttribute('aria-pressed') === 'true') + 1;
        if (!picks.length || !f.tabs.some(b => b.groups.some(g => g.items.some(x => x.ideas)))) return;
        // The ideas pressed in the figure told, in the drawn one or in the table are one choice, shown in each
        const show = () => $$('[data-idea]', t).forEach(b => {
          b.setAttribute('aria-pressed', String(+b.dataset.idea === now()));
          b.closest('.fx').classList.toggle('dk-lit', !!$('[aria-pressed="true"]', b.closest('.fx')));
        });
        t.addEventListener('click', ev => { const b = ev.target.closest('[data-idea]'); if (b) picks[b.dataset.idea - 1].click(); else show(); });
        new MutationObserver(() => {
          if (!$(`[data-idea="${now()}"]`, t)) { const k = f.tabs.findIndex(has); if (k >= 0) { const was = document.activeElement; $(`[data-tab="${k}"]`, t).click(); document.activeElement.blur(); if (was) was.focus({ preventScroll: true }); } }
          show();
        }).observe($('#chain-picks'), { subtree: true, attributes: true, attributeFilter: ['aria-pressed'] });
        show();
      });
    }
    $$('.map, .chains', main).forEach(t => {
      const heads = $$('thead th', t);
      $$('tbody tr', t).forEach(r => Array.from(r.cells).forEach((c, i) => {
        if (!i || !heads[i]) return;
        if (!c.textContent.trim()) c.classList.add('dk-none');
        c.prepend(make('span', 'dk-h', heads[i].innerHTML));
      }));
    });
    const chapters = $$('a', tree);
    const places = chapters.map((link, i) => {
      const id = link.hash.slice(1);
      return { link, of: link.dataset.of || '', id, el: i ? document.getElementById(id) : main.firstElementChild };
    });

    /* What a pressed cell or work says: beside the table where there is room, else right below the row that was pressed */
    const panel = ME === 'benchmark' ? $('#day') : ME === 'philosophy' ? $('#work') : null;
    const home = panel && { parent: panel.parentElement, next: panel.nextSibling };
    const NEED = ME === 'benchmark' ? 72 : Infinity;
    let pressed = null, under = null;
    // What was observed is read in full width below the table; the page the model built stays beside the cells
    const wide = panel && ME === 'benchmark' && make('div', 'dk-observed'), board = $('.board', main);
    let seenOf = '';
    const split = () => {
      if (!wide) return;
      const day = pressed ? pressed.dataset.model + pressed.dataset.way : '';
      if (wide.firstChild && day !== seenOf) { wide.replaceChildren(); wide.remove(); }
      const fresh = $('.seen', panel), room = stage.classList.contains('dk-beside'), why = $('.day-parts dl:nth-of-type(3)', panel);
      if (room && fresh) {
        wide.replaceChildren(...(why ? [why] : []), fresh);
        const of = $('h3', panel), way = $('.lane-of', panel);
        if (of && !$('.dk-of', fresh)) $('h4', fresh).append(make('span', 'dk-of', `${of.innerHTML} · ${way.innerHTML}`));
        board.closest('.scroll').after(wide);
        seenOf = day;
      } else if (!room && wide.firstChild) {
        if (!fresh) $('.day-parts > div', panel).append(...wide.childNodes);
        wide.replaceChildren(); wide.remove();
      }
    };
    if (wide) new MutationObserver(split).observe(panel, { childList: true });
    const seat = () => {
      if (!panel) return;
      split();
      const room = mq.matches && stage.clientWidth / parseFloat(getComputedStyle(root).fontSize) >= NEED;
      stage.classList.toggle('dk-beside', room);
      const line = !room && mq.matches && pressed && pressed.closest('tr');
      if (line) {
        if (!under) { under = make('tr', 'dk-under'); under.append(document.createElement('td')); }
        under.firstChild.colSpan = line.cells.length;
        if (line.nextElementSibling !== under) line.after(under);
        if (panel.parentElement !== under.firstChild) under.firstChild.append(panel);
      } else {
        if (panel.parentElement !== home.parent) home.parent.insertBefore(panel, home.next);
        if (under) under.remove();
      }
      split();
    };
    // The pressed day is in the address in the phone's own words, so that a link and a narrowed window keep it, beside
    // the language and the light a link had asked for
    const beside = k => '#' + [...location.hash.slice(1).split('&').filter(p => /^(lang|theme)=/.test(p)), k].join('&');
    const nameOf = t => t && t.dataset.model ? `day=${t.dataset.model}&way=${t.dataset.way}` : '', dayOf = t => beside(nameOf(t));
    let returning = false;
    // Back leads from a day to the place it was opened from; the days pressed one after another take each other's place.
    // Every place in the history keeps the day that was pressed there
    const keep = () => history.replaceState({ ...history.state, day: nameOf(pressed) }, '');
    const go = k => history.pushState({ day: nameOf(pressed) }, '', beside(k));
    const toDay = (t, over) => {
      if (over || location.hash === dayOf(t)) history.replaceState({ ...history.state, day: nameOf(t) }, '', dayOf(t)); else history.pushState({ day: nameOf(t) }, '', dayOf(t));
    };
    // Seated before the page's own answer to the press, so that it finds the words where they will be read
    main.addEventListener('click', ev => {
      const c = ev.target.closest('.map .chip, .tile[data-model]');
      if (!c || !mq.matches) return;
      pressed = c; seat();
      if (returning) return;
      if (c.dataset.model) toDay(c, /(^#|&)day=/.test(location.hash));
      if (stage.classList.contains('dk-beside')) return;
      setTimeout(() => {
        const from = c.closest('tr').getBoundingClientRect(), words = under.getBoundingClientRect();
        if (words.top > innerHeight * 0.55 || from.top < 64) scrollBy({ top: from.top - 72, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
      }, 0);
    }, true);
    new ResizeObserver(seat).observe(stage);
    seat();

    // Which chapter is being read: the last one whose heading has passed the upper third of the window
    let at = null, asked = 0;
    const read = () => {
      const line = innerHeight / 3, end = innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
      const now = end && scrollY > 0 ? places[places.length - 1] : places.filter(p => p === places[0] || p.el.getBoundingClientRect().top < line).pop();
      if (now === at) return;
      at = now;
      places.forEach(p => {
        if (p === at) p.link.setAttribute('aria-current', 'location'); else p.link.removeAttribute('aria-current');
        p.link.hidden = !!p.of && p.of !== (at.of || at.id);
      });
      const box = tree.getBoundingClientRect(), r = at.link.getBoundingClientRect();
      if (r.height && (r.top < box.top + 8 || r.bottom > box.bottom - 32)) tree.scrollTop += r.top - box.top - box.height / 3;
    };
    addEventListener('scroll', () => { cancelAnimationFrame(asked); asked = requestAnimationFrame(read); }, { passive: true });
    new ResizeObserver(read).observe(main);
    const { spot } = PH;
    const tileOf = k => { const m = /^day=([^&]*)(?:&way=(\w+))?/.exec(k || ''); return m && ($(`.tile[data-model="${m[1]}"][data-way="${m[2]}"]`, main) || $(`.tile[data-model="${m[1]}"]`, main)); };
    place = k => {
      const t = tileOf(k);
      if (t) { if (!location.hash.includes(k)) toDay(t); t.click(); t.scrollIntoView({ block: 'center' }); } else if (k === 'top') { if (scrollY) go('top'); scrollTo({ top: 0 }); } else { const h = spot(k); if (h) { go(k); h.scrollIntoView({ block: 'start' }); } }
    };
    const dayIn = parts => { const day = parts.find(p => p.startsWith('day=')); return day && [day, ...parts.filter(p => p.startsWith('way='))].join('&'); };
    // Back and forward press the day of the place they lead to again; before the first one the page is as it was opened.
    // A chapter's link is a new place, which takes the pressed day along
    addEventListener('popstate', ev => {
      if (!mq.matches || ME !== 'benchmark') return;
      const been = !!ev.state && typeof ev.state.day === 'string', y = scrollY;
      const t = tileOf(been ? ev.state.day : dayIn(location.hash.slice(1).split('&')));
      if (t !== pressed && (t || been)) {
        returning = true; (t || $('.tile[data-model]', main)).click(); returning = false;
        if (!t) { pressed = null; seat(); }
        scrollTo({ top: y, behavior: 'instant' });
      }
      keep();
    });
    // The language, the light and a chapter's link write the address anew
    if (ME === 'benchmark') addEventListener('click', ev => { if (mq.matches && ev.target.closest('[data-lang], [data-theme-choice], a[href^="#"]')) setTimeout(keep); });
    const parts = location.hash.slice(1).split('&'), wanted = dayIn(parts);
    const named = !wanted && parts.map(p => p && !p.includes('=') && spot(p)).find(Boolean);
    if (ME === 'benchmark' && mq.matches) keep();
    if (wanted) requestAnimationFrame(() => place(wanted));
    if (named) {
      let mine = true;
      const land = () => { if (mine) named.scrollIntoView({ block: 'start', behavior: 'instant' }); };
      const over = () => { mine = false; };
      ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(k => addEventListener(k, over, { once: true, passive: true, capture: true }));
      const grown = new ResizeObserver(land);
      grown.observe(main);
      requestAnimationFrame(() => requestAnimationFrame(land));
      if (document.fonts) document.fonts.ready.then(land);
      setTimeout(() => { land(); over(); grown.disconnect(); }, 1500);
    }
  }

  /* Finding */
  const find = make('dialog', 'dk-find', `<label>${ic('search')}<input type="text" autocomplete="off" spellcheck="false"></label><div class="dk-hits"></div>`);
  document.body.append(find);
  const input = $('input', find), hits = $('.dk-hits', find), all = JSON.parse($('#dd-desk-index').textContent);
  const safe = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  let on = 0, found = [];
  const mark = () => { $$('.dk-hit', hits).forEach((b, i) => { b.classList.toggle('on', i === on); if (i === on) b.scrollIntoView({ block: 'nearest' }); }); };
  const look = () => {
    const L = en() ? 1 : 0, q = input.value.trim().toLowerCase(), has = s => s.toLowerCase().includes(q);
    const day = { project: ['プロジェクトの1日', 'The project’s day'], ddl: ['DDLの1日', 'DDL’s day'], forms: ['Aria、Sonata', 'Aria, Sonata'] };
    found = all.filter(e => q ? [...e.t, ...(e.a || [])].some(has) : !e.sub && e.p === ME && !/^(ddl|forms):/.test(e.k)).slice(0, 40);
    const words = q ? window.DDL_GLOSSARY.filter(d => has(d.ja || '') || has(d.en || '')).slice(0, 6) : [];
    let html = '', n = 0;
    PAGES.forEach(([p, , j, e]) => { const mine = found.filter(x => x.p === p); if (!mine.length) return; html += `<h4>${L ? e : j}</h4>` + mine.map(x => `<button type="button" class="dk-hit" data-i="${found.indexOf(x)}"><span>${safe(x.t[L])}</span>${p === 'index' ? `<small>${day[x.k.split(':')[0]][L]} ${x.k.split(':')[1]}</small>` : ''}</button>`).join(''); n += mine.length; });
    if (words.length) html += `<h4>${L ? 'Glossary' : '用語'}</h4>` + words.map(d => `<div class="dk-word"><b>${safe((L ? d.en : d.ja) || d.ja || d.en)}</b><span>${safe(d.def ? (L ? d.def.en : d.def.ja) || '' : '')}</span></div>`).join('');
    hits.innerHTML = html || `<p class="dk-nothing">${L ? 'Nothing has this in its name.' : 'この言葉を含む章、ステップ、モデル、用語はありません。'}</p>`;
    on = 0; mark();
  };
  const take = b => { if (!b) return; const e = found[+b.dataset.i]; find.close(); if (e.p === ME) { const x = $('.sheet.open [data-close]'); if (x) x.click(); place(e.k); } else location.href = withPlace(e.p, e.p === 'index' ? (([w, n]) => w === 'forms' ? 'aria&step=' + n : 'project=' + w + '&step=' + n)(e.k.split(':')) : e.k); };
  mq.addEventListener('change', () => { if (!mq.matches && find.open) find.close(); });   // the phone's screens have their own way to find
  const ask = () => { if (!mq.matches || find.open) return; input.value = ''; input.placeholder = en() ? 'A chapter, a step, a model or a word' : '章、ステップ、モデル、用語を探す'; look(); find.showModal(); };
  input.addEventListener('input', look);
  find.addEventListener('keydown', ev => {
    ev.stopPropagation();
    const list = $$('.dk-hit', hits);
    if (ev.isComposing) return;
    if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') { on = Math.max(0, Math.min(list.length - 1, on + (ev.key === 'ArrowDown' ? 1 : -1))); mark(); if (list[on] && hits.contains(document.activeElement)) list[on].focus(); ev.preventDefault(); }
    else if (ev.key === 'Enter') { take(list[on]); ev.preventDefault(); }
  });
  hits.addEventListener('focusin', ev => { const at = $$('.dk-hit', hits).indexOf(ev.target); if (at >= 0 && at !== on) { on = at; mark(); } });   // Tab chooses too
  find.addEventListener('click', ev => { if (ev.target === find) find.close(); else take(ev.target.closest('.dk-hit')); });

  bar.addEventListener('click', ev => {
    const b = ev.target.closest('[data-dk]'), a = ev.target.closest('a[data-page]');
    if (a && a.dataset.page === ME) { ev.preventDefault(); if (ME === 'index') { const t = $('[data-go="top"]'); if (t) t.click(); } else place('top'); return; }
    if (!b) return;
    const k = b.dataset.dk;
    if (k === 'side') { if (line.matches) root.classList.toggle('dk-toc'); else side.flip(); said(); }
    if (k === 'find') ask();
  });
  // The pressed choice of language or light gives way to the other one, which takes the keyboard's place
  $$('.dk-foot [data-lang], .dk-foot [data-theme-choice]', bar).forEach(b => b.addEventListener('click', ev => {
    if (ev.detail === 0) { const other = $$('button', b.parentElement).find(x => x !== b); if (other) other.focus(); }
    said();
  }));
  addEventListener('keydown', ev => { if ((ev.metaKey || ev.ctrlKey) && !ev.altKey && ev.key.toLowerCase() === 'k' && mq.matches) { ev.preventDefault(); ev.stopPropagation(); ask(); } }, true);
  addEventListener('resize', () => { side.fold(); said(); });
  // The chapters opened from the line on top close when one is chosen, and when the page is pressed or Escape is
  const shut = () => { if (root.classList.contains('dk-toc')) { root.classList.remove('dk-toc'); said(); } };
  tree.addEventListener('click', ev => { if (ev.target.closest('a, button')) shut(); });
  document.addEventListener('pointerdown', ev => { if (!ev.target.closest('.dk-tree, [data-dk="side"]')) shut(); });
  addEventListener('keydown', ev => { if (ev.key === 'Escape' && root.classList.contains('dk-toc')) { ev.preventDefault(); ev.stopPropagation(); shut(); $('[data-dk="side"]', bar).focus(); } }, true);   // before the workflow, which goes up a level
  line.addEventListener('change', shut);
  // The icons come from the network; without them the sidebar says its names
  if (document.fonts) {
    const bare = faces => root.classList.toggle('dk-bare', !(faces && faces.length));
    document.fonts.load('24px "Material Symbols Rounded"').then(bare, bare);
  }
  // Paper is white: a page read in the dark is printed in its light colors
  let light = null;
  addEventListener('beforeprint', () => { light = root.dataset.theme || ''; root.dataset.theme = 'light'; });
  addEventListener('afterprint', () => { if (light === null) return; if (light) root.dataset.theme = light; else delete root.dataset.theme; light = null; });
  said();
})();
