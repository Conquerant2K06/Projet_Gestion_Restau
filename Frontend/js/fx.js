/* ============================================================
   COPA DEL MARE — Effets & interactions (à charger APRÈS app.js)
   N'altère pas la logique API : il s'ajoute par-dessus.
   ============================================================ */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- Thème clair / sombre ---- */
  root.dataset.theme = localStorage.getItem('copa_theme') ||
    (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  const themeBtn = document.createElement('button');
  themeBtn.className = 'theme-btn';
  themeBtn.setAttribute('aria-label', 'Changer de thème');
  const paintTheme = () => themeBtn.textContent = root.dataset.theme === 'dark' ? '☀️' : '🌙';
  paintTheme();
  themeBtn.onclick = () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    localStorage.setItem('copa_theme', root.dataset.theme);
    paintTheme();
  };
  $('.top-actions').prepend(themeBtn);

  /* ---- Progression de scroll, header compact, retour en haut ---- */
  const bar = Object.assign(document.createElement('div'), { className: 'progress' });
  const up = Object.assign(document.createElement('button'), { className: 'to-top', textContent: '↑' });
  up.setAttribute('aria-label', 'Retour en haut');
  up.onclick = () => scrollTo({ top: 0, behavior: 'smooth' });
  document.body.prepend(bar); document.body.append(up);
  addEventListener('scroll', () => {
    const h = root, p = h.scrollTop / ((h.scrollHeight - h.clientHeight) || 1);
    bar.style.transform = `scaleX(${p})`;
    $('.topbar').classList.toggle('slim', h.scrollTop > 40);
    up.classList.toggle('on', h.scrollTop > 500);
  }, { passive: true });

  /* ---- Hero : photo, vagues, halo qui suit la souris ---- */
  const hero = $('.hero');
  const wave = c => `<svg class="wave ${c}" viewBox="0 0 2880 80" preserveAspectRatio="none" aria-hidden="true"><path fill="currentColor" d="M0 40C180 80 540 0 720 40S1260 80 1440 40C1620 80 1980 0 2160 40S2700 80 2880 40V80H0Z"/></svg>`;
  hero.insertAdjacentHTML('beforeend',
    `<img class="hero-photo" alt="Pizza au feu de bois" src="https://images.unsplash.com/photo-1590947132387-155cc02f3212?auto=format&fit=crop&w=700&q=80">${wave('b')}${wave('')}`);
  hero.addEventListener('pointermove', e => {
    const r = hero.getBoundingClientRect();
    hero.style.setProperty('--mx', e.clientX - r.left + 'px');
    hero.style.setProperty('--my', e.clientY - r.top + 'px');
  });

  /* ---- Squelettes de chargement (remplacés par app.js dès que l'API répond) ---- */
  const sk = n => Array.from({ length: n }, () =>
    '<div class="prod sk"><div class="prod-img"></div><div class="prod-body"><i></i><i></i><i class="s"></i></div></div>').join('');
  $('#signatureGrid').innerHTML = sk(3);
  $('#menuGrid').innerHTML = sk(8);

  /* ---- Apparition au scroll (décalée) ---- */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('in');
    e.target.addEventListener('transitionend', () => e.target.classList.add('done'), { once: true });
    io.unobserve(e.target);
  }), { threshold: .08 });
  const prep = scope => $$('.prod:not(.sk),.stat-card,.ticket,.cart-item', scope).forEach((el, i) => {
    if (el.dataset.fx) return;
    el.dataset.fx = 1; el.style.setProperty('--i', i % 10);
    el.classList.add('rv'); io.observe(el);
  });

  /* ---- Recherche instantanée dans le menu ---- */
  const search = document.createElement('div');
  search.className = 'search';
  search.innerHTML = '<span>🔎</span><input id="menuSearch" placeholder="Rechercher un plat, une pizza, un poisson…  ( / )" autocomplete="off"><em id="menuCount"></em>';
  $('#categoryFilters').before(search);
  const empty = Object.assign(document.createElement('p'), { className: 'muted empty', hidden: true,
    textContent: 'Aucun plat ne correspond. Essayez un autre mot ou une autre catégorie.' });
  $('#menuGrid').after(empty);
  const applyFilter = () => {
    const q = $('#menuSearch').value.trim().toLowerCase();
    let n = 0;
    $$('#menuGrid .prod:not(.sk)').forEach(p => { const ok = !q || p.textContent.toLowerCase().includes(q); p.hidden = !ok; if (ok) n++; });
    empty.hidden = n > 0 || !!$('#menuGrid .sk');
    $('#menuCount').textContent = q ? `${n} résultat${n > 1 ? 's' : ''}` : '';
  };
  $('#menuSearch').addEventListener('input', applyFilter);
  addEventListener('keydown', e => {
    if (e.key !== '/' || /INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) return;
    e.preventDefault(); showPage('menu'); $('#menuSearch').focus();
  });

  /* ---- Observe les grilles que app.js re-remplit ---- */
  ['signatureGrid', 'menuGrid', 'tablesGrid', 'kitchenGrid', 'adminMenuGrid', 'cartItems'].forEach(id => {
    const el = document.getElementById(id);
    new MutationObserver(() => { prep(el); if (id === 'menuGrid') applyFilter(); }).observe(el, { childList: true });
  });
  $$('.stat-card').forEach(c => { c.dataset.fx = ''; });

  /* ---- Inclinaison 3D des cartes produit ---- */
  if (!reduce && matchMedia('(hover:hover)').matches) {
    let cur;
    document.addEventListener('pointermove', e => {
      const c = e.target.closest('.prod:not(.sk)');
      if (cur && cur !== c) cur.style.transform = '';
      cur = c; if (!c) return;
      const r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      c.style.transform = `perspective(800px) rotateY(${x * 8}deg) rotateX(${-y * 8}deg) translateY(-6px)`;
    });
  }

  /* ---- Ripple sur les boutons ---- */
  document.addEventListener('click', e => {
    const b = e.target.closest('.btn'); if (!b) return;
    const r = b.getBoundingClientRect(), d = Math.max(r.width, r.height);
    const s = Object.assign(document.createElement('span'), { className: 'rip' });
    s.style.cssText = `width:${d}px;height:${d}px;left:${e.clientX - r.left - d / 2}px;top:${e.clientY - r.top - d / 2}px`;
    b.append(s); setTimeout(() => s.remove(), 650);
  });

  /* ---- Le plat « vole » vers le panier ---- */
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-add-id],#btnAddToCart');
    if (!b || reduce || typeof state === 'undefined' || !state.user) return;
    const src = (b.closest('.prod') || b.closest('.card') || b).querySelector('img,.prod-img') || b;
    const r = src.getBoundingClientRect(), t = $('#cartCount').getBoundingClientRect();
    const f = Object.assign(document.createElement('div'), { className: 'fly',
      innerHTML: src.tagName === 'IMG' ? `<img src="${src.src}" alt="">` : '🍽️' });
    f.style.left = r.left + r.width / 2 - 32 + 'px'; f.style.top = r.top + r.height / 2 - 32 + 'px';
    document.body.append(f);
    const dx = t.left + t.width / 2 - (r.left + r.width / 2), dy = t.top + t.height / 2 - (r.top + r.height / 2);
    f.animate([{ transform: 'scale(1)', opacity: 1 }, { transform: `translate(${dx}px,${dy}px) scale(.15)`, opacity: .3 }],
      { duration: 750, easing: 'cubic-bezier(.5,-.3,.8,.4)' }).onfinish = () => f.remove();
  });
  new MutationObserver(() => {
    const c = $('#cartCount'); c.classList.remove('bump'); void c.offsetWidth; c.classList.add('bump');
  }).observe($('#cartCount'), { childList: true });

  /* ---- Compteurs animés du tableau de bord ---- */
  ['statCA', 'statOrders', 'statAvg'].forEach(id => {
    const el = document.getElementById(id); let busy = false;
    new MutationObserver(() => {
      if (busy || reduce) return;
      const txt = el.textContent, to = parseInt(txt.replace(/\D/g, ''), 10) || 0, money = /F\s*$/.test(txt);
      busy = true; const t0 = performance.now();
      const step = t => {
        const k = Math.min(1, (t - t0) / 900), v = Math.round(to * (1 - Math.pow(1 - k, 3)));
        el.textContent = money ? formatPrice(v) : v;
        if (k < 1) requestAnimationFrame(step); else setTimeout(() => busy = false);
      };
      requestAnimationFrame(step);
    }).observe(el, { childList: true });
  });

  /* ---- Toast : erreur en rouge + confettis à la validation ---- */
  const toastEl = $('#toast');
  new MutationObserver(() => {
    const t = toastEl.textContent;
    toastEl.classList.toggle('err', /erreur|incorrect|refus|introuvable/i.test(t));
    if (/validée/i.test(t) && !reduce) {
      '🍕🐟🍋🌿✨🍝🥂'.match(/./gu).concat('🍕🐟🍋🌿✨🍝🥂'.match(/./gu), '🍕🐟✨🍋'.match(/./gu)).forEach((emo, i) => {
        const c = Object.assign(document.createElement('span'), { className: 'conf', textContent: emo });
        c.style.left = Math.random() * 100 + 'vw'; document.body.append(c);
        c.animate([{ transform: 'translateY(0) rotate(0)', opacity: 1 },
          { transform: `translateY(${innerHeight + 60}px) rotate(${Math.random() * 720 - 360}deg)`, opacity: .7 }],
          { duration: 1800 + Math.random() * 1400, delay: i * 40, easing: 'ease-in' }).onfinish = () => c.remove();
      });
    }
  }).observe(toastEl, { childList: true, characterData: true, subtree: true });

  /* ---- Choix exclusifs (mode de réception, paiement) ---- */
  document.addEventListener('click', e => {
    const b = e.target.closest('#checkout .filters button'); if (!b) return;
    $$('button', b.parentElement).forEach(x => x.classList.toggle('on', x === b));
  });
})();