(() => {
  const { ph, root, both, ic, nav, bar, copy, sheet: lift, slide, start, enter, stay, still } = PH;
  const DAYS = {
    aria: { name: ['Aria', 'Aria'], of: 7, form: 'aria', say: ['デザインだけで作る。判断は3回', 'Build from the design alone. You decide 3 times'] },
    sonata: { name: ['Sonata', 'Sonata'], of: 7, form: 'sonata', say: ['リード1人で、1つのコミットまで。判断は3回', 'One lead, through to one commit. You decide 3 times'] },
    project: { name: ['Symphony', 'Symphony'], of: 17, form: 'symphony', say: ['いくつもの会話で、毎日よくしていく1日', 'A day of many conversations, better every day'] },
    ddl: { name: ['DDLの1日', 'DDL’s own day'], of: 17, say: ['DDL自身も、同じ1日で作られている', 'DDL itself is made in the same day'] },
  };
  const TIMES = [['wb_sunny', '朝', 'Morning', 1, 2], ['sunny', '昼', 'Day', 3, 9], ['rocket_launch', 'リリース', 'Release', 10, 13], ['bedtime', '夜', 'Night', 14, 17]];
  const PLACES = { you: ['person', 'あなた', 'You'], conv: ['hub', '会話', 'Talks'], private: ['lock', '非公開', 'Private'], public: ['public', '公開', 'Public'], field: ['groups', 'フィールド', 'Field'] };
  const long = d => d === 'project' || d === 'ddl';
  const at = { d: null, n: 0 };
  // The questions answered on this walk, each once however often its step is walked again; a reload keeps them
  const KEPT = 'ddl-phone-answered';
  let picked = [];
  try { picked = JSON.parse(sessionStorage.getItem(KEPT)) || []; } catch (e) { /* counted from here on */ }
  const answered = list => { picked = list; try { sessionStorage.setItem(KEPT, JSON.stringify(list)); } catch (e) { /* counted on this page alone */ } };

  const source = (d, n) => document.querySelector(`.app article[data-key="${long(d) ? d : 'forms'}:${n}"]`);
  const place = (d, n) => '#' + (long(d) ? 'project=' + d : d) + '&step=' + n;
  function read() {
    const h = new URLSearchParams(location.hash.slice(1)), n = parseInt(h.get('step'), 10);
    const d = h.get('project') || Object.keys(DAYS).find(k => h.has(k));
    return DAYS[d] && n >= 1 && n <= DAYS[d].of ? { d, n } : { d: null, n: 0 };
  }

  function home() {
    const day = (k, d) => `<li><button type="button" class="ph-day" data-day="${k}"${d.form ? ` data-form="${d.form}"` : ''}><strong>${both(...d.name)}</strong><small>${both(...d.say)}</small>${ic('play_arrow')}</button></li>`;
    ph.innerHTML = bar('ワークフロー', 'Workflow') + `<main class="ph-body"><h1 class="ph-h">${both('DDLの1日を体験する', 'Live a day of DDL')}</h1>
      <p class="ph-lead">${both('届いた問いに自分で答えながら、1ステップずつ進みます。', 'Answer what reaches you, one step at a time.')}</p>
      <ul class="ph-days">${day('aria', DAYS.aria)}${day('sonata', DAYS.sonata)}${day('project', DAYS.project)}</ul>
      <p class="ph-sub">${both('Symphonyの好きな時間から始める', 'Start Symphony at any time of day')}</p>
      <div class="ph-times">${TIMES.map(([i, j, e, a, b]) => `<button type="button" data-day="project" data-n="${a}">${ic(i)}<span>${both(j, e)}<small>${both(b - a + 1 + 'ステップ', b - a + 1 + ' steps')}</small></span></button>`).join('')}</div>
      <p class="ph-sub">${both('DDLを作る側の1日', 'The day of those who make DDL')}</p>
      <ul class="ph-days">${day('ddl', DAYS.ddl)}</ul>
      <p class="ph-sub">${both('引いて読む', 'Look things up')}</p>
      <ul class="ph-rows">${[['glossary', 'menu_book', '用語', 'Glossary'], ['scenes', 'format_list_bulleted', '体験の一覧', 'All the experiences']].map(([k, i, j, e]) => `<li><button type="button" class="ph-row" data-book="${k}">${ic(i)}<span><b>${both(j, e)}</b></span>${ic('chevron_right')}</button></li>`).join('')}</ul></main>${nav('index.html')}`;
  }
  function who(d, src) {
    if (!long(d)) {
      const names = [...src.querySelectorAll('.running .rchip')].map(copy);
      return `<ul class="ph-who">${names.map(c => { const i = c.querySelector('.icon'), y = c.classList.contains('me'); const g = i ? i.textContent : 'person'; if (i) i.remove(); return `<li class="on" data-l="${y ? 'you' : 'conv'}">${ic(g)}<span>${c.innerHTML}</span></li>`; }).join('')}</ul>`;
    }
    const on = new Set([...src.querySelectorAll('.lines .ll')].map(x => x.dataset.l));
    return `<ul class="ph-who">${Object.entries(PLACES).map(([k, [i, j, e]]) => `<li data-l="${k}"${on.has(k) ? ' class="on"' : ''}>${ic(i)}<span>${both(j, e)}</span></li>`).join('')}</ul>`;
  }

  function step(from) {
    const { d, n } = at, D = DAYS[d], art = source(d, n);
    const src = long(d) ? art : art.querySelector(`div.fb[data-form="${D.form}"]`);
    const time = TIMES.find(t => n >= t[3] && n <= t[4]);
    const marks = Array.from({ length: D.of }, (_, i) => `<i class="${i < n ? 'done' : ''}${long(d) && TIMES.some(t => t[3] === i + 1 && i) ? ' gap' : ''}"></i>`).join('');
    ph.innerHTML = `<header class="ph-top ph-in"><button type="button" class="ph-ib" data-ph="back" aria-label="${root.lang === 'en' ? 'Close' : '閉じる'}">${ic('close')}</button><div class="ph-prog">${marks}</div><span class="ph-count">${n} / ${D.of}</span></header>
      <main class="ph-body"><p class="ph-kick">${both(D.name[0], D.name[1])}${long(d) ? ' · ' + both(time[1], time[2]) : ''}</p>
      <h1 class="ph-title">${art.querySelector('.st-title').innerHTML}</h1>${who(d, src)}<div class="screen" role="log"></div></main><footer class="ph-act"></footer>`;
    const box = ph.querySelector('.screen'), act = ph.querySelector('.ph-act'), body = ph.querySelector('.ph-body');
    const queue = [...src.querySelectorAll('.screen')].flatMap(s => [...s.children]).map(copy);
    const show = (node, i) => { node.classList.add('come'); node.style.animationDelay = i * 90 + 'ms'; box.append(node); };
    const down = () => requestAnimationFrame(() => body.scrollTo({ top: body.scrollHeight, behavior: still() ? 'auto' : 'smooth' }));
    const last = n === D.of;
    const forward = again => {
      act.innerHTML = `<button type="button" class="ph-b ph-turn" data-ph="${again ? 'again' : 'sheet'}">${again ? both('ほかの答え', 'Other answers') : both('詳しく', 'Details')}</button>
        <button type="button" class="ph-b ph-turn ph-next" data-ph="next">${last ? both('終わる', 'Finish') : both('次へ', 'Next')}${ic(last ? 'check' : 'arrow_forward')}</button>`;
    };
    let asked = 0;
    function run() {
      let i = 0;
      while (queue.length) {
        const node = queue.shift();
        const answers = node.querySelector('.answers');
        if (!answers) { show(node, i++); continue; }
        const results = [...node.querySelectorAll('.answer-result')];
        results.forEach(r => r.remove()); answers.remove();
        show(node, i++);
        const key = `${d}:${n}:${asked++}`;
        const ask = () => {
          act.innerHTML = [...answers.children].map(b => `<button type="button" class="ph-b${b.classList.contains('main') ? ' ph-main' : ''}" data-say="${b.dataset.answer}">${b.innerHTML}</button>`).join('');
          act.onclick = ev => {
            const b = ev.target.closest('[data-say]');
            if (!b) return;
            act.onclick = null;
            const mine = document.createElement('p');
            mine.className = 'msg from-you'; mine.innerHTML = b.innerHTML;
            const back = copy(results.find(r => r.dataset.result === b.dataset.say) || results[0]);
            back.hidden = false;
            show(mine, 0); show(back, 3);
            const main = b.classList.contains('ph-main');
            if (main) { if (!picked.includes(key)) answered([...picked, key]); run(); } else {
              forward(true);
              act.querySelector('[data-ph="again"]').onclick = () => { mine.remove(); back.remove(); ask(); };
            }
            down();
          };
        };
        ask();
        setTimeout(down, i * 90 + 200);
        return;
      }
      forward(false);
    }
    run();
    body.scrollTop = 0;
    slide(body, from);
  }

  function end() {
    const d = at.d, count = picked.filter(k => k.startsWith(d + ':')).length, other = { aria: 'sonata', sonata: 'project', project: 'ddl', ddl: 'aria' }[d];
    ph.innerHTML = `<header class="ph-top"><b>${both(...DAYS[d].name)}</b></header><main class="ph-body"><h1 class="ph-h">${both('1日が終わりました', 'The day is done')}</h1>
      <p class="ph-lead">${both(`${DAYS[d].of}ステップのうち、あなたが答えたのは${count}回でした。`, `Of ${DAYS[d].of} steps, you answered ${count} ${count === 1 ? 'time' : 'times'}.`)}</p>
      <ul class="ph-days"><li><button type="button" class="ph-day" data-day="${other}"${DAYS[other].form ? ` data-form="${DAYS[other].form}"` : ''}><strong>${both('次は' + DAYS[other].name[0], 'Next: ' + DAYS[other].name[1])}</strong><small>${both(...DAYS[other].say)}</small>${ic('play_arrow')}</button></li></ul></main>${nav('index.html')}`;
  }

  function sheet() {
    const { d, n } = at, art = source(d, n), src = long(d) ? art : art.querySelector(`div.fb[data-form="${DAYS[d].form}"]`);
    const all = [...src.querySelectorAll(':scope > .lines, :scope > .fbox')].map(copy);
    all.forEach(x => x.classList.remove('fold'));  // every row shows: nothing here opens the ones a wide window folds away
    lift(both('このステップで起きること', 'What happens in this step'), all);
  }

  function draw(from) { if (at.d) step(from); else home(); }
  function go(d, n) { answered([]); Object.assign(at, { d, n }); enter(place(d, n)); step(1); }
  function move(by) {
    const n = at.n + by;
    if (n < 1) return;
    if (n > DAYS[at.d].of) { end(); return; }
    at.n = n; stay(place(at.d, n)); step(by);
  }
  start({
    route(from) { Object.assign(at, read()); draw(from); },
    wide() { if (at.d) dispatchEvent(new CustomEvent('ddl-wide', { detail: { ...at } })); },
    press(ev, does) {
      const day = ev.target.closest('[data-day]'), book = ev.target.closest('[data-book]');
      if (book) { lift(book.querySelector('b').innerHTML, [...document.querySelector(`#${book.dataset.book} .sheet-body`).children].map(copy)); return; }
      if (day) go(day.dataset.day, +day.dataset.n || 1);
      else if (does === 'next') move(1);
      else if (does === 'sheet') sheet();
    },
    swipe(by) { if (at.d && (by < 0 || ph.querySelector('[data-ph="next"]'))) move(by); },
  });
})();
