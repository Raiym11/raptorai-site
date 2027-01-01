// ===== Источник заявки: откуда пришёл человек (первый и последний заход) =====
(function(){
  if (window.raSource) return;
  function label(p, ref){
    var s=(p.utm_source||'').toLowerCase(), m=(p.utm_medium||'').toLowerCase(), r=(ref||'').toLowerCase();
    if (p.yclid || (/yandex|direct/.test(s) && /cpc|ppc|paid|direct/.test(m))) return 'Яндекс Директ';
    if (p.gclid) return 'Google Реклама';
    if (/instagram|insta|ig$/.test(s) || /instagram\.com/.test(r)) return /cpc|paid|ads/.test(m)||p.fbclid ? 'Инстаграм реклама' : 'Инстаграм';
    if (p.fbclid || /facebook/.test(s) || /facebook\.com/.test(r)) return 'Facebook';
    if (/telegram|tg/.test(s) || /t\.me|telegram/.test(r)) return 'Телеграм';
    if (/astanahub/.test(s) || /astanahub/.test(r)) return 'Astana Hub';
    if (/threads/.test(s) || /threads\.net/.test(r)) return 'Threads';
    if (/tiktok/.test(s) || /tiktok/.test(r)) return 'ТикТок';
    if (/vc\.ru/.test(r) || /vc/.test(s)) return 'vc.ru';
    if (s) return s + (m ? ' / ' + m : '');
    if (/yandex\.|ya\.ru/.test(r)) return 'Яндекс поиск';
    if (/google\./.test(r)) return 'Google поиск';
    if (/bing\.|duckduckgo|mail\.ru|rambler/.test(r)) return 'Другой поиск';
    if (/chatgpt|openai|perplexity|claude\.ai|gemini|alice|neuro/.test(r)) return 'Нейросеть (ответ ии)';
    if (r && r.indexOf(location.hostname) < 0) return 'Ссылка: ' + r.replace(/^https?:\/\//,'').split('/')[0];
    return 'Прямой заход';
  }
  var keys=['utm_source','utm_medium','utm_campaign','utm_content','utm_term','yclid','gclid','fbclid'];
  var q=new URLSearchParams(location.search), p={}, has=false;
  keys.forEach(function(k){ var v=q.get(k); if(v){ p[k]=v.slice(0,120); has=true; } });
  var ref=document.referrer||'', external=ref && ref.indexOf(location.hostname)<0;
  var now={ src: label(p, ref), utm: p, ref: ref.slice(0,200), land: location.pathname, ts: new Date().toISOString() };
  var first=null, last=null;
  try { first=JSON.parse(localStorage.getItem('ra_src_first')||'null'); last=JSON.parse(localStorage.getItem('ra_src_last')||'null'); } catch(e){}
  if (!first) { first=now; try{ localStorage.setItem('ra_src_first', JSON.stringify(now)); }catch(e){} }
  if (has || external || !last) { last=now; try{ localStorage.setItem('ra_src_last', JSON.stringify(now)); }catch(e){} }
  window.raSource=function(){
    var t = last.src === first.src ? last.src : last.src + ' (впервые: ' + first.src + ')';
    return { lead_source: t, source_first: first, source_last: last };
  };
})();

// ===== CHAT WIDGET (ИИ-ассистент RaptorAI, n8n) =====
// TODO: замените на реальный webhook-адрес вашего workflow в n8n
const CHAT_WEBHOOK_URL = 'https://functions.yandexcloud.net/d4erfg6tb5en26f40a8r?r=chat';

let chatOpened = false;
let chatGatePassed = false;
let chatUserName = '';
let chatUserEmail = '';
let chatPendingImage = null; // dataURL base64
let chatHistoryMessages = [];
const CHAT_STORAGE_KEY = 'raptorai_chat_history';

function saveChatHistory() {
  try {
    localStorage.setItem(CHAT_STORAGE_KEY, JSON.stringify({
      name: chatUserName,
      email: chatUserEmail,
      gatePassed: chatGatePassed,
      messages: chatHistoryMessages
    }));
  } catch (e) { /* localStorage unavailable, ignore */ }
}

function restoreChatHistory() {
  try {
    const raw = localStorage.getItem(CHAT_STORAGE_KEY);
    if (!raw) return;
    const data = JSON.parse(raw);
    if (!data || !data.gatePassed) return;
    chatUserName = data.name || '';
    chatUserEmail = data.email || '';
    chatGatePassed = true;
    document.getElementById('chat-gate').style.display = 'none';
    document.getElementById('chat-body').style.display = 'flex';
    document.getElementById('chat-input-row').style.display = 'flex';
    (data.messages || []).forEach(function(m) {
      appendChatMessage(m.role, m.text, m.imageUrl, m.time, m.cta);
    });
    chatHistoryMessages = data.messages || [];
  } catch (e) { /* corrupted history, ignore */ }
}

function toggleChat() {
  const panel = document.getElementById('chat-panel');
  chatOpened = !chatOpened;
  panel.classList.toggle('open', chatOpened);
  if (chatOpened) document.getElementById('chat-unread-dot').style.display = 'none';
}

function chatSessionId() {
  try {
    let id = localStorage.getItem('raptorai_chat_sid');
    if (!id) { id = Date.now().toString(36) + Math.random().toString(36).slice(2, 8); localStorage.setItem('raptorai_chat_sid', id); }
    return id;
  } catch (e) { return 'tmp' + Math.random().toString(36).slice(2, 10); }
}
const CHAT_SESSION_ID = chatSessionId();

// Чат открывается сразу, без имени и email. Контакт агент спрашивает сам по ходу диалога.
function openChatWithoutGate() {
  chatGatePassed = true;
  if (!chatUserName) chatUserName = 'Гость';
  if (!chatUserEmail) chatUserEmail = 'guest-' + CHAT_SESSION_ID + '@chat.raptorai.ru';
  document.getElementById('chat-gate').style.display = 'none';
  document.getElementById('chat-body').style.display = 'flex';
  document.getElementById('chat-input-row').style.display = 'flex';
  const legal = document.getElementById('chat-legal'); if (legal) legal.style.display = 'block';
  if (!chatHistoryMessages.length) {
    appendChatMessage('bot', 'Здравствуйте! Я ИИ-ассистент RaptorAI. Спросите про цены, сроки или примеры работ. Когда захотите точный расчёт, передам вашу задачу менеджеру.');
  }
}
function passChatGate() { openChatWithoutGate(); }

function onChatInputChange() {
  const ta = document.getElementById('chat-text-input');
  ta.style.height = 'auto';
  ta.style.height = Math.min(ta.scrollHeight, 90) + 'px';
  updateSendButtonState();
}

function onChatKeydown(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendChatMessage();
  }
}

