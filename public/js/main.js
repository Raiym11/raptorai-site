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

// MOBILE NAV
function toggleMobileNav() {
  document.getElementById('nav-hamburger').classList.toggle('open');
  document.getElementById('mobile-nav-panel').classList.toggle('open');
}
function closeMobileNav() {
  document.getElementById('nav-hamburger').classList.remove('open');
  document.getElementById('mobile-nav-panel').classList.remove('open');
}

// FORM
function toggleSubmitState() {
  const btn = document.getElementById('form-submit-btn');
  const consent = document.getElementById('f-consent');
  btn.disabled = !consent.checked;
}


// ===== красивые ошибки формы (вместо alert) =====
function formFail(msg, ids) {
  const m = document.getElementById('form-msg');
  if (m) {
    m.textContent = msg;
    m.classList.remove('show'); void m.offsetWidth; m.classList.add('show');
  }
  (ids || []).forEach(function (id, i) {
    const el = document.getElementById(id);
    if (!el) return;
    const box = el.closest('.form-group') || el.closest('.form-consent') || el;
    box.classList.remove('err'); void box.offsetWidth; box.classList.add('err');
    if (i === 0 && el.focus && el.type !== 'checkbox') el.focus();
  });
}
document.addEventListener('input', function (e) {
  const box = e.target.closest && e.target.closest('.form-group, .form-consent');
  if (box) box.classList.remove('err');
  const m = document.getElementById('form-msg'); if (m) m.classList.remove('show');
});
document.addEventListener('change', function (e) {
  const box = e.target.closest && e.target.closest('.form-consent');
  if (box) box.classList.remove('err');
});

const CONTACT_FORM_WEBHOOK_URL = 'https://functions.yandexcloud.net/d4erfg6tb5en26f40a8r?r=contact';

const FORM_OPENED_AT = Date.now();

