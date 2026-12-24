/* Language, theme and the script mark are set before the first paint, so the page never flashes in the other language. */
(function () {
  var r = document.documentElement, h = {};
  r.classList.add('js');
  location.hash.slice(1).split('&').forEach(function (p) {
    var i = p.indexOf('=');
    if (i > 0) h[decodeURIComponent(p.slice(0, i))] = decodeURIComponent(p.slice(i + 1));
  });
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  var l = h.lang || get('ddl-experience-lang') || ((navigator.language || '').toLowerCase().indexOf('ja') === 0 ? 'ja' : 'en');
  r.lang = l === 'en' ? 'en' : 'ja';
  var t = h.theme || get('ddl-experience-theme');
  if (t === 'dark' || t === 'light') r.setAttribute('data-theme', t);
})();