function updateSendButtonState() {
  const text = document.getElementById('chat-text-input').value.trim();
  document.getElementById('chat-send-btn').disabled = !text && !chatPendingImage;
}

function onChatFileSelected(event) {
  const file = event.target.files[0];
  if (!file) return;
  if (!/^image\/(png|jpe?g|webp|gif)$/i.test(file.type) || file.size > 2 * 1024 * 1024) {
    event.target.value = '';
    appendChatMessage('bot', 'Прикрепите картинку PNG, JPG или WebP до 2 МБ.');
    return;
  }
  const reader = new FileReader();
  reader.onload = function(e) {
    chatPendingImage = e.target.result;
    document.getElementById('chat-preview-img').src = chatPendingImage;
    document.getElementById('chat-preview').style.display = 'flex';
    updateSendButtonState();
  };
  reader.readAsDataURL(file);
}

function removeChatImage() {
  chatPendingImage = null;
  document.getElementById('chat-file-input').value = '';
  document.getElementById('chat-preview').style.display = 'none';
  updateSendButtonState();
}

function appendChatMessage(role, text, imageUrl, savedTime, showConsultCta) {
  const body = document.getElementById('chat-body');
  const div = document.createElement('div');
  div.className = 'chat-msg ' + role;
  if (text) div.appendChild(document.createTextNode(text));
  if (imageUrl) {
    const img = document.createElement('img');
    img.src = imageUrl;
    div.appendChild(img);
  }
  const timeStr = savedTime || new Date().toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' });
  const timeEl = document.createElement('span');
  timeEl.className = 'chat-msg-time';
  timeEl.textContent = timeStr;
  div.appendChild(timeEl);
  body.appendChild(div);

  if (showConsultCta) {
    const cta = document.createElement('a');
    cta.href = '#contact';
    cta.className = 'chat-cta-btn';
    cta.textContent = 'Получить расчёт';
    cta.onclick = function () {
      toggleChat();
      setTimeout(function () {
        const target = document.getElementById('contact');
        if (target) target.scrollIntoView({ behavior: 'smooth' });
      }, 150);
    };
    body.appendChild(cta);
  }

  body.scrollTop = body.scrollHeight;

  if (!savedTime) {
    chatHistoryMessages.push({ role: role, text: text || '', imageUrl: imageUrl || null, time: timeStr, cta: !!showConsultCta });
    saveChatHistory();
  }
}

