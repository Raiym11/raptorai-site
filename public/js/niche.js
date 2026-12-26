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
  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function status(box, txt) {
    var h = box.closest('.nx-chat'); h = h && h.querySelector('.nx-chat-h small');
    if (h) { h.textContent = txt; h.classList.toggle('typing', txt !== 'в работе'); }
  }
  function play(box, scene, animate) {
    timers.forEach(clearTimeout); timers = [];
    box.innerHTML = ''; status(box, 'в работе');
    var steps = scene.split('|').map(node).filter(Boolean);
    if (!animate || reduce) { steps.forEach(function (n) { n.classList.add('in'); box.appendChild(n); }); return; }
    var t = 300;
    steps.forEach(function (n) {
      var bot = n.classList.contains('b');
      if (bot) {
        var dots = el('div', 'nx-m b nx-typing', '<span></span><span></span><span></span>');
        later(function () { box.appendChild(dots); status(box, 'печатает…'); requestAnimationFrame(function () { dots.classList.add('in'); }); }, t);
        t += 950;
        later(function () { dots.remove(); status(box, 'в работе'); box.appendChild(n); requestAnimationFrame(function () { n.classList.add('in'); }); }, t);
        t += 700;
      } else {
        later(function () { box.appendChild(n); requestAnimationFrame(function () { n.classList.add('in'); }); }, t);
        t += n.classList.contains('nx-sys') ? 600 : 750;
      }
    });
    return t;
  }
  // чат на первом экране: живая переписка с «печатает…»
  var hb = document.querySelector('.nx-hero-chat .nx-msgs');
  if (hb) {
    var scene = [].slice.call(hb.children).map(function (x) { return (x.classList.contains('u') ? 'u:' : 'b:') + x.textContent; }).join('|');
    if (reduce) [].slice.call(hb.children).forEach(function (x) { x.classList.add('in'); });
    else { hb.style.minHeight = hb.offsetHeight + 'px'; setTimeout(function () { play(hb, scene, true); timers = []; }, 200); }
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
    items.forEach(function (b, j) { b.classList.remove('run'); b.classList.toggle('on', j === i); b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
    if (animate && !user && !reduce) { void items[i].offsetWidth; items[i].classList.add('run'); }
    play(box, items[i].getAttribute('data-s'), animate);
  }
  items.forEach(function (b, i) { b.addEventListener('click', function () { user = true; clearInterval(auto); show(i, true); }); });
  show(0, false);
  if ('IntersectionObserver' in window && !reduce) {
    new IntersectionObserver(function (es) {
      if (es[0].isIntersecting && !seen) {
        seen = true; show(0, true);
        auto = setInterval(function () { if (!user) show((k + 1) % items.length, true); }, 8000);
      } else if (!es[0].isIntersecting) { clearInterval(auto); seen = false; }
    }, { threshold: .35 }).observe(cap);
  }
})();
