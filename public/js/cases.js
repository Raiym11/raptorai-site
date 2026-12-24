/* Кейсы: кнопка «Подробнее» открывает мини-окно */
(function () {
  var dlg;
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
    if (typeof dlg.showModal === 'function') {
      dlg.showModal();
      document.documentElement.classList.add('cd-lock');
      dlg.scrollTop = 0;
    } else {
      location.hash = 'contact';
    }
  });
})();
