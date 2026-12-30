(function(){
  var KEY = 'capmap-theme', root = document.documentElement;
  var OPTS = [
    ['light', 'Light', '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>'],
    ['dark', 'Dark', '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>'],
    ['system', 'Match my device', '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>']];
  /* 'light' or 'dark' when the reader picked one; nothing saved means match the device */
  var pick = null; try { pick = localStorage.getItem(KEY); } catch(e) {}
  function saved(){ return pick === 'light' || pick === 'dark' ? pick : null; }
  function system(){ try { return matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'; } catch(e) { return 'light'; } }
  function apply(t){ root.setAttribute('data-theme', t); }
  function mark(){ var on = saved() || 'system';
    document.querySelectorAll('#themebtn button').forEach(function(b){ b.setAttribute('aria-pressed', String(b.dataset.t === on)); }); }
  apply(saved() || system());
  function addButton(){
    if (document.getElementById('themebtn')) return;
    var g = document.createElement('div'); g.id = 'themebtn'; g.setAttribute('role', 'group'); g.setAttribute('aria-label', 'Colors');
    OPTS.forEach(function(o){ var b = document.createElement('button'); b.type = 'button'; b.dataset.t = o[0]; b.title = o[1]; b.setAttribute('aria-label', o[1]);
      b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + o[2] + '</svg>';
      b.addEventListener('click', function(){ pick = o[0] === 'system' ? null : o[0];
        try { if (pick) localStorage.setItem(KEY, pick); else localStorage.removeItem(KEY); } catch(e) {}
        apply(saved() || system()); mark(); });
      g.appendChild(b); });
    (document.getElementById('kitnav') || document.body).appendChild(g); mark();
  }
  /* paper is white: print in day colors, then put night mode back */
  var night = false;
  addEventListener('beforeprint', function(){ if (root.getAttribute('data-theme') === 'dark') { night = true; apply('light'); } });
  addEventListener('afterprint', function(){ if (night) { night = false; apply('dark'); } });
  if (document.body) addButton(); else document.addEventListener('DOMContentLoaded', addButton);
  try { matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function(){ if (!saved()) apply(system()); }); } catch(e) {}
})();
