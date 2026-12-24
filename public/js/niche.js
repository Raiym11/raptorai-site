/* Страницы услуг: живые примеры переписки (шаблон tools/niche_v3.py) */
(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function node(step) {
    var i = step.indexOf(':'), t = step.slice(0, i), v = step.slice(i + 1);
    if (t === 'u') return el('div', 'nx-m u', esc(v));
    if (t === 'b') return el('div', 'nx-m b', esc(v));
    if (t === 'v') return el('div', 'nx-m v', '<i class="fa-solid fa-microphone"></i> Голосовое ' + esc(v));
    if (t === 'k') return el('div', 'nx-keys', v.split(';').map(function (x) { return '<span>' + esc(x) + '</span>'; }).join(''));
    if (t === 'c') { var j = v.indexOf(':'); return el('div', 'nx-sys', '<i class="' + esc(v.slice(0, j)) + '"></i>' + esc(v.slice(j + 1))); }
    return null;
  }
  var timers = [];
  function play(box, scene, animate) {
    timers.forEach(clearTimeout); timers = [];
    box.innerHTML = '';
    scene.split('|').forEach(function (st, k) {
      var n = node(st); if (!n) return;
      box.appendChild(n);
      if (animate && !reduce) timers.push(setTimeout(function () { n.classList.add('in'); }, 250 + k * 650));
      else n.classList.add('in');
    });
  }
  // чат на первом экране: сообщения появляются по очереди
  var hb = document.querySelector('.nx-hero-chat .nx-msgs');
  if (hb) {
    var hk = [].slice.call(hb.children);
    if (reduce) hk.forEach(function (x) { x.classList.add('in'); });
    else hk.forEach(function (x, i) { setTimeout(function () { x.classList.add('in'); }, 400 + i * 900); });
  }
  // статичные чаты (сравнение «бот и агент»)
  document.querySelectorAll('[data-nx-scene]').forEach(function (c) { play(c, c.getAttribute('data-nx-scene'), false); });

  // возможности: список + демо
  var cap = document.querySelector('.nx-cap');
  if (!cap) return;
  var items = [].slice.call(cap.querySelectorAll('.nx-cap-i')), box = cap.querySelector('.nx-cap-demo .nx-msgs');
  var k = 0, auto = null, seen = false, user = false;
  function show(i, animate) {
    k = i;
    items.forEach(function (b, j) { b.classList.toggle('on', j === i); b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    play(box, items[i].getAttribute('data-s'), animate);
  }
  items.forEach(function (b, i) { b.addEventListener('click', function () { user = true; clearInterval(auto); show(i, true); }); });
  show(0, false);
  if ('IntersectionObserver' in window && !reduce) {
    new IntersectionObserver(function (es) {
      if (es[0].isIntersecting && !seen) {
        seen = true; show(0, true);
        auto = setInterval(function () { if (!user) show((k + 1) % items.length, true); }, 6500);
      } else if (!es[0].isIntersecting) { clearInterval(auto); seen = false; }
    }, { threshold: .35 }).observe(cap);
  }
})();