const CAPTCHA_SITEKEY = 'ysc1_AAs342bYdUDQDkSIzQZOs1yFKtBjQUUR7HfmzSQgc8adb649';
let captchaToken = '';
let captchaWidget = null;
function initCaptcha() {
  const box = document.getElementById('captcha-box');
  if (!box || box.dataset.ready) return;
  box.dataset.ready = '1';
  window.onRaptorCaptchaLoad = function () {
    try {
      captchaWidget = window.smartCaptcha.render(box, {
        sitekey: CAPTCHA_SITEKEY,
        hl: 'ru',
        callback: function (t) { captchaToken = t; }
      });
    } catch (e) { /* капча недоступна */ }
  };
  const s = document.createElement('script');
  s.src = 'https://smartcaptcha.yandexcloud.net/captcha.js?render=onload&onload=onRaptorCaptchaLoad';
  s.async = true;
  s.onerror = captchaFailed;
  document.head.appendChild(s);
  setTimeout(function () { if (captchaWidget === null) captchaFailed(); }, 10000);
}
function captchaFailed() {
  const box = document.getElementById('captcha-box');
  if (!box || captchaWidget !== null || box.querySelector('.captcha-fail')) return;
  const d = document.createElement('div');
  d.className = 'captcha-fail';
  d.style.cssText = 'padding:12px 14px;border:1px solid rgba(255,255,255,.25);border-radius:10px;font-size:14px;line-height:1.4';
  d.innerHTML = 'Проверка «Я не робот» не загрузилась. Отключите блокировщик рекламы или строгую защиту от отслеживания для этого сайта и обновите страницу. Либо напишите нам в Телеграм: <a href="https://t.me/Raptorairu" target="_blank" rel="noopener">@Raptorairu</a>.';
  box.appendChild(d);
}
(function () {
  const box = document.getElementById('captcha-box');
  if (!box) return;
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(function (en) {
      if (en[0].isIntersecting) { io.disconnect(); initCaptcha(); }
    }, { rootMargin: '600px' });
    io.observe(box);
  } else { initCaptcha(); }
  window.addEventListener('load', function () { setTimeout(initCaptcha, 4000); });
})();
async function submitForm() {
  const honeypot = document.getElementById('f-website').value.trim();
  if (honeypot) {
    document.getElementById('form-body').style.display = 'none';
    document.getElementById('form-success').style.display = 'block';
    return;
  }
  // Слишком быстрая отправка (меньше 3 секунд после открытия страницы) похожа на бота
  if (Date.now() - FORM_OPENED_AT < 3000) {
    document.getElementById('form-body').style.display = 'none';
    document.getElementById('form-success').style.display = 'block';
    return;
  }
  const name = document.getElementById('f-name').value.trim().slice(0, 100);
  const contact = document.getElementById('f-contact').value.trim().slice(0, 200);
  const userTask = ((document.getElementById('f-task')||{}).value||'').trim().slice(0, 3000);
  const qz = (window.__quiz && window.__quiz.get()) || {};
  const hot = !!qz.hot;
  const lines = [];
  if (hot) lines.push('🔥 КРУПНАЯ ЗАЯВКА');
  if (qz.budget) lines.push('Бюджет: ' + qz.budget);
  if (qz.biz) lines.push('Бизнес: ' + qz.biz);
  if (qz.goal) lines.push('Цель: ' + qz.goal);
  if (qz.calc_loss) lines.push('Расчёт на сайте: теряет ~' + qz.calc_loss.toLocaleString('ru-RU') + ' ₽/мес');
  if (userTask) lines.push('Задача: ' + userTask);
  const task = lines.join('\n');
  const consent = document.getElementById('f-consent').checked;
  if (!consent) {
    formFail('Поставьте галочку согласия на обработку данных, чтобы мы могли вам ответить.', ['f-consent']);
    return;
  }
  if (!name || !contact) {
    formFail(!name && !contact ? 'Укажите имя и как с вами связаться.' : (!name ? 'Подскажите, как вас зовут.' : 'Оставьте Телеграм или телефон, чтобы мы могли ответить.'), [!name ? 'f-name' : null, !contact ? 'f-contact' : null].filter(Boolean));
    return;
  }
  // Определяем тип контакта, чтобы заявка попала в нужное поле
  let email = '', phone = '', telegram = '';
  if (/^(https?:\/\/)?t\.me\//i.test(contact) || /^@[A-Za-z0-9_]{3,}$/.test(contact)) {
    telegram = contact;
  } else if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(contact)) {
    email = contact;
  } else if (contact.replace(/\D/g, '').length >= 6) {
    phone = contact;
  } else {
    telegram = contact;
  }

  // Повторную заявку с этого браузера принимаем не раньше, чем через минуту
  try {
    const last = +localStorage.getItem('raptorai_form_ts') || 0;
    if (Date.now() - last < 60000) {
      formFail('Заявка уже отправлена. Если нужно что-то добавить, напишите нам в Телеграм @Raptorairu.');
      return;
    }
  } catch (e) { /* localStorage недоступен */ }
  if (!captchaToken) {
    formFail('Подтвердите, что вы не робот (галочка над кнопкой).');
    return;
  }
  const btn = document.getElementById('form-submit-btn');
  btn.disabled = true;
  const originalBtnText = btn.textContent;
  btn.textContent = 'Отправка...';

  try {
    const response = await fetch(CONTACT_FORM_WEBHOOK_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ name, email, phone, telegram, contact, task, biz: qz.biz || '', goal: qz.goal || '', budget: qz.budget || '', hot: hot, calc_loss: qz.calc_loss || 0, captcha_token: captchaToken, consent: true, consent_version: '2026-11-30', page: location.href + ' | Источник: ' + (window.raSource ? window.raSource().lead_source : ''), lead_source: window.raSource ? window.raSource().lead_source : '', source_detail: window.raSource ? window.raSource() : null, submitted_at: new Date().toISOString() })
    });
    if (!response.ok) throw new Error('Request failed with status ' + response.status);
    try { localStorage.setItem('raptorai_form_ts', String(Date.now())); } catch (e) { /* ignore */ }
    document.getElementById('form-body').style.display = 'none';
    document.getElementById('form-success').style.display = 'block';
    if (typeof ym !== 'undefined') {
      ym(112281876, 'reachGoal', 'form_submit');
      if (hot) ym(112281876, 'reachGoal', 'form_hot');
    }
  } catch (err) {
    formFail('Не удалось отправить заявку. Попробуйте ещё раз или напишите нам в Телеграм @Raptorairu.');
    captchaToken = '';
    try { if (window.smartCaptcha && captchaWidget !== null) window.smartCaptcha.reset(captchaWidget); } catch (e) { /* ignore */ }
    btn.disabled = false;
    btn.textContent = originalBtnText;
  }
}

