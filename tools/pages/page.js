/* The switches and the frames of a page that reads from top to bottom. It runs after the page's own script,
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

  setLang(root.lang === 'en' ? 'en' : 'ja', false);
  markTheme();
  if (document.fonts) {
    document.fonts.load('24px "Material Symbols Rounded"').then(faces => {
      if (faces && faces.length) root.classList.add('icons-ready');
    }, () => {});
  }
})();