function showChatTyping() {
  const body = document.getElementById('chat-body');
  const div = document.createElement('div');
  div.className = 'chat-typing';
  div.id = 'chat-typing-indicator';
  div.innerHTML = '<span></span><span></span><span></span>';
  body.appendChild(div);
  body.scrollTop = body.scrollHeight;
}
function hideChatTyping() {
  const el = document.getElementById('chat-typing-indicator');
  if (el) el.remove();
}

async function sendChatMessage() {
  if (!chatGatePassed) return;
  const textInput = document.getElementById('chat-text-input');
  const text = textInput.value.trim();
  const image = chatPendingImage;
  if (!text && !image) return;
  if (text.length > 2000) {
    appendChatMessage('bot', 'Сообщение слишком длинное, сократите его до 2000 символов.');
    return;
  }
  // Лимит на стороне страницы: не больше 20 сообщений за 10 минут
  // (быстрые сообщения подряд склеиваются в один запрос, см. debounce ниже)
  try {
    const now = Date.now();
    const log = JSON.parse(localStorage.getItem('raptorai_chat_rl') || '[]').filter(function (t) { return now - t < 600000; });
    if (log.length >= 20) {
      appendChatMessage('bot', 'Слишком много сообщений подряд. Подождите немного и напишите снова.');
      return;
    }
    log.push(now);
    localStorage.setItem('raptorai_chat_rl', JSON.stringify(log));
  } catch (e) { /* localStorage недоступен, лимит пропускаем */ }

  appendChatMessage('user', text, image);
  textInput.value = '';
  textInput.style.height = 'auto';
  removeChatImage();
  updateSendButtonState();
  queueChatMessage(text, image);
}

// ===== Debounce: быстрые сообщения подряд уходят одним запросом =====
const CHAT_DEBOUNCE_MS = 2500;
const CHAT_BATCH_SEPARATOR = '\n---\n';
const CHAT_BATCH_MAX_CHARS = 6000;
let chatBuffer = [];
let chatBufferImage = null;
let chatBufferTimer = null;
let chatInFlight = false;

function ensureChatTyping() {
  // Индикатор всегда в конце ленты, под последним сообщением пользователя
  const el = document.getElementById('chat-typing-indicator');
  const body = document.getElementById('chat-body');
  if (el && body) { body.appendChild(el); body.scrollTop = body.scrollHeight; }
  else if (!el) showChatTyping();
}