// SCROLL REVEAL
const reveals = document.querySelectorAll('.reveal');
const observer = new IntersectionObserver((entries) => {
  entries.forEach((e, i) => {
    if (e.isIntersecting) {
      setTimeout(() => e.target.classList.add('visible'), i * 80);
    }
  });
}, { threshold: 0.08 });
reveals.forEach(el => observer.observe(el));

// PARTICLES
const canvas = document.getElementById('particles-canvas');
if (canvas) {
  const ctx = canvas.getContext('2d');
  let W = canvas.width = window.innerWidth;
  let H = canvas.height = window.innerHeight;
  let mouse = { x: W/2, y: H/2 };
  window.addEventListener('resize', () => { W = canvas.width = window.innerWidth; H = canvas.height = window.innerHeight; });
  window.addEventListener('mousemove', e => { mouse.x = e.clientX; mouse.y = e.clientY; });
  class P {
    constructor() { this.reset(); }
    reset() { this.x=Math.random()*W; this.y=Math.random()*H; this.vx=(Math.random()-.5)*.4; this.vy=(Math.random()-.5)*.4; this.r=Math.random()*1.5+.5; this.a=Math.random()*.5+.1; }
    update() {
      this.x+=this.vx; this.y+=this.vy;
      const dx=mouse.x-this.x, dy=mouse.y-this.y, d=Math.sqrt(dx*dx+dy*dy);
      if(d<120){this.x-=dx*.015;this.y-=dy*.015;}
      if(this.x<0||this.x>W||this.y<0||this.y>H)this.reset();
    }
    draw() { ctx.beginPath(); ctx.arc(this.x,this.y,this.r,0,Math.PI*2); ctx.fillStyle=`rgba(0,212,255,${this.a})`; ctx.fill(); }
  }
  const ps = Array.from({length:100},()=>new P());
  const TAU = Math.PI*2, DOT = [.18,.35,.52];
  const animate = () => {
    ctx.clearRect(0,0,W,H);
    const dots = [[],[],[]];
    for (let i=0;i<ps.length;i++){ const p=ps[i]; p.update(); dots[p.a<.27?0:p.a<.44?1:2].push(p); }
    for (let k=0;k<3;k++){ if(!dots[k].length) continue; ctx.beginPath(); for (const p of dots[k]){ ctx.moveTo(p.x+p.r,p.y); ctx.arc(p.x,p.y,p.r,0,TAU); } ctx.fillStyle='rgba(0,212,255,'+DOT[k]+')'; ctx.fill(); }
    const lines = [[],[],[],[]];
    for(let i=0;i<ps.length;i++) for(let j=i+1;j<ps.length;j++){
      const dx=ps[i].x-ps[j].x, dy=ps[i].y-ps[j].y, d2=dx*dx+dy*dy;
      if(d2<10000){ const d=Math.sqrt(d2); lines[Math.min(3,Math.floor((1-d/100)*4))].push(ps[i],ps[j]); }
    }
    ctx.lineWidth=.5;
    for (let b=0;b<4;b++){ const L=lines[b]; if(!L.length) continue; ctx.beginPath(); for(let k=0;k<L.length;k+=2){ ctx.moveTo(L[k].x,L[k].y); ctx.lineTo(L[k+1].x,L[k+1].y); } ctx.strokeStyle='rgba(0,212,255,'+(.12*(b+.5)/4)+')'; ctx.stroke(); }
    requestAnimationFrame(animate);
  };
  animate();
}

