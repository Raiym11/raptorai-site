/* Кейсы: кнопка «Подробнее» открывает мини-окно */
(function () {
  var dlg;
  function fmt(t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ':' + ('0' + (t % 60)).slice(-2); }
  function initPlayers(root) {
    root.querySelectorAll('.cd-player').forEach(function (pl) {
      var v = pl.querySelector('video'), tr = pl.querySelector('.cp-track'), fill = pl.querySelector('.cp-fill'), tm = pl.querySelector('.cp-time');
      function toggle() { if (v.paused) { v.play(); } else { v.pause(); } }
      function ui() { pl.classList.toggle('is-playing', !v.paused && !v.ended); pl.classList.toggle('is-muted', v.muted); }
      function prog() { var d = v.duration || 0; fill.style.width = (d ? v.currentTime / d * 100 : 0) + '%'; tm.textContent = fmt(v.currentTime) + (d ? ' / ' + fmt(d) : ''); }
      pl.addEventListener('contextmenu', function (e) { e.preventDefault(); });
      pl.querySelector('.cp-big').addEventListener('click', toggle);
      pl.querySelector('.cp-play').addEventListener('click', toggle);
      v.addEventListener('click', toggle);
      ['play', 'pause', 'ended', 'volumechange'].forEach(function (ev) { v.addEventListener(ev, ui); });
      ['timeupdate', 'loadedmetadata', 'durationchange'].forEach(function (ev) { v.addEventListener(ev, prog); });
      pl.querySelector('.cp-mute').addEventListener('click', function () { v.muted = !v.muted; });
      pl.querySelector('.cp-full').addEventListener('click', function () {
        if (pl.requestFullscreen) { pl.requestFullscreen(); } else if (v.webkitEnterFullscreen) { v.webkitEnterFullscreen(); }
      });
      function seek(e) { var r = tr.getBoundingClientRect(), k = Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)); if (v.duration) { v.currentTime = k * v.duration; } }
      tr.addEventListener('pointerdown', function (e) { tr.setPointerCapture(e.pointerId); seek(e); tr._d = true; });
      tr.addEventListener('pointermove', function (e) { if (tr._d) { seek(e); } });
      tr.addEventListener('pointerup', function () { tr._d = false; });
      tr.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') { v.currentTime += 5; } if (e.key === 'ArrowLeft') { v.currentTime -= 5; } });
      ui(); prog();
    });
  }
  function build() {
    dlg = document.createElement('dialog');
    dlg.className = 'case-dlg';
    dlg.setAttribute('aria-label', 'Подробнее о решении');
    dlg.innerHTML = '<button type="button" class="cd-x" aria-label="Закрыть">&times;</button><div class="cd-body"></div>';
    document.body.appendChild(dlg);
    dlg.addEventListener('click', function (e) {
      if (e.target.closest('.cd-try')) {
        dlg.close();
        var l = document.getElementById('chat-launcher');
        if (l) setTimeout(function () { l.click(); }, 150);
        return;
      }
      if (e.target === dlg || e.target.closest('.cd-x') || e.target.closest('.cd-go')) dlg.close();
    });
    dlg.addEventListener('close', function () {
      dlg.querySelectorAll('video').forEach(function (v) { v.pause(); }); document.documentElement.classList.remove('cd-lock'); });
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-case]');
    if (!b) return;
    var art = b.closest('.case');
    var det = art && art.querySelector('.case-det');
    if (!det) return;
    if (!dlg) build();
    var img = art.querySelector('.cm img');
    var n = art.querySelector('.case-n');
    var t = art.querySelector('h3');
    var body = dlg.querySelector('.cd-body');
    body.innerHTML =
      (img ? '<img class="cd-img" src="' + img.getAttribute('src') + '" alt="">' : '') +
      '<div class="cd-in"><span class="case-n">' + (n ? n.textContent : '') + '</span><h3>' + (t ? t.innerHTML : '') + '</h3>' +
      det.innerHTML +
      '<a href="#contact" class="btn btn-ink cd-go">Обсудить такое же</a></div>';
    dlg.classList.toggle('cd-wide', det.hasAttribute('data-wide'));
    initPlayers(body);
    if (typeof dlg.showModal === 'function') {
      dlg.showModal();
      document.documentElement.classList.add('cd-lock');
      dlg.scrollTop = 0;
    } else {
      location.hash = 'contact';
    }
  });
  // плееры прямо на странице (страницы кейсов), не внутри скрытых описаний
  document.querySelectorAll('.pg-case').forEach(function (r) { initPlayers(r); });
  document.addEventListener('click', function (e) {
    var t = e.target.closest('.pg-case .cd-try');
    if (!t) return;
    var l = document.getElementById('chat-launcher'); if (l) l.click();
  });
})();