function queueChatMessage(text, image) {
  // В один запрос уходит максимум одна картинка: если в пачке уже есть другая, отправляем пачку сразу
  if (image && chatBufferImage && chatBuffer.length) {
    clearTimeout(chatBufferTimer);
    flushChatBuffer();
  }
  if (text) chatBuffer.push(text);
  if (image) chatBufferImage = image;
  ensureChatTyping();
  clearTimeout(chatBufferTimer);
  const size = chatBuffer.join(CHAT_BATCH_SEPARATOR).length;
  chatBufferTimer = setTimeout(flushChatBuffer, size > CHAT_BATCH_MAX_CHARS ? 0 : CHAT_DEBOUNCE_MS);
}

async function flushChatBuffer() {
  chatBufferTimer = null;
  if (chatInFlight) return; // следующая пачка уйдёт, когда придёт ответ на предыдущую
  if (!chatBuffer.length && !chatBufferImage) return;
  const message = chatBuffer.join(CHAT_BATCH_SEPARATOR);
  const image = chatBufferImage;
  chatBuffer = [];
  chatBufferImage = null;
  chatInFlight = true;
  try { if (window.ym && !window.__raChatGoal) { window.__raChatGoal = 1; ym(112281876, 'reachGoal', 'chat_msg'); } } catch (e) {}
  ensureChatTyping();

  try {
    const response = await fetch(CHAT_WEBHOOK_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        name: chatUserName,
        email: chatUserEmail,
        session_id: CHAT_SESSION_ID,
        message: message,
        image: image || null,
        source: 'raptorai.ru', lead_source: window.raSource ? window.raSource().lead_source : ''
      })
    });
    const data = await response.json();
    hideChatTyping();
    let replyText = data.reply || 'Принял, скоро отвечу подробнее.';
    const hasCta = /\[CTA:CONSULT\]/i.test(replyText);
    replyText = replyText.replace(/\[CTA:CONSULT\]/gi, '').trim();
    appendChatMessage('bot', replyText, null, null, hasCta);
  } catch (err) {
    hideChatTyping();
    appendChatMessage('bot', 'Не получилось отправить сообщение — попробуйте ещё раз чуть позже или напишите нам через форму на сайте.');
  }
  chatInFlight = false;
  // Пока шёл запрос, пользователь мог написать ещё: индикатор остаётся, пачка уходит следом
  if (chatBuffer.length || chatBufferImage) {
    ensureChatTyping();
    if (!chatBufferTimer) chatBufferTimer = setTimeout(flushChatBuffer, 0);
  }
}

restoreChatHistory();
if (!chatGatePassed) openChatWithoutGate();
else { const lg = document.getElementById('chat-legal'); if (lg) lg.style.display = 'block'; }