// TYPING
const typingEl = document.getElementById('typing-text');
if (false && typingEl) { // отключено: статичный заголовок
  const phrases = ['заявки и продажи','соцсети и контент','отчёты и документы','CRM и 1С'];
  // Первая фраза уже есть в HTML — начинаем с паузы и стирания
  let pi=0, ci=phrases[0].length, del=true;
  const type = () => {
    const phrase = phrases[pi];
    if(!del){ ci++; typingEl.textContent=phrase.slice(0,ci); if(ci===phrase.length){del=true;setTimeout(type,2000);return;} setTimeout(type,60); }
    else { ci--; typingEl.textContent=phrase.slice(0,ci); if(ci===0){del=false;pi=(pi+1)%phrases.length;setTimeout(type,400);return;} setTimeout(type,30); }
  };
  setTimeout(type,2000);
}

// COUNTERS
const counted = {};
const counterObs = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if(e.isIntersecting && !counted[e.target.id]) {
      counted[e.target.id] = true;
      const target = parseInt(e.target.dataset.target);
      const suffix = e.target.dataset.suffix||'';
      const start = performance.now();
      const tick = now => {
        const p = Math.min((now-start)/1800,1);
        const eased = 1-Math.pow(1-p,3);
        e.target.textContent = Math.round(eased*target)+suffix;
        if(p<1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }
  });
},{threshold:0.5});
document.querySelectorAll('.stat-num[data-target]').forEach((el,i)=>{ el.id='counter-'+i; counterObs.observe(el); });

// SEASONAL THEME — Новый год (24 дек — 5 янв)
function buildXmasGarland() {
  const el = document.querySelector('.xmas-garland');
  if (!el) return;
  const width = window.innerWidth;
  const height = 34;
  const midY = 10;
  const amp = 9;
  const wavelength = 84;
  const spacing = 42;
  const colors = ['#E14B4B', '#2ECC71', '#3B9EF5', '#F5C400'];
  const waveY = x => midY + amp * Math.sin((x / wavelength) * Math.PI * 2);

  let wire = `M0 ${waveY(0).toFixed(1)}`;
  for (let x = 6; x <= width; x += 6) wire += ` L${x} ${waveY(x).toFixed(1)}`;

  let bulbs = '';
  let i = 0;
  for (let x = spacing / 2; x <= width; x += spacing, i++) {
    const y = waveY(x);
    const color = colors[i % colors.length];
    const delay = (i % 7) * 0.25;
    bulbs += `<circle class="bulb" cx="${x}" cy="${(y + 5).toFixed(1)}" r="4.5" fill="${color}" filter="url(#bulbGlow)" style="animation-delay:${delay}s"></circle>`;
  }

  el.innerHTML = `<svg viewBox="0 0 ${width} ${height}" preserveAspectRatio="none">
    <defs><filter id="bulbGlow" x="-150%" y="-150%" width="400%" height="400%">
      <feGaussianBlur stdDeviation="2.2" result="blur"></feGaussianBlur>
      <feMerge><feMergeNode in="blur"></feMergeNode><feMergeNode in="SourceGraphic"></feMergeNode></feMerge>
    </filter></defs>
    <path d="${wire}" fill="none" stroke="#2A3542" stroke-width="1.5"></path>
    ${bulbs}
  </svg>`;
}
let garlandResizeTimer;
window.addEventListener('resize', () => {
  if (!document.body.classList.contains('theme-newyear')) return;
  clearTimeout(garlandResizeTimer);
  garlandResizeTimer = setTimeout(buildXmasGarland, 200);
});

