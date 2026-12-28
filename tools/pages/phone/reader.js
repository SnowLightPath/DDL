(() => {
  const { ph, root, both, ic, nav, bar, back, copy, sheet, leave, slide, cards, figure, start, enter, stay, hash, spot } = PH;
  const ME = document.getElementById('dd-works') ? 'philosophy.html' : 'guide.html', KEY = 'ddl-phone-' + ME;
  const main = document.querySelector('main'), FIGS = [...main.querySelectorAll('figure.fig')];
  const DRAWN = JSON.parse(document.getElementById('dd-phone-figures').textContent);
  const other = () => root.lang === 'en' ? 'ja' : 'en';
  const mine = n => n.getAttribute('lang') !== other();
  const text = n => { const c = n.cloneNode(true); c.querySelectorAll(`[lang="${other()}"]`).forEach(x => x.remove()); return c.textContent.replace(/\s+/g, ' ').trim(); };

  /* A chapter is a row of screens: its opening, then one for each heading */
  const chapters = [...main.querySelectorAll(':scope > section[id]')].map(sec => {
    const flat = n => [...n.children].flatMap(c => c.matches('.col') || (c.matches('div') && c.className === '') ? flat(c) : [c]);
    const screens = [];
    flat(sec).forEach(n => {
      if (n.matches('h2, h3')) {
        const over = screens.length && screens.at(-1).nodes.at(-1), up = over && over.matches('.kicker') ? [] : null;
        while (up && screens.at(-1).nodes.length && screens.at(-1).nodes.at(-1).matches('.kicker')) up.unshift(screens.at(-1).nodes.pop());
        screens.push({ head: n, nodes: [], ids: [], over: up });
      }
      else if (screens.length) screens.at(-1).nodes.push(n);
      const s = screens.at(-1);
      if (s) [n, ...n.querySelectorAll('[id]')].forEach(x => x.id && s.ids.push(x.id));
    });
    sec.querySelectorAll('.col.part[id]').forEach(p => { const h = p.querySelector('h3'), s = screens.find(x => x.head === h); if (s) s.ids.push(p.id); });
    return { id: sec.id, title: sec.querySelector('h2'), screens: screens.filter((s, i) => { if (s.nodes.length) return true; if (screens[i + 1]) screens[i + 1].ids.push(...s.ids); return false; }) };
  }).filter(c => c.screens.length && !c.screens.every(s => s.nodes.every(n => n.matches('.site-pages'))));
  // What the page says before its first chapter is a screen of its own
  const hero = main.querySelector('.hero'), opening = [...hero.children].filter(n => !n.matches('h1, .kicker, .nojs-only, .toc'));
  const begin = document.createElement('h2');
  begin.innerHTML = both('はじめに', 'Before you start');
  const lead = opening.filter(n => n.matches('p'));
  chapters.unshift({ id: 'start', title: begin, screens: [{ head: begin, nodes: opening.filter(n => !lead.filter((p, i) => lead.findIndex(mine) === i).includes(n)), ids: [], open: true }] });

  // A paragraph in two: its first sentences, up to a length, and the rest. Neither half cuts a tag open.
  function halves(p, limit) {
    const s = p.innerHTML, ends = [...s.matchAll(root.lang === 'en' ? /\.(?=\s+[A-Z“"/])/g : /。/g)].map(m => m.index + 1).filter(i => {
      const a = s.slice(0, i); return a.lastIndexOf('<') <= a.lastIndexOf('>') && (a.match(/<[a-z]/g) || []).length === (a.match(/<\//g) || []).length;
    });
    const words = i => { const d = document.createElement('div'); d.innerHTML = s.slice(0, i); return d.textContent.trim().length; };
    const cut = ends.filter(i => words(i) <= limit).pop() || ends[0];
    if (!cut || !s.slice(cut).trim()) return [p];
    const a = p.cloneNode(false), b = p.cloneNode(false);
    a.innerHTML = s.slice(0, cut); b.innerHTML = s.slice(cut);
    return [a, b];
  }

  const mark = i => `<span class="icon${/^\d/.test(i) ? ' num' : ''}" aria-hidden="true">${i}</span>`;
  const row = (attrs, icon, title, sub) => `<li><button type="button" class="ph-row" ${attrs}>${mark(icon)}<span><b>${title}</b>${sub ? `<small>${sub}</small>` : ''}</span>${ic('chevron_right')}</button></li>`;
  const last = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch (e) { return null; } };
  const keep = (c, n) => { try { localStorage.setItem(KEY, JSON.stringify([c, n])); } catch (e) { /* the place is not kept */ } };

  const under = c => {
    const names = c.screens.filter(s => s.head !== c.title).map(s => text(s.head)), en = root.lang === 'en';
    return names.length > 4 ? names.slice(0, 3).join(en ? ', ' : '、') + (en ? ` and ${names.length - 3} more` : `、ほか${names.length - 3}`) : names.join(en ? ', ' : '、');
  };
  function home(from) {
    const said = lead.filter(mine), at = last(), c = at && chapters.find(x => x.id === at[0]);
    ph.innerHTML = (ME === 'guide.html' ? bar('ガイド', 'Guide') : bar('考え方', 'Ideas')) + `<main class="ph-body"><h1 class="ph-h">${hero.querySelector('h1').innerHTML}</h1>
      <p class="ph-lead ph-long">${said[0] ? said[0].innerHTML : ''}</p>${c && c !== chapters[0] && c.screens[at[1] - 1] ? `<button type="button" class="ph-row ph-go" data-ch="${c.id}" data-n="${at[1]}">${ic('play_arrow')}<span><b>${both('続きから読む', 'Go on reading')}</b><small>${c.title.innerHTML}</small></span>${ic('chevron_right')}</button>` : ''}
      <ul class="ph-rows">${chapters.map((x, i) => row(`data-ch="${x.id}" data-n="1"`, i || 'flag', x.title.innerHTML, under(x))).join('')}</ul></main>${nav(ME)}`;
    slide(ph.querySelector('.ph-body'), from);
  }

  let more = [];
  function screen(id, n, from) {
    const k = chapters.findIndex(c => c.id === id), c = chapters[k], s = c.screens[n - 1];
    keep(id, n);
    more = [];
    const part = c.screens.slice(0, n).reverse().flatMap(x => x.over || []).find(mine);
    const en = root.lang === 'en', P = en ? 620 : 260, L = en ? 1000 : 420, show = [], rest = [], quotes = [];
    let used = 0, full = false, seen = false;
    const nodes = s.nodes.filter(mine);
    nodes.forEach((node, k) => {
      // A line that brings in a list stays with it
      const brings = node.matches('p') && nodes[k + 1] && nodes[k + 1].matches('ul, ol') && text(node).length < (en ? 160 : 70);
      const long = text(node).length + (brings ? text(nodes[k + 1]).length - (L - P) : 0);
      if (node.matches('figure')) {
        const f = DRAWN.find(x => x.n === FIGS.indexOf(node) + 1), own = node.querySelector('.fig-title'), title = own && text(own) !== text(s.head) ? own : null;
        seen = true;
        if (f) show.push(figure(f, title ? title.innerHTML : '')); else if (node.querySelector('#map')) show.push(map(title)); else if (node.querySelector('#chains')) show.push(ideas(title)); else show.push(copy(node));
        const refs = !f ? [] : [...node.querySelectorAll('a[href^="http"]')].filter(a => !a.closest(`[lang="${other()}"]`));
        if (refs.length) more.push(['refs', 'open_in_new', both('出典', 'Sources'), refs.map(a => { const r = copy(a); r.className = 'ph-ref'; r.innerHTML = ic('open_in_new') + `<span>${a.innerHTML}</span>`; return r; })]);
      } else if (node.matches('.kicker')) { const y = copy(node); y.className = 'ph-say'; show.unshift(y); }
      else if (node.matches('.nojs-only, .js-only, .jump, .toc, .site-pages')) return;
      else if (node.matches('.tbl')) {
        const list = cards([...copy(node).querySelectorAll('table')].find(mine));
        if (list.children.length <= (s.nodes.some(x => x.matches('figure')) ? 3 : 8)) show.push(list); else more.push(['list', 'table_rows', both(`表を見る（${list.children.length}件）`, `See the table (${list.children.length})`), [list]]);
      } else if (node.matches('.aside')) more.push(['aside', 'history_edu', both('先行する考え方との関係', 'How it relates to earlier ideas'), [copy(node)]]);
      else if (node.matches('details')) { const d = copy(node), h = d.querySelector('summary'); const t = h.innerHTML; h.remove(); more.push(['details', 'expand_more', t, [...d.childNodes]]); }
      else if (node.matches('pre')) more.push(['pre', 'data_object', both('例を見る', 'See an example'), [copy(node)]]);
      else if (node.matches('blockquote')) { if (quotes.length || seen) quotes.push(copy(node)); else { quotes.push(null); show.push(copy(node)); } }
      else if (node.matches('.screen')) show.push(copy(node));
      else if (s.open) show.push(copy(node));
      else if (!full && (!used || used + long <= (node.matches('ul, ol') ? L : P))) { used += long; show.push(copy(node)); }
      else { full = true; rest.push(copy(node)); }
    });
    // The figure comes into sight early: a long opening paragraph goes on below it
    const at = show.findIndex(x => x.matches('figure')), first = show.findIndex(x => x.tagName === 'P' && !x.matches('.ph-say'));
    if (at > first && first >= 0 && show.slice(first, at).reduce((a, x) => a + text(x).length, 0) > (en ? 330 : 150)) {
      const [a, b] = halves(show[first], en ? 280 : 130), after = show.splice(first + 1, at - first - 1);
      show[first] = a;
      show.splice(first + 2, 0, ...(b ? [b] : []), ...after);
    }
    const left = quotes.filter(Boolean);
    if (left.length) more.unshift(['quotes', 'format_quote', both(`原典の言葉（${left.length}）`, `In the authors’ words (${left.length})`), left]);
    if (rest.length) more.unshift(['rest', 'article', both('詳しい説明', 'The whole explanation'), rest]);
    const next = c.screens[n] ? both('次へ', 'Next') : chapters[k + 1] ? both('次の章', 'Next chapter') : both('終わる', 'Finish');
    ph.innerHTML = `<header class="ph-top ph-in"><button type="button" class="ph-ib" data-ph="back" aria-label="${en ? 'Chapters' : '目次'}">${ic('close')}</button><div class="ph-prog">${c.screens.map((_, i) => `<i class="${i < n ? 'done' : ''}"></i>`).join('')}</div><button type="button" class="ph-ib ph-count" data-list aria-label="${en ? 'What is in this chapter' : 'この章の中身'}">${n} / ${c.screens.length}</button></header>
      <main class="ph-body ph-read">${part ? `<p class="ph-kick">${part.innerHTML}</p>` : n > 1 ? `<p class="ph-kick">${c.title.innerHTML}</p>` : `<p class="ph-kick">${k ? both(`${k}章`, `Chapter ${k}`) : ''}${s.head === c.title ? '' : ' ' + c.title.innerHTML}</p>`}<h1 class="ph-title">${s.head.innerHTML}</h1></main>
      <footer class="ph-act"><button type="button" class="ph-b ph-turn" data-ph="prev"${k + n === 1 ? ' disabled' : ''}>${ic('arrow_back')}${both('前へ', 'Back')}</button><button type="button" class="ph-b ph-turn ph-next" data-ph="next">${next}${ic('arrow_forward')}</button></footer>`;
    const body = ph.querySelector('.ph-body');
    body.append(...show);
    if (more.length) body.insertAdjacentHTML('beforeend', `<ul class="ph-rows">${more.map(([, i, t], x) => row(`data-more="${x}"`, i, t)).join('')}</ul>`);
    slide(body, from);
  }

  /* The map of the research, one stream at a time; a work opens what it says and what DDL takes */
  const json = id => { const e = document.getElementById(id); return e ? JSON.parse(e.textContent) : null; };
  let lane = 0;
  const say = t => typeof t === 'string' ? t : both(t.ja, t.en);
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const day = iso => { const [y, m, d] = iso.split('-').map(Number); return both(`${y}年${m}月${d}日`, `${d} ${MONTHS[m - 1]} ${y}`); };
  function map(title) {
    const { eras, lanes } = json('dd-lanes'), works = json('dd-works'), el = document.createElement('figure');
    el.className = 'ph-fig';
    const draw = () => {
      const l = lanes[lane];
      el.innerHTML = `<figcaption>${title ? title.innerHTML : ''}</figcaption><div class="ph-tabs" role="group">${lanes.map((x, i) => `<button type="button" data-lane="${i}" aria-pressed="${i === lane}">${say(x.name)}</button>`).join('')}</div><p class="fx-note">${say(l.sub)}${both('。文献を押すと、主張とDDLとの関係を読めます。', '. Press a work to read what it says and how DDL relates to it.')}</p>`
        + eras.map(e => { const w = works.filter(x => x.lane === l.id && x.era === e.id); return w.length ? `<h5>${say(e.name)}</h5><ul class="ph-rows">${w.map(x => `<li><button type="button" class="ph-row ph-work" data-work="${x.id}"><span><b>${say(x.label)}</b><small>${[x.year, x.github ? both('GitHubが公開', 'released by GitHub') : ''].filter(Boolean).join(' · ')}</small></span>${ic('chevron_right')}</button></li>`).join('')}</ul>` : ''; }).join('')
        + `<div class="fx w-strong"><div><small>${both('DDLが受け継いだ点', 'What DDL takes')}</small><b>${say(l.takes)}</b></div></div>`;
      const on = el.querySelector('[aria-pressed="true"]');
      requestAnimationFrame(() => { const r = el.querySelector('.ph-tabs'); r.scrollLeft = on.offsetLeft - r.clientWidth / 2 + on.offsetWidth / 2; });
    };
    el.addEventListener('click', ev => {
      const b = ev.target.closest('[data-lane]'), w = ev.target.closest('[data-work]');
      if (b) { lane = +b.dataset.lane; draw(); el.querySelector('[aria-pressed="true"]').focus({ preventScroll: true }); }
      if (w) { const x = works.find(y => y.id === w.dataset.work); { const part = (j, e, s) => `<p class="ph-sub">${both(j, e)}</p><p class="ph-p">${s}</p>`;
        sheet(`${say(x.label)} ${x.year || ''}`, part('主張', 'What it says', say(x.says)) + part('DDLが受け継いだ点', 'What DDL takes', say(x.takes)) + (x.diff ? part('DDLとの違い', 'Where DDL differs', say(x.diff)) : '')
          + `<p class="ph-sub">${both('出典', 'Sources')}</p>${x.refs.map(r => r.url ? `<a class="ph-ref" href="${r.url}">${ic('open_in_new')}<span>${say(r.text)}</span></a>` : `<p class="ph-p">${say(r.text)}</p>`).join('')}`
          + part('根拠の種類', 'Kind of evidence', say(PH_WORDS.kinds[x.kind]) + (x.read === 'secondary' ? `<br>${say(PH_WORDS.secondary)}` : '')) + part('確認日', 'Date checked', day(x.checked))); } }
    });
    draw();
    return el;
  }

  /* The eight ideas, each from where it comes to what is counted */
  function idea(k) {
    const c = json('dd-chains').find(x => x.n === k), part = (j, e, inside) => `<p class="ph-sub">${both(j, e)}</p><p class="ph-p">${inside}</p>`;
    sheet(both(`考え方${k}`, `Idea ${k}`), `<h2 class="ph-title">${say(c.idea)}</h2>` + part('根拠', 'Basis', say(c.basis)) + part('ルール（プロトコル）', 'Rule (protocol)', say(c.rule)) + `<p class="ph-fine">${both('操作: ' + c.where.replace('Entry', '入口').split(', ').join('、'), (c.where.includes(', ') ? 'Operations: ' : 'Operation: ') + c.where)}</p>`
      + part('仕組みが強制する', 'A mechanism enforces', say(c.by)) + part('指示として守る', 'Kept as an instruction', say(c.self)) + part('画面に見えるもの', 'What you see', say(c.seen)) + part('指標', 'What is counted', say(c.count)));
  }
  function ideas(title) {
    const el = document.createElement('figure');
    el.className = 'ph-fig';
    el.innerHTML = `<figcaption>${title ? title.innerHTML : ''}</figcaption><p class="fx-note">${both('考え方を押すと、根拠、ルール、仕組み、画面に見えるもの、指標を順に読めます。', 'Press an idea to read its basis, its rule, its mechanism, what you see and what is counted.')}</p><ul class="ph-rows">${json('dd-chains').map(c => row(`data-idea="${c.n}"`, c.n, say(c.idea))).join('')}</ul><p class="fx-foot">${both('「操作」は、そのルールを定めているプロトコルの操作の名前です。', '“Operation” is the name of the operation of the protocol that states the rule.')}</p>`;
    return el;
  }

  // The screen that holds a place of the page: a chapter's first one, or the one with that heading or part
  const holds = k => { const id = k.split('~')[0], h = k.includes('~') && spot(k); for (const c of chapters) { const m = h ? c.screens.findIndex(s => s.head === h || s.nodes.some(x => x.contains(h))) : -1, n = m >= 0 ? m : c.id === id ? 0 : c.screens.findIndex(s => s.ids.includes(id)); if (n >= 0) return [c, n + 1]; } return null; };
  const address = (c, n) => `#ch=${c.id}&n=${n}`;
  function route(from) {
    const h = hash(), c = chapters.find(x => x.id === h.get('ch'));
    if (c) { screen(c.id, Math.min(Math.max(parseInt(h.get('n'), 10) || 1, 1), c.screens.length), from); return; }
    // A link made on the wide page names the place alone
    const at = [...h.keys()].map(holds).find(Boolean);
    if (at) { stay(address(...at)); screen(at[0].id, at[1], from); } else home(from);
  }
  function wide() {
    const h = hash(), c = chapters.find(x => x.id === h.get('ch')), n = parseInt(h.get('n'), 10) || 1, s = c && c.screens[n - 1];
    if (!s) return;
    stay(c === chapters[0] ? '#' : '#' + (n > 1 && s.ids[0] || c.id));
    if (s.head.isConnected) scrollTo({ top: s.head.getBoundingClientRect().top + scrollY - 88, behavior: 'instant' });
  }
  function move(by) {
    const h = hash(), k = chapters.findIndex(c => c.id === h.get('ch'));
    if (k < 0) return;
    let n = (parseInt(h.get('n'), 10) || 1) + by, c = chapters[k];
    if (n < 1) { c = chapters[k - 1]; if (!c) return; n = c.screens.length; } else if (n > c.screens.length) { c = chapters[k + 1]; n = 1; if (!c) { try { localStorage.removeItem(KEY); } catch (e) { /* nothing was kept */ } stay('#'); home(1); return; } }
    stay(`#ch=${c.id}&n=${n}`); screen(c.id, n, by);
  }
  start({
    route,
    wide,
    press(ev, does) {
      const a = ev.target.closest('a[href^="#"]'), b = ev.target.closest('[data-ch]'), m = ev.target.closest('[data-more]'), i = ev.target.closest('[data-idea]');
      if (ev.target.closest('[data-list]')) {
        const c = chapters.find(x => x.id === hash().get('ch')), n = +(hash().get('n') || 1);
        let over = '';
        sheet(c.title.innerHTML, `<ul class="ph-rows">${c.screens.map((s, i) => { const o = (s.over || []).find(mine), top = o && o.innerHTML !== over ? `</ul><p class="ph-sub">${over = o.innerHTML}</p><ul class="ph-rows">` : ''; return top + `<li><button type="button" class="ph-row" data-go="${i + 1}"${i + 1 === n ? ' aria-current="true"' : ''}>${mark(i + 1)}<span><b>${s.head.innerHTML}</b></span>${ic('chevron_right')}</button></li>`; }).join('')}</ul>`);
      } else if (ev.target.closest('[data-go]')) {
        const id = hash().get('ch'), n = +ev.target.closest('[data-go]').dataset.go;
        leave(() => { stay(`#ch=${id}&n=${n}`); screen(id, n, 1); });
      } else if (a) {
        ev.preventDefault();
        const to = holds(decodeURIComponent(a.getAttribute('href').slice(1)));
        if (to) leave(() => { enter(address(...to)); screen(to[0].id, to[1], 1); });
      } else if (i) idea(+i.dataset.idea);
      else if (b) { enter(`#ch=${b.dataset.ch}&n=${b.dataset.n}`); screen(b.dataset.ch, +b.dataset.n, 1); }
      else if (m) { const [, , t, inside] = more[+m.dataset.more]; sheet(t, inside.map(x => x.cloneNode(true))); }
      else if (does === 'next') move(1);
      else if (does === 'prev') move(-1);
    },
    swipe: move,
  });
})();