/* Контекстное меню чата: правая кнопка по сообщению -> фирменная кнопка "Копировать" */
(function () {
  var body = document.getElementById('chat-body');
  if (!body || window.__chatCtx) return;
  window.__chatCtx = true;

  var st = document.createElement('style');
  st.textContent =
    '.rai-ctx{position:fixed;z-index:2147483000;min-width:168px;padding:6px;border-radius:14px;' +
    'background:linear-gradient(170deg,rgba(18,32,44,.96),rgba(8,13,19,.97));border:1px solid rgba(0,212,255,.4);' +
    'box-shadow:0 0 0 1px rgba(0,212,255,.12),0 18px 50px -12px rgba(0,212,255,.45);' +
    '-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);' +
    'opacity:0;transform:scale(.94) translateY(-4px);transform-origin:top left;pointer-events:none;' +
    'transition:opacity .16s ease,transform .18s cubic-bezier(.2,.9,.3,1.2)}' +
    '.rai-ctx.on{opacity:1;transform:none;pointer-events:auto}' +
    '.rai-ctx button{display:flex;align-items:center;gap:10px;width:100%;padding:10px 14px;border:0;border-radius:9px;' +
    'background:transparent;color:#eaf8ff;font:600 14px/1 Manrope,Inter,sans-serif;cursor:pointer;text-align:left}' +
    '.rai-ctx button:hover,.rai-ctx button:focus-visible{background:rgba(0,212,255,.16);outline:0;color:#fff}' +
    '.rai-ctx svg{width:16px;height:16px;flex:none;stroke:#00d4ff;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}' +
    '.rai-ctx.ok button{color:#00d4ff}';
  document.head.appendChild(st);

  var menu = document.createElement('div');
  menu.className = 'rai-ctx';
  menu.setAttribute('role', 'menu');
  menu.innerHTML = '<button type="button" role="menuitem"><svg viewBox="0 0 24 24"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg><span>Копировать</span></button>';
  document.body.appendChild(menu);
  var btn = menu.querySelector('button'), label = menu.querySelector('span');
  var current = '', timer = null;

  function hide() {
    menu.classList.remove('on', 'ok');
    label.textContent = 'Копировать';
    clearTimeout(timer);
  }

  function msgText(el) {
    var out = '';
    el.childNodes.forEach(function (n) { if (n.nodeType === 3) out += n.nodeValue; });
    return out.trim();
  }

  function copy(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (res, rej) {
      var ta = document.createElement('textarea');
      ta.value = text; ta.style.cssText = 'position:fixed;opacity:0;top:0;left:0';
      document.body.appendChild(ta); ta.select();
      var ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta);
      ok ? res() : rej();
    });
  }

  body.addEventListener('contextmenu', function (e) {
    var el = e.target.closest ? e.target.closest('.chat-msg') : null;
    if (!el) return;
    var sel = window.getSelection ? String(window.getSelection()) : '';
    var text = sel && sel.trim() && el.contains(window.getSelection().anchorNode) ? sel.trim() : msgText(el);
    if (!text) return;
    e.preventDefault();
    current = text;
    hide();
    menu.style.left = '0px'; menu.style.top = '0px';
    var w = menu.offsetWidth, h = menu.offsetHeight;
    var z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1;
    var x = Math.min(e.clientX / z, window.innerWidth / z - w - 8);
    var y = Math.min(e.clientY / z, window.innerHeight / z - h - 8);
    menu.style.left = Math.max(8, x) + 'px';
    menu.style.top = Math.max(8, y) + 'px';
    requestAnimationFrame(function () { menu.classList.add('on'); btn.focus({ preventScroll: true }); });
  });

  btn.addEventListener('click', function () {
    copy(current).then(function () {
      menu.classList.add('ok'); label.textContent = 'Скопировано';
      try { if (window.ym) ym(112281876, 'reachGoal', 'chat_copy'); } catch (e) {}
    }, function () { label.textContent = 'Не удалось'; });
    timer = setTimeout(hide, 900);
  });

  document.addEventListener('mousedown', function (e) { if (!menu.contains(e.target)) hide(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') hide(); });
  window.addEventListener('blur', hide);
  window.addEventListener('resize', hide);
  body.addEventListener('scroll', hide);
})();

/* Мобильный чат: окно держится в видимой области, когда открыта клавиатура */
(function () {
  var vv = window.visualViewport;
  if (!vv) return;
  function fit() {
    var p = document.getElementById('chat-panel');
    if (!p) return;
    if (window.innerWidth > 600 || !p.classList.contains('open')) {
      p.style.top = ''; p.style.bottom = ''; p.style.height = ''; p.style.maxHeight = '';
      return;
    }
    p.style.top = (vv.offsetTop + 8) + 'px';
    p.style.bottom = 'auto';
    p.style.height = (vv.height - 16) + 'px';
    p.style.maxHeight = 'none';
  }
  vv.addEventListener('resize', fit);
  vv.addEventListener('scroll', fit);
  document.addEventListener('focusin', function () { setTimeout(fit, 50); setTimeout(fit, 350); });
  document.addEventListener('click', function () { setTimeout(fit, 60); });
})();