function applyNewYearTheme() {
  const body = document.body;
  body.classList.add('theme-newyear');
  buildXmasGarland();

  // Меняем логотип на новогоднюю версию (в шапке и футере)
  document.querySelectorAll('img[src="assets/logo.png"]').forEach(img => {
    img.src = 'assets/logo-newyear.png';
  });
  (document.getElementById('seasonal-style') || {}).textContent = `
    :root {
      --bg: #060C14;
      --bg2: #081018;
      --bg3: #0A1420;
      --cyan: #A8D8FF;
      --cyan-dim: #A8D8FF14;
      --cyan-mid: #A8D8FF44;
      --border: #152030;
      --card: #0A1520;
    }
    .hero::before { background: radial-gradient(circle, #A8D8FF0C 0%, transparent 70%) !important; }
    .hero h1 span { color: #A8D8FF; }
    .section-title span { color: #A8D8FF; }
    .stat-num { color: #A8D8FF; }
    .nav-cta { background: #A8D8FF !important; color: #060C14 !important; }
    .btn-primary { background: #A8D8FF; color: #060C14; }
    .btn-primary:hover { box-shadow: 0 8px 32px #A8D8FF30; }
    .service-card.featured { border-color: #A8D8FF44; }
    .service-card.featured::before { background: linear-gradient(90deg, transparent, #A8D8FF, transparent); }
    .featured-badge { background: #A8D8FF; color: #060C14; }
    .service-icon { background: #A8D8FF14; border-color: #A8D8FF44; }
    .service-icon i { color: #A8D8FF; }
    .why-icon { background: #A8D8FF14; border-color: #A8D8FF44; }
    .why-icon i { color: #A8D8FF; }
    .step-num { border-color: #A8D8FF44; color: #A8D8FF; }
    .stars { color: #A8D8FF; }
    .section-label { color: #A8D8FF; }
    .hero-badge { background: #A8D8FF14; border-color: #A8D8FF44; color: #A8D8FF; }
    .consult-badge { background: #A8D8FF14; border-color: #A8D8FF44; color: #A8D8FF; }
    .form-perk i { color: #A8D8FF; }
    .form-group input:focus, .form-group textarea:focus { border-color: #A8D8FF; box-shadow: 0 0 0 3px #A8D8FF14; }
    .case-tag { background: #A8D8FF14; border-color: #A8D8FF44; color: #A8D8FF; }
    .case-result i { color: #A8D8FF; }
    .nav-links a:hover { color: #A8D8FF; }
    .btn-secondary:hover { border-color: #A8D8FF; color: #A8D8FF; }
    .footer-links a:hover { color: #A8D8FF; }
    .service-card:hover { border-color: #A8D8FF44; }
    .why-card:hover { border-color: #A8D8FF44; }
    .step:hover { border-color: #A8D8FF44; }
    .testimonial-card:hover { border-color: #A8D8FF44; }
    .testimonial-card::before { color: #A8D8FF20; }
  `;

  // Continuous falling snow across the whole site
  const overlay = document.getElementById('seasonal-overlay');
  if (!overlay) return;
  overlay.innerHTML = '';
  const flakes = ['❄', '❅', '❆'];
  const count = window.innerWidth < 768 ? 35 : 60;
  for (let i = 0; i < count; i++) {
    const el = document.createElement('span');
    el.className = 'particle';
    el.textContent = flakes[Math.floor(Math.random() * flakes.length)];
    el.style.left = (Math.random() * 100) + '%';
    el.style.fontSize = (8 + Math.random() * 16) + 'px';
    el.style.color = '#A8D8FF';
    el.style.opacity = (0.15 + Math.random() * 0.35).toFixed(2);
    el.style.animationDuration = (9 + Math.random() * 12) + 's';
    el.style.animationDelay = (-Math.random() * 20) + 's';
    overlay.appendChild(el);
  }
}

// Активна с 24 декабря по 5 января
const now = new Date();
const month = now.getMonth() + 1;
const day = now.getDate();
const isNewYearPeriod = (month === 12 && day >= 24) || (month === 1 && day <= 5);
if (isNewYearPeriod) applyNewYearTheme();



