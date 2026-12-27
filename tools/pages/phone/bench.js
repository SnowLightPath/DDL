(() => {
  const { ph, both, ic, nav, bar, back, seg, copy, sheet, slide, cards, figure, start, enter, stay, hash } = PH;
  const data = JSON.parse(document.getElementById('dd-results').textContent), shots = JSON.parse(document.getElementById('dd-shots').textContent);
  const WAYS = Object.entries(data.ways), IDS = data.models.map(m => m.id);
  const pictures = new Map();
  const picture = d => { const x = shots[(d.run || '').replace(/\/$/, '').split('/').pop()]; if (x && !pictures.has(x)) pictures.set(x, URL.createObjectURL(new Blob([Uint8Array.from(x.match(/../g), v => parseInt(v, 16))], { type: 'image/webp' }))); return pictures.get(x); };
  // A pair no model has walked yet has no day, and a day can lack a value: each says so
  const NONE = { state: 'none' }, dayOf = (m, way) => m.ways[way] || NONE;
  const unread = both('未計測', 'not measured'), safe = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const told = w => both(safe(w.ja), safe(w.en)), times = n => n == null ? unread : both(`${n}回`, n);
  const time = s => { if (s == null) return unread; const m = Math.floor(s / 60), h = Math.floor(m / 60); return h ? both(`${h}時間${m % 60}分`, `${h} h ${m % 60} min`) : both(`${m}分`, `${m} min`); };
  const toks = d => d.tokens == null ? unread : both((d.estimated ? '約' : '') + Math.round(d.tokens / 1e4).toLocaleString('en-US') + '万', (d.estimated ? '~' : '') + (d.tokens / 1e6).toFixed(1) + 'M');
  const stepOf = d => data.steps.find(s => s[0] === d.step);
  const iconOf = d => d === NONE ? 'remove' : data.states[d.state][2];
  const result = d => d === NONE ? both('未実行', 'Not walked yet') : d.state === 'fails' && stepOf(d) ? both(`「${stepOf(d)[1]}」で停止`, `Stopped at “${stepOf(d)[2]}”`) : both(data.states[d.state][0], data.states[d.state][1]);
  const under = (d, way) => d === NONE ? '' : [d.seconds == null ? both('時間は未計測', 'time not measured') : time(d.seconds), d.nudges ? both(`声かけ${d.nudges}回`, `nudged ${d.nudges}×`) : '', way !== 'aria' && d.refused ? both(`拒否${d.refused}回`, `refused ${d.refused}×`) : ''].filter(Boolean).join(both('、', ', '));
  const PARTS = {
    support: ['fact_check', 'どこまで支えるか', 'What is supported', 'Claude CodeとCodexで、仕組みがどう動くか', 'How each part works in Claude Code and in Codex'],
    walk: ['today', '1日の流れ', 'How a day is walked', 'どのモデルにも渡した同じ1日', 'The same day given to every model'],
    cost: ['timer', 'コスト', 'Cost', 'トークンと時間', 'Tokens and time'],
    opinions: ['forum', '別のモデルの意見', 'What other models thought', '点と、挙がったこと', 'A score, and what they raised'],
    words: ['menu_book', '用語の意味', 'What the words mean', '動作する、途中で停止、未計測', 'Works, stopped partway, not measured'],
  };
  const at = { way: 'aria', host: 0, by: 'tokens', sort: 'quality' };
  const row = (attrs, icon, cls, title, sub, end) => `<li><button type="button" class="ph-row${icon ? '' : ' ph-plain'}" ${attrs}>${icon ? `<span class="icon ${cls}" aria-hidden="true">${icon}</span>` : ''}<span><b>${title}</b><small>${sub}</small></span>${end || ic('chevron_right')}</button></li>`;
  const wide = id => document.querySelector(`main section#${id}`);
  const page = (head, body, foot, from) => { ph.innerHTML = head + `<main class="ph-body">${body}</main>` + foot; const b = ph.querySelector('.ph-body'); slide(b, from); return b; };

  function home(from) {
    const all = data.models.flatMap(m => WAYS.map(([w]) => m.ways[w])).filter(Boolean), many = data.models.length, ran = all.filter(d => d.state === 'works').length;
    const list = maker => data.models.filter(m => m.name.startsWith(maker) === true).map(m => { const d = dayOf(m, at.way); return row(`data-open="${m.id}"`, iconOf(d), d.state, m.short, [d.state === 'works' ? '' : result(d), under(d, at.way)].filter(Boolean).join(both('、', ', '))); }).join('');
    page(bar('ベンチマーク', 'Benchmark'), `<h1 class="ph-h">${both('DDLはどのモデルで動作するか', 'Which models run DDL')}</h1>
      <p class="ph-lead">${both(`${many}${many < 10 ? 'つ' : '個'}のモデルに同じ小さな1日を実行させ、${all.length}組のうち${ran}組が最後まで終えました。ここで分かるのは、DDLの仕組みが動いたかどうかです。`, `${many} models ran the same small day; ${ran} of ${all.length} pairs reached its end. This says whether DDL’s mechanism ran, no more.`)}</p>
      ${seg('way', WAYS, at.way)}<p class="ph-sub">Claude</p><ul class="ph-rows">${list('Claude')}</ul><p class="ph-sub">OpenAI</p><ul class="ph-rows">${list('OpenAI')}</ul>
      <p class="ph-sub">${both('もっと知る', 'Read on')}</p><ul class="ph-rows">${Object.entries(PARTS).filter(([k]) => wide(k)).map(([k, [i, j, e, a, b]]) => row(`data-part="${k}"`, i, '', both(j, e), both(a, b))).join('')}</ul>`, nav('benchmark.html'), from);
  }

  function day(id, from) {
    const m = data.models.find(x => x.id === id), d = dayOf(m, at.way), k = IDS.indexOf(id), stop = d.state === 'works' ? 9 : data.steps.findIndex(s => s[0] === d.step);
    const run = d.run ? data.folder + d.run + 'index.html' : '', shot = picture(d);
    const num = (j, e, v) => `<div><dt>${both(j, e)}</dt><dd>${v}</dd></div>`;
    const beside = n => { const o = data.models[(k + n + IDS.length) % IDS.length]; return `<button type="button" class="ph-b ph-turn" data-beside="${n}">${n < 0 ? ic('arrow_back') : ''}<span>${o.short.replace('Claude ', '')}</span>${n > 0 ? ic('arrow_forward') : ''}</button>`; };
    page(back(m.name, m.name), `${seg('way', WAYS, at.way)}<p class="ph-state ${d.state}">${ic(iconOf(d))}${result(d)}</p>
      ${stop < 0 ? '' : `<ol class="ph-flow">${data.steps.map(([, j, e], i) => `<li class="${i < stop ? '' : i === stop ? 'stop' : 'ahead'}"><span class="icon ${i < stop ? 'works' : i === stop ? 'fails' : ''}" aria-hidden="true">${i < stop ? 'check' : i === stop ? 'close' : ''}</span>${both(j, e)}</li>`).join('')}</ol>`}
      ${d.state !== 'works' && d.why && d.why.ja ? `<p class="ph-sub">${both('止まった理由', 'Why it stopped')}</p><p class="ph-p">${told(d.why)}</p>` : ''}
      ${d === NONE ? '' : `<dl class="ph-nums">${num('時間', 'Time', time(d.seconds))}${num('トークン', 'Tokens', toks(d))}${num('止まった段への声かけ', 'Lines said after a stop', times(d.nudges))}${at.way === 'aria' ? '' : num('ゲートが断った操作', 'Calls the gate refused', times(d.refused))}</dl>`}
      ${d.seen ? `<p class="ph-sub">${both('動きの観察', 'What was observed')}</p><p class="ph-p">${told(d.seen.whole)}</p><ul class="ph-obs">${data.seen.map(([key, j, e, i]) => `<li>${ic(i)}<div><b>${both(j, e)}</b>${told(d.seen.items[key])}</div></li>`).join('')}</ul><p class="ph-fine">${both('Claude Opus 5.6が会話の記録と作ったページから読み取った動きです。評価ではありません。', 'Read by Claude Opus 5.6 from the conversation’s record and the page it built. It is no rating.')}</p>` : ''}
      ${run ? `<p class="ph-sub">${both('モデルが作ったページ', 'The page it built')}</p>${shot ? `<a class="ph-shot" href="${run}"><img alt="" src="${shot}"></a>` : ''}<a class="ph-link" href="${run}">${ic('open_in_new')}${both('開く', 'Open it')}</a><p class="ph-fine">${both('中のモデル名と数値は課題のサンプルデータで、測定結果ではありません。', 'The names and numbers in it are the task’s sample data, not results.')}</p>` : ''}
      ${opinion(id) ? `<button type="button" class="ph-link" data-said="${id}">${ic('forum')}${both('別のモデルの意見を見る', 'See what other models thought')}</button>` : ''}`,
      `<footer class="ph-act">${beside(-1)}${beside(1)}</footer>`, from).scrollTop = 0;
  }

  const opinion = id => { if (!wide('opinions')) return undefined; const name = data.models.find(m => m.id === id), rows = [...wide('opinions').querySelectorAll('table tr')].filter(r => r.children.length > 3); return rows.find(r => [name.name, name.short].includes(r.children[0].textContent.trim()) && r.children[1].textContent.trim() === data.ways[at.way]); };
  function said(id) {
    const c = copy(opinion(id).children[3]), m = data.models.find(x => x.id === id);
    // Nothing is folded twice: what the wide page folds stands open here, under its own line
    c.querySelectorAll('details').forEach(x => { const h = document.createElement('p'); h.className = 'ph-sub'; h.innerHTML = both('5つの観点への答え', 'Answers on the five points'); x.querySelector('summary').remove(); x.replaceWith(h, ...x.childNodes); });
    sheet(`${m.short} · ${data.ways[at.way]}`, [...c.childNodes]);
  }

  function part(k, from) {
    const [, j, e] = PARTS[k], src = wide(k), lead = src.querySelector('.col p');
    let html = '', after = null;
    if (k === 'support') {
      const t = src.querySelector('table'), hosts = [...t.querySelectorAll('thead th')].slice(1).map((h, i) => [String(i), h.textContent.trim()]);
      html = seg('host', hosts, String(at.host)) + `<ul class="ph-cards">${[...t.querySelectorAll('tbody tr')].map(r => `<li><h4>${r.children[0].innerHTML}</h4>${copy(r.children[at.host + 1]).innerHTML}</li>`).join('')}</ul><p class="ph-fine">${lead.innerHTML}</p>`;
    } else if (k === 'walk') {
      html = `<p class="ph-p">${lead.innerHTML}</p>`;
      after = b => b.append(figure(WALK));
    } else if (k === 'cost') {
      const list = data.models.map(m => ({ m, d: dayOf(m, at.way) })).sort((a, b) => (a.d[at.by] ?? Infinity) - (b.d[at.by] ?? Infinity) || 0), top = Math.max(1, ...list.map(x => x.d[at.by] || 0));
      html = seg('way', WAYS, at.way) + seg('by', [['tokens', 'トークン', 'Tokens'], ['seconds', '時間', 'Time']], at.by)
        + `<ul class="ph-bars">${list.map(({ m, d }) => `<li><div><b>${m.short}</b><span>${d === NONE ? result(d) : at.by === 'tokens' ? toks(d) : time(d.seconds)}</span></div><i class="${d.state === 'fails' ? 'fails' : ''}" style="width:${(d[at.by] || 0) / top * 100}%"></i></li>`).join('')}</ul>
        ${list.some(x => x.d.state === 'fails') ? `<p class="ph-fine">${both('赤は途中で止まった1日で、止まるまでの量です。', 'Red is a day that stopped partway, up to where it stopped.')}</p>` : ''}<p class="ph-fine">${lead.innerHTML}</p>`;
    } else if (k === 'opinions') {
      const list = data.models.map(m => ({ m, d: dayOf(m, at.way) })).filter(x => x.d.state === 'works' && x.d.quality != null).sort((a, b) => at.sort === 'quality' ? b.d.quality - a.d.quality : (a.d[at.sort] ?? Infinity) - (b.d[at.sort] ?? Infinity) || 0);
      html = seg('way', WAYS, at.way) + seg('sort', [['quality', '点の高い順', 'By score'], ['tokens', 'トークン順', 'By tokens'], ['seconds', '時間順', 'By time']], at.sort)
        + `<ul class="ph-rows">${list.map(({ m, d }) => row(`data-said="${m.id}"`, '', '', m.short, (d.tokens == null ? both('トークンは未計測、', 'tokens not measured, ') : toks(d) + both('トークン、', ' tokens, ')) + time(d.seconds), `<strong>${d.quality}</strong>`)).join('')}</ul><p class="ph-fine">${lead.innerHTML}</p>`;
    } else html = '';
    const b = page(back(j, e), html, nav('benchmark.html'), from);
    if (k === 'words') b.append(cards(src.querySelector('table')));
    if (after) after(b);
  }
  const WALK = { page: 'benchmark', n: 2, tabs: [{ groups: [
    { h: ['人の発言は、どのモデルにも同じ', 'The person says the same to every model'], as: 'flow', items: [
      { t: ['「こんなページがほしい」', '“I want a page like this”'], who: 'you' }, { t: ['体験をデザイン', 'Write the experience'], who: 'strong', via: ['モデルが実行', 'the model walks'] },
      { t: ['「いいね」', '“Looks good”'], who: 'you' }, { t: ['実装', 'Build it'], who: 'strong', via: ['モデルが実行', 'the model walks'] },
      { t: ['「ここを直して」', '“Fix this”'], who: 'you' }, { t: ['1つ目の修正', 'First correction'], who: 'strong', via: ['モデルが実行', 'the model walks'] },
      { t: ['「ここも直して」', '“Fix this too”'], who: 'you' }, { t: ['2つ目の修正', 'Second correction'], who: 'strong', via: ['モデルが実行', 'the model walks'] }] },
    { h: ['終わったあとの、別のモデルの意見', 'Afterwards, other models’ opinions'], as: 'list', items: [
      { t: ['ClaudeとOpenAIのモデルが1つずつ、5つの観点で意見を書く', 'A Claude and an OpenAI model each write an opinion on five points'], who: 'git' }, { t: ['別のモデルが点を付ける', 'Another model gives a score'], who: 'git' }, { t: ['止まったら、続行か終了かを決める', 'If it stalls, one decides to go on or stop'] }] }] }] };

  const place = () => { const h = hash(); return { day: h.get('day'), part: h.get('part'), way: h.get('way') }; };
  function route(from) {
    const p = place();
    if (data.ways[p.way]) at.way = p.way;
    if (IDS.includes(p.day)) day(p.day, from); else if (PARTS[p.part] && wide(p.part)) part(p.part, from); else home(from);
  }
  const redraw = () => { const p = place(), b = ph.querySelector('.ph-body'), y = b.scrollTop; if (p.day) stay(`#day=${p.day}&way=${at.way}`); else if (p.part) stay(`#part=${p.part}&way=${at.way}`); route(0); ph.querySelector('.ph-body').scrollTop = y; };
  const beside = n => { const p = place(); if (!p.day) return; const id = IDS[(IDS.indexOf(p.day) + n + IDS.length) % IDS.length]; stay(`#day=${id}&way=${at.way}`); day(id, n); };
  // The same place on the wide page: the pressed cell with its day, or the part's own section
  function widen() {
    const p = place(), tile = p.day && [...document.querySelectorAll('.tile[data-model]')].find(t => t.dataset.model === p.day && t.dataset.way === at.way), to = tile ? document.getElementById('day') : p.part && wide(p.part);
    if (tile) tile.click();
    if (to) scrollTo({ top: to.getBoundingClientRect().top + scrollY - 88, behavior: 'instant' });
  }
  start({
    route,
    wide: widen,
    press(ev) {
      const b = ev.target.closest('button');
      if (!b) return;
      const s = b.dataset;
      if (s.seg) { at[s.seg] = s.seg === 'host' ? +s.to : s.to; redraw(); }
      else if (s.open) { enter(`#day=${s.open}&way=${at.way}`); day(s.open, 1); }
      else if (s.part) { enter(`#part=${s.part}&way=${at.way}`); part(s.part, 1); }
      else if (s.said) said(s.said);
      else if (s.beside) beside(+s.beside);
    },
    swipe: n => beside(n),
  });
})();
