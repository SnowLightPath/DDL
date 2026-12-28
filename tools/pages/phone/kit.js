/* What the phone's four pages share: the bar under the thumb, the sheet from below, the way back, and the figures. */
window.PH = (() => {
  const root = document.documentElement, ph = document.querySelector('.phone');
  const mq = matchMedia('(max-width: 599.98px), (max-height: 499px) and (pointer: coarse)');
  const both = (j, e) => `<span lang="ja">${j}</span><span lang="en">${e}</span>`;
  const ic = n => `<span class="icon" aria-hidden="true">${n}</span>`;
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isDark = () => (root.dataset.theme || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark';
  const PAGES = [['menu_book', 'ガイド', 'Guide', 'guide.html'], ['account_tree', 'ワークフロー', 'Workflow', 'index.html'], ['lightbulb', '考え方', 'Ideas', 'philosophy.html'], ['monitoring', 'ベンチマーク', 'Benchmark', 'benchmark.html']];
  const nav = me => `<nav class="ph-nav">${PAGES.map(([i, j, e, to]) => `<a ${to === me ? 'href="#" data-ph="home" aria-current="page"' : `href="${to}"`}>${ic(i)}${both(j, e)}</a>`).join('')}</nav>`;
  const bar = (j, e) => `<header class="ph-top"><b>${both(j, e)}</b><button type="button" class="ph-ib" data-ph="lang">${both('English', '日本語')}</button><button type="button" class="ph-ib" data-ph="theme" aria-label="${root.lang === 'en' ? 'Light or dark' : '明るさ'}">${ic(isDark() ? 'light_mode' : 'dark_mode')}</button></header>`;
  const back = (j, e) => `<header class="ph-top ph-in"><button type="button" class="ph-ib" data-ph="back" aria-label="${root.lang === 'en' ? 'Back' : '戻る'}">${ic('arrow_back')}</button><b role="heading" aria-level="1">${both(j, e)}</b></header>`;
  const seg = (name, items, on) => `<div class="ph-seg" role="group">${items.map(([k, j, e]) => `<button type="button" data-seg="${name}" data-to="${k}" aria-pressed="${k === on}">${both(j, e || j)}</button>`).join('')}</div>`;
  const copy = node => {
    const c = node.cloneNode(true);
    [c, ...c.querySelectorAll('[id]')].forEach(x => x.removeAttribute('id'));
    const words = document.createTreeWalker(c, NodeFilter.SHOW_TEXT);
    while (words.nextNode()) if (words.currentNode.data.includes('/**')) words.currentNode.data = words.currentNode.data.replace(/\/\*\*/g, '/');
    return c;
  };
  /* How deep the address stands above the page's first screen, what was pressed last, and what waits for the way back */
  const deep = () => (history.state && history.state.in) || 0;
  let pressed = null, title = null, then = null;
  function sheet(title, inside) {
    const scrim = document.createElement('div'), s = document.createElement('section');
    scrim.className = 'ph-scrim'; scrim.dataset.ph = 'down'; s.className = 'ph-sheet'; s.setAttribute('role', 'dialog');
    s.setAttribute('aria-modal', 'true'); s.setAttribute('aria-labelledby', 'ph-sheet-name');
    s.innerHTML = `<div class="ph-grab"><div id="ph-sheet-name">${title}</div><button type="button" class="ph-ib" data-ph="down" aria-label="${root.lang === 'en' ? 'Close' : '閉じる'}">${ic('close')}</button></div><div class="ph-rest"></div>`;
    if (typeof inside === 'string') s.lastElementChild.innerHTML = inside; else s.lastElementChild.append(...inside);
    s.opener = pressed;
    [...ph.children].forEach(x => { x.inert = true; });
    ph.append(scrim, s);
    s.querySelector('[data-ph="down"]').focus({ preventScroll: true });
    history.pushState({ in: deep() + 1 }, '', location.hash);
  }
  const shut = () => {
    const s = ph.querySelector('.ph-sheet');
    if (!s) return false;
    s.remove(); ph.querySelector('.ph-scrim').remove();
    [...ph.children].forEach(x => { x.inert = false; });
    if (s.opener && s.opener.isConnected) s.opener.focus({ preventScroll: true });
    return true;
  };
  // What a press in a sheet leads to comes after the sheet's own step back, so that Back never returns to it
  const leave = f => { if (then) return; if (!ph.querySelector('.ph-sheet')) { f(); return; } then = f; history.back(); };
  const up = from => {
    const f = () => { if (location.hash.length > 1) history.replaceState(null, '', '#'); own.route(from); };
    if (then) return;
    if (deep()) { then = f; history.go(-deep()); } else f();
  };
  // A screen drawn anew takes the pressed button with it: the keyboard goes on from the same button, the new title or the next answer
  function settle(same) {
    if (ph.querySelector('.ph-sheet') || (document.activeElement && document.activeElement !== document.body)) return;
    const h = ph.querySelector('h1, [role="heading"]'), to = (same && ph.querySelector(same)) || (h !== title ? h : ph.querySelector('.ph-act .ph-next, .ph-act .ph-main, .ph-act button'));
    if (!to) return;
    if (to === h) h.tabIndex = -1;
    to.focus({ preventScroll: true });
  }
  const slide = (node, from) => { if (from && !still()) node.animate([{ opacity: 0, transform: `translateX(${from * 32}px)` }, { opacity: 1, transform: 'none' }], { duration: 300, easing: 'cubic-bezier(.05,.7,.1,1)' }); };

  /* A table read one row at a time: the row's name on top, each column's name beside what it holds */
  function cards(table) {
    const heads = [...table.querySelectorAll('thead th, tr:first-child > th')].map(h => h.innerHTML);
    const rows = [...table.querySelectorAll('tr')].filter(r => r.querySelector('td'));
    const list = document.createElement('ul');
    list.className = 'ph-cards';
    // Rows that share their first cell are one card: what each row asks beside what it answers
    const groups = [];
    let spans = 0;
    rows.forEach(r => {
      const cells = [...r.children], under = spans > 0 || !cells[0].textContent.trim(), rest = spans > 0 ? cells : cells.slice(1);
      spans = spans > 0 ? spans - 1 : cells[0].rowSpan - 1;
      const g = groups.at(-1);
      if (g && (under || g.first === cells[0].innerHTML)) g.rows.push(rest); else groups.push({ first: cells[0].innerHTML, rows: [rest] });
    });
    const pair = (k, c) => c.textContent.trim() ? `<div>${k ? `<dt>${k}</dt>` : ''}<dd>${c.innerHTML}</dd></div>` : '';
    groups.forEach(g => {
      const li = document.createElement('li'), one = g.rows.length === 1;
      li.innerHTML = `${heads[0] && heads[0].trim() && heads[1] && one ? `<small>${heads[0]}</small>` : ''}<h4>${g.first}</h4>`
        + (one && g.rows[0].length === 1 && !heads[1] ? `<p>${g.rows[0][0].innerHTML}</p>`
          : `<dl>${g.rows.map(cells => one || cells.length < 2 ? cells.map((c, i) => pair(heads[i + 1], c)).join('') : pair(cells[0].innerHTML, cells[1]) + cells.slice(2).map((c, i) => pair(heads[i + 3], c)).join('')).join('')}</dl>`);
      list.append(li);
    });
    return list;
  }

  /* A figure told for the phone (figures.md says the form) */
  const say = p => p ? both(p[0], p[1]) : '';
  const box = (i, n) => `<div class="fx${i.off ? ' off' : i.who ? ' w-' + i.who : ''}">${n ? `<i>${n}</i>` : ''}<div><b>${say(i.t)}</b>${i.s ? `<small>${say(i.s)}</small>` : ''}${i.ideas ? `<span class="fx-ideas">${i.ideas.map(k => `<button type="button" data-idea="${k}">${both('考え方' + k, 'Idea ' + k)}</button>`).join('')}</span>` : ''}</div></div>`;
  function group(g) {
    const head = (g.h ? `<h5>${say(g.h)}</h5>` : '') + (g.note ? `<p class="fx-note">${say(g.note)}</p>` : '');
    if (g.as === 'chips') return head + `<ul class="fx-chips">${g.items.map(i => `<li class="${i.who ? 'w-' + i.who : ''}">${say(i.t)}${i.s ? ` <small>${say(i.s)}</small>` : ''}</li>`).join('')}</ul>`;
    if (g.as === 'pair') return head + `<ul class="fx-pairs">${g.items.map(i => `<li>${box(i.a)}<span class="fx-via">${i.via ? say(i.via) : ''}${ic('arrow_forward')}${i.both ? ic('arrow_back') : ''}</span>${box(i.b)}</li>`).join('')}</ul>`;
    const flow = g.as === 'flow';
    return head + `<ol class="fx-${flow ? 'flow' : 'list'}">${g.items.map((i, n) => `<li>${flow && n ? `<span class="fx-via">${ic('arrow_downward')}${i.via ? say(i.via) : ''}</span>` : ''}${box(i, flow ? n + 1 : 0)}</li>`).join('')}</ol>`
      + (g.back ? `<p class="fx-back">${ic('replay')}<span>${say(g.back.say)}<small>${both(`${g.back.to}に戻る`, `Back to ${g.back.to}`)}</small></span></p>` : '');
  }
  function figure(f, title) {
    const el = document.createElement('figure');
    el.className = 'ph-fig';
    const show = k => {
      const t = f.tabs[k];
      el.innerHTML = (title ? `<figcaption>${title}</figcaption>` : '')
        + (f.tabs.length > 1 ? `<div class="ph-tabs" role="group">${f.tabs.map((x, i) => `<button type="button" data-tab="${i}" aria-pressed="${i === k}">${say(x.name)}</button>`).join('')}</div>` : t.name ? `<h5>${say(t.name)}</h5>` : '')
        + (t.note ? `<p class="fx-note">${say(t.note)}</p>` : '') + t.groups.map(group).join('') + (f.foot ? `<p class="fx-foot">${say(f.foot)}</p>` : '');
    };
    show(0);
    el.addEventListener('click', ev => {
      const b = ev.target.closest('[data-tab]');
      if (!b) return;
      const left = el.querySelector('.ph-tabs').scrollLeft;
      show(+b.dataset.tab);
      const row = el.querySelector('.ph-tabs'), on = row.children[+b.dataset.tab];
      row.scrollLeft = left;
      on.focus({ preventScroll: true });
      row.scrollTo({ left: on.offsetLeft - row.offsetLeft - (row.clientWidth - on.offsetWidth) / 2, behavior: still() ? 'auto' : 'smooth' });
      [...el.children].slice(title ? 2 : 1).forEach(x => slide(x, .5));
    });
    return el;
  }

  /* Pages say how they read their address (route), what a press or a swipe does, and where the wide page opens the same place (wide) */
  const own = { route() {}, press() {}, swipe() {}, wide() {} };
  function start(o) {
    Object.assign(own, o);
    if (!ph) return;
    if (mq.matches) own.route(0);
    mq.addEventListener('change', () => { if (mq.matches) own.route(0); else { then = null; shut(); own.wide(); } });
    addEventListener('popstate', () => {
      if (!mq.matches) return;
      const f = then;
      then = null; title = ph.querySelector('h1, [role="heading"]');
      if (shut() && !f) return;
      if (f) f(); else own.route(-1);
      settle();
    });
    document.addEventListener('keydown', ev => { if (ev.key === 'Escape' && mq.matches && ph.querySelector('.ph-sheet')) { ev.preventDefault(); leave(() => {}); } });
    ph.addEventListener('click', ev => { pressed = ev.target.closest('button, a'); title = ph.querySelector('h1, [role="heading"]'); }, true);
    ph.addEventListener('click', ev => {
      const b = ev.target.closest('[data-ph]'), does = b && b.dataset.ph;
      if (does === 'down') { leave(() => {}); return; }
      if (does === 'back') { up(-1); settle(); return; }
      if (does === 'home') { ev.preventDefault(); up(0); settle(); return; }
      if (does === 'lang') { document.querySelector(`.site-tools [data-lang="${root.lang === 'ja' ? 'en' : 'ja'}"]`).click(); own.route(0); settle('[data-ph="lang"]'); return; }
      if (does === 'theme') { document.querySelector(`.site-tools [data-theme-choice="${isDark() ? 'light' : 'dark'}"]`).click(); own.route(0); settle('[data-ph="theme"]'); return; }
      const s = ev.target.closest('[data-seg]');
      own.press(ev, does, b);
      settle(s && `[data-seg="${s.dataset.seg}"][data-to="${s.dataset.to}"]`);
    });
    let x0 = null, y0 = 0;
    ph.addEventListener('touchstart', ev => {
      const t = ev.touches[0];
      x0 = ev.touches.length === 1 && t.clientX > 24 && !ph.querySelector('.ph-sheet') && !ev.target.closest('.ph-tabs, .ph-seg') ? t.clientX : null; y0 = t.clientY;
    }, { passive: true });
    ph.addEventListener('touchend', ev => {
      if (x0 === null) return;
      const t = ev.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0;
      if (Math.abs(dx) > 64 && Math.abs(dx) > Math.abs(dy) * 1.5) own.swipe(dx < 0 ? 1 : -1);
    }, { passive: true });
  }
  const enter = hash => history.pushState({ in: deep() + 1 }, '', hash);
  const stay = hash => history.replaceState(history.state, '', hash);
  const hash = () => new URLSearchParams(location.hash.slice(1));
  // A place of the page as a link names it: an id, or a heading below it by its English words (`loop~reflect`, `streams~limits~2`)
  const slug = h => ([...h.querySelectorAll('[lang="en"]')].map(s => s.textContent).join('') || h.textContent).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const spot = k => { const [id, words, n] = k.split('~'), el = id && document.getElementById(id); return el && words ? [...el.querySelectorAll('h3')].filter(h => slug(h) === words)[(n || 1) - 1] || el : el; };
  return { ph, root, mq, both, ic, nav, bar, back, seg, copy, sheet, shut, slide, leave, cards, figure, start, enter, stay, hash, spot, still };
})();