// ===== FUNNEL: calculator + quiz =====
(function(){
  function goal(n){ try{ if(typeof ym!=='undefined') ym(112281876,'reachGoal',n); }catch(e){} }
  var fmt=function(n){ return Math.round(n).toLocaleString('ru-RU'); };
  var $=function(id){ return document.getElementById(id); };
  var calcLoss=0, calcUsed=false;

  // calculator
  var ids=['leads','check','lost','hours','rate'];
  function calc(){
    var v={}; ids.forEach(function(k){
      var el=$('c-'+k); if(!el) return; v[k]=+el.value;
      var p=(el.value-el.min)/(el.max-el.min)*100; el.style.setProperty('--p',p+'%');
    });
    if(!$('c-leads')) return;
    $('o-leads').textContent=fmt(v.leads);
    $('o-check').textContent=fmt(v.check)+' ₽';
    $('o-lost').textContent=v.lost+'%';
    $('o-hours').textContent=v.hours+' ч';
    $('o-rate').textContent=fmt(v.rate)+' ₽';
    var rev=v.leads*v.check*v.lost/100, man=v.hours*4.3*v.rate, total=rev+man;
    calcLoss=Math.round(total/1000)*1000;
    $('r-rev').textContent=fmt(rev); $('r-man').textContent=fmt(man);
    $('r-total').textContent=fmt(total);
    var back=total/2; $('r-back').textContent=fmt(back)+' ₽';
    var days=back>0?Math.ceil(150000/back*30):0;
    $('r-pay').textContent= back<=0?'' : days<=30 ? 'может окупиться меньше чем за месяц' : 'может окупиться примерно за ' + Math.ceil(days/30) + ' мес.';
  }
  ids.forEach(function(k){ var el=$('c-'+k); if(el) el.addEventListener('input',function(){ if(!calcUsed){calcUsed=true; goal('calc_use');} calc(); }); });
  calc();

  // quiz
  var st={biz:'',goal:'',budget:'',hot:false}, step=1, form=$('form-body');
  function show(n){
    step=n;
    var steps=form.querySelectorAll('.quiz-step');
    steps.forEach(function(s){ s.classList.toggle('active', +s.getAttribute('data-step')===n); });
    $('quiz-bar').style.width=(n*25)+'%';
    $('quiz-count').textContent='Шаг '+n+' из 4';
  }
  if(form && $('quiz-bar')){
    show(1);
    var started=false;
    form.addEventListener('click',function(e){
      var b=e.target.closest('button'); if(!b) return;
      if(b.hasAttribute('data-back')){ show(Math.max(1,step-1)); return; }
      var wrap=b.closest('.quiz-opts'); if(!wrap) return;
      if(!started){started=true; goal('quiz_start');}
      wrap.querySelectorAll('button').forEach(function(x){x.classList.remove('sel');});
      b.classList.add('sel');
      var key=wrap.getAttribute('data-key'); st[key]=b.getAttribute('data-v');
      if(key==='budget'){
        st.hot=/50 000 – 150|От 150/.test(st.budget) || (/Нужен расчёт/.test(st.budget) && calcLoss>=300000);
        goal('quiz_budget');
      }
      setTimeout(function(){ show(step+1); },180);
    });
  }
  window.__quiz={ get:function(){ return {biz:st.biz,goal:st.goal,budget:st.budget,hot:st.hot,calc_loss:calcUsed?calcLoss:0}; } };

  window.calcToQuiz=function(){
    goal('calc_cta');
    var q=$('quiz-calc');
    if(q){ q.innerHTML='Ваш расчёт: недополучаете около <b>'+fmt(calcLoss)+' ₽/мес</b>. Передадим его менеджеру.'; q.style.display='block'; }
    var c=$('contact'); if(c) c.scrollIntoView({behavior:'smooth',block:'start'});
  };
})();

/* согласие в чате */
window.addEventListener('load',function(){
  var o=window.passChatGate; if(typeof o!=='function') return;
  window.passChatGate=function(){
    var c=document.getElementById('chat-gate-consent'), e=document.getElementById('chat-gate-error');
    if(c && !c.checked){ if(e){ e.textContent='Поставьте галочку согласия на обработку данных, чтобы начать чат.'; e.style.display='block'; } return; }
    if(e) e.textContent='Пожалуйста, заполните имя и корректный email.';
    return o.apply(this,arguments);
  };
});
