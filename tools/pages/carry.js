/* The language and the theme go along in the link to another of the pages, for a browser that keeps nothing between files.
 * An address that names them follows a later choice, so that a reload keeps what was chosen last. */
(() => {
  const PAGES = ['guide.html', 'index.html', 'philosophy.html', 'benchmark.html'];
  document.addEventListener('click', ev => {
    const a = ev.target.closest('a[href]');
    const page = a && a.getAttribute('href').split('#')[0];
    if (!PAGES.includes(page)) return;
    const { lang, dataset } = document.documentElement;
    a.setAttribute('href', page + '#lang=' + lang + (dataset.theme ? '&theme=' + dataset.theme : ''));
  }, true);
  document.addEventListener('click', ev => {
    if (!ev.target.closest('[data-lang], [data-theme-choice]')) return;
    const { lang, dataset } = document.documentElement;
    const now = { lang, theme: dataset.theme };
    const old = location.hash.slice(1);
    const next = old.split('&').map(p => { const key = p.split('=')[0]; return p.includes('=') && now[key] ? key + '=' + now[key] : p; }).join('&');
    if (next !== old) try { history.replaceState(null, '', '#' + next); } catch (e) { /* a file page may refuse it; the choice is kept */ }
  });
})();
