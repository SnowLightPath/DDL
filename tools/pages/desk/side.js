/* The sidebar's width is set before the first paint, so nothing beside it moves: open where the page keeps its room, else
 * folded to its icons, and as the reader last left it at this width. The workflow, whose picture needs the room, is folded
 * at every opening but on a very wide window; there, what the reader chose holds while the page is open. */
(function () {
  var r = document.documentElement, tool = r.classList.contains('dk-tool'), full = tool ? 1920 : 1200, here = null;
  function from(w) { return matchMedia('(min-width: ' + w + 'px)').matches; }
  function brief() { return tool && !from(full); }
  function key() { return 'ddl-experience-side:' + (tool ? 'index' : 'read') + (from(full) ? ':wide' : ''); }
  function kept() { try { return brief() ? here : localStorage.getItem(key()); } catch (e) { return null; } }
  function fold() {
    var said = kept();
    r.classList.toggle('dk-min', from(900) && (said ? said === 'min' : !from(full)));
  }
  window.DD_SIDE = {
    fold: fold,
    flip: function () {
      var next = r.classList.contains('dk-min') ? 'open' : 'min';
      if (brief()) here = next;
      else try { localStorage.setItem(key(), next); } catch (e) { /* it still opens; it is only not remembered */ }
      r.classList.toggle('dk-min', next === 'min');
    }
  };
  r.classList.toggle('is-mac', /Mac|iP/.test(navigator.platform));
  fold();
})();
