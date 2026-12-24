/* The switches, the chapters and the frames of a page that reads from top to bottom. It runs after the page's own script,
 * so what that script drew is there; `dd-lang` tells that script when the language changes. */
(() => {
  'use strict';
  const root = document.documentElement;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  // A browser that refuses storage still switches; the choice then goes along in the links between the pages.
  const keep = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* see above */ } };
  const darkMq = matchMedia('(prefers-color-scheme: dark)');

  function setLang(l, save) {
    root.lang = l;
    if (save) keep('ddl-experience-lang', l);
    $$('[data-lang]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lang === l)));
    const k = l === 'en' ? 'En' : 'Ja';
    $$('[data-label-ja]').forEach(el => el.setAttribute('aria-label', el.dataset['label' + k]));
    document.title = root.dataset['title' + k];
    document.dispatchEvent(new Event('dd-lang'));
    frames();
  }
  const markTheme = () => {
    const now = root.dataset.theme || (darkMq.matches ? 'dark' : 'light');
    $$('[data-theme-choice]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.themeChoice === now)));
  };
  $$('[data-lang]').forEach(b => b.addEventListener('click', () => setLang(b.dataset.lang, true)));
  $$('[data-theme-choice]').forEach(b => b.addEventListener('click', () => {
    root.dataset.theme = b.dataset.themeChoice;
    keep('ddl-experience-theme', b.dataset.themeChoice);
    markTheme();
  }));
  darkMq.addEventListener('change', markTheme);

  /* A frame that scrolls sideways says so, and can be reached and named from the keyboard; one that fits is left alone */
  const hints = new Map();
  const goesOn = s => s.classList.toggle('goes-on', s.scrollWidth - s.clientWidth - s.scrollLeft > 8);
  const sideways = s => {
    const p = document.createElement('p');
    p.className = 'sideways';
    p.innerHTML = '<span lang="ja">横に続きます</span><span lang="en">Goes on to the side</span><span class="icon" aria-hidden="true">arrow_forward</span>';
    s.after(p);
    s.addEventListener('scroll', () => goesOn(s), { passive: true });
    return p;
  };
  function frames() {
    $$('.scroll').forEach(s => {
      const wide = s.scrollWidth > s.clientWidth + 1;
      if (wide && !hints.has(s)) hints.set(s, sideways(s));
      if (hints.has(s)) hints.get(s).hidden = !wide;
      goesOn(s);
      if (s.scrollWidth > s.clientWidth + 1) {
        const box = s.closest('.fig');
        const title = box && $('.fig-title [lang="' + root.lang + '"]', box);
        s.tabIndex = 0;
        s.setAttribute('role', 'region');
        s.setAttribute('aria-label', title ? title.textContent : root.lang === 'en' ? 'Table' : '表');
      } else {
        s.removeAttribute('tabindex');
        s.removeAttribute('role');
        s.removeAttribute('aria-label');
      }
    });
  }
  let framing = 0;
  addEventListener('resize', () => { cancelAnimationFrame(framing); framing = requestAnimationFrame(frames); });

  /* The chapter being read, and on a narrow screen the list that opens from it */
  const nav = $('.chapters');
  const opener = $('.chap-btn');
  const links = $$('.chapters a');
  const chapters = links.map(a => $(a.getAttribute('href')));
  const top = Array.from($('.chap-now').childNodes, n => n.cloneNode(true));
  const openNav = on => { nav.classList.toggle('is-open', on); opener.setAttribute('aria-expanded', String(on)); };
  opener.addEventListener('click', () => openNav(!nav.classList.contains('is-open')));
  links.forEach(a => a.addEventListener('click', () => openNav(false)));
  nav.addEventListener('keydown', ev => { if (ev.key === 'Escape' && nav.classList.contains('is-open')) { openNav(false); opener.focus(); } });
  let reading = -2;
  const markChapter = () => {
    let at = -1;
    chapters.forEach((s, i) => { if (s.getBoundingClientRect().top < 160) at = i; });
    if (at === reading) return;
    reading = at;
    links.forEach((a, i) => { if (i === at) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    $('.chap-now').replaceChildren(...(at < 0 ? top : Array.from(links[at].childNodes)).map(n => n.cloneNode(true)));
  };
  let marking = 0;
  addEventListener('scroll', () => { cancelAnimationFrame(marking); marking = requestAnimationFrame(markChapter); }, { passive: true });

  setLang(root.lang === 'en' ? 'en' : 'ja', false);
  markTheme();
  markChapter();
  // A link that names a language or a theme may name a chapter too: #lang=en&system
  const parts = location.hash.slice(1).split('&');
  const place = parts.length > 1 && parts.find(p => p && !p.includes('=') && document.getElementById(p));
  if (place) requestAnimationFrame(() => document.getElementById(place).scrollIntoView({ behavior: 'instant' }));
  if (document.fonts) {
    document.fonts.load('24px "Material Symbols Rounded"').then(faces => {
      if (faces && faces.length) root.classList.add('icons-ready');
    }, () => {});
  }
})();
