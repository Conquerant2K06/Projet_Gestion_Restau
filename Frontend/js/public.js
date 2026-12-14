/* LA CASE BLEUE — logique du site public (API FastAPI) */
const CART_KEY = 'lacasebleue_cart_v1';
const USER_KEY = 'lacasebleue_user_v1';

let DISHES = [];
let CATS = [];
let currentCat = 'Tous';
let cart = {};
let mode = 'Sur place';

function fmt(n) { return Number(n || 0).toLocaleString('fr-FR'); }

/* ---------------- Initialisation ---------------- */
async function initPublic() {
  try {
    const [dishes, cats] = await Promise.all([
      api.get('/api/dishes?available=true'),
      api.get('/api/categories')
    ]);
    DISHES = dishes;
    CATS = ['Tous', ...cats.map(c => c.name)];
  } catch (e) {
    console.error(e);
    const grid = document.getElementById('menuGrid');
    if (grid) grid.innerHTML = '<div class="p-empty" style="grid-column:1/-1">Impossible de charger la carte. Démarrez le serveur : <code>uvicorn main:app --reload</code> puis ouvrez <b>http://127.0.0.1:8000</b>.</div>';
  }
  loadCart();
  renderHomeDishes();
  renderCats();
  renderMenu();
  renderDates();
  renderPeople();
  renderSlots();
  resShow(1);
  updateAuthUI();     // ← restaure la session utilisateur au chargement
  updateBadge();
  renderCart();
}

/* ---------------- Plats ---------------- */
function dishCard(d) {
  return `<article class="p-dish">
    <div class="p-dish-img"><img src="${d.image_url}" alt="${d.name}" loading="lazy"><span class="p-dish-tag">${d.tag || 'Plat'}</span></div>
    <div class="p-dish-body">
      <h4>${d.name}</h4>
      <p>${d.description || ''}</p>
      <div class="p-dish-foot">
        <span class="p-price">${fmt(d.price)} <small>FCFA</small></span>
        <button class="p-add" onclick="addToCart(${d.id})" aria-label="Ajouter ${d.name}">＋</button>
      </div>
    </div>
  </article>`;
}
function renderDishes(containerId, list) {
  const el = document.getElementById(containerId);
  if (el) el.innerHTML = list.map(dishCard).join('');
}
function renderHomeDishes() {
  let list = DISHES.filter(d => d.tag === 'Signature').slice(0, 3);
  if (list.length < 3) {
    const others = DISHES.filter(d => d.tag !== 'Signature' && !list.find(x => x.id === d.id));
    list = [...list, ...others].slice(0, 3);
  }
  renderDishes('homeDishes', list);
}
function renderCats() {
  const el = document.getElementById('cats');
  if (!el) return;
  el.innerHTML = CATS.map(c => `<button class="p-cat ${c === currentCat ? 'active' : ''}" onclick="setCat('${c}')">${c}</button>`).join('');
}
function setCat(c) { currentCat = c; renderCats(); renderMenu(); }
function renderMenu() {
  const list = currentCat === 'Tous' ? DISHES : DISHES.filter(d => d.category && d.category.name === currentCat);
  renderDishes('menuGrid', list);
}

/* ---------------- Panier ---------------- */
function loadCart() {
  try { cart = JSON.parse(localStorage.getItem(CART_KEY)) || {}; } catch (e) { cart = {}; }
  Object.keys(cart).forEach(id => {
    if (!DISHES.find(d => d.id == id)) delete cart[id];
  });
  saveCart();
}
function saveCart() {
  try { localStorage.setItem(CART_KEY, JSON.stringify(cart)); } catch (e) {}
}
function addToCart(id) {
  cart[id] = (cart[id] || 0) + 1;
  saveCart();
  updateBadge();
  renderCart();
  const d = DISHES.find(x => x.id === id);
  showToast(d.name + ' ajouté au panier');
}
function changeQty(id, delta) {
  if (!cart[id]) return;
  cart[id] += delta;
  if (cart[id] <= 0) delete cart[id];
  saveCart();
  updateBadge();
  renderCart();
}
function removeItem(id) {
  delete cart[id];
  saveCart();
  updateBadge();
  renderCart();
}
function cartTotalQty() { return Object.values(cart).reduce((a, b) => a + b, 0); }
function updateBadge() {
  const q = cartTotalQty();
  const h = document.getElementById('headerCartCount');
  const f = document.getElementById('fabCount');
  if (h) h.textContent = q;
  if (f) f.textContent = q;
}
function renderCart() {
  const listEl = document.getElementById('cartList');
  const emptyEl = document.getElementById('cartEmpty');
  const summary = document.getElementById('cartSummary');
  if (!listEl) return;

  const items = Object.entries(cart).map(([id, q]) => ({ d: DISHES.find(x => x.id == id), qty: q })).filter(x => x.d);

  if (items.length === 0) {
    listEl.style.display = 'none';
    emptyEl.style.display = 'block';
    summary.style.display = 'none';
    return;
  }
  listEl.style.display = 'block';
  emptyEl.style.display = 'none';
  summary.style.display = 'block';

  listEl.innerHTML = items.map(({ d, qty }) => `
    <div class="p-cart-item">
      <div class="thumb"><img src="${d.image_url}" alt=""></div>
      <div>
        <b style="font:600 16px var(--serif);color:var(--navy)">${d.name}</b>
        <div style="font-size:11px;color:var(--muted);margin-top:3px">${d.tag || ''} · ${fmt(d.price)} FCFA</div>
        <div class="qty">
          <button onclick="changeQty(${d.id},-1)">−</button>
          <span>${qty}</span>
          <button onclick="changeQty(${d.id},1)">+</button>
        </div>
      </div>
      <div style="text-align:right">
        <b style="font:700 15px var(--serif);color:var(--teal)">${fmt(d.price * qty)} F</b>
        <div><button class="remove" onclick="removeItem(${d.id})" aria-label="Supprimer">✕</button></div>
      </div>
    </div>`).join('');

  const sub = items.reduce((s, { d, qty }) => s + d.price * qty, 0);
  const frais = mode === 'Livraison' ? 1500 : 0;
  document.getElementById('sumRows').innerHTML = `
    <div class="sum-row"><span>Sous-total</span><span>${fmt(sub)} FCFA</span></div>
    ${frais ? `<div class="sum-row"><span>Frais de livraison</span><span>${fmt(frais)} FCFA</span></div>` : ''}
    <div class="sum-row"><span>Remise</span><span>0 FCFA</span></div>`;
  document.getElementById('sumTotal').textContent = fmt(sub + frais);

  const sel = document.getElementById('ordTable');
  if (sel) sel.style.display = mode === 'Sur place' ? 'block' : 'none';
}

async function loadFreeTables() {
  try {
    const tables = await api.get('/api/tables');
    const free = tables.filter(t => t.status === 'free');
    const sel = document.getElementById('ordTable');
    if (!sel) return;
    const current = sel.value;
    sel.innerHTML = free.length
      ? free.map(t => `<option value="${t.number}">Table ${t.number} · ${t.seats} places</option>`).join('')
      : '<option value="">Aucune table libre</option>';
    if (current && free.some(t => t.number === current)) sel.value = current;
  } catch (e) { /* ignore */ }
}

document.querySelectorAll('#modes button').forEach(b => {
  b.addEventListener('click', () => {
    document.querySelectorAll('#modes button').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    mode = b.dataset.m;
    renderCart();
  });
});

async function placeOrder() {
  if (cartTotalQty() === 0) { showToast('Votre panier est vide'); return; }
  const name = (document.getElementById('ordName').value || '').trim();
  const phone = (document.getElementById('ordPhone').value || '').trim();
  if (!name) { showToast("Merci d'indiquer votre nom"); return; }

  let table = null;
  if (mode === 'Sur place') {
    const sel = document.getElementById('ordTable');
    table = sel && sel.value ? sel.value : null;
    if (!table) { showToast('Choisissez une table libre'); return; }
  }

  const payEl = document.querySelector('input[name="pay"]:checked');
  const payment_method = payEl ? payEl.value : 'Espèces';
  const items = Object.entries(cart).map(([id, qty]) => ({ dish_id: Number(id), qty }));

  try {
    const order = await api.post('/api/orders', {
      mode, table_number: table, customer: name, phone, payment_method, items
    });
    document.getElementById('orderRef').textContent = order.ref;
    document.getElementById('orderModal').classList.add('show');
    cart = {};
    saveCart();
    updateBadge();
    renderCart();
  } catch (e) {
    showToast('Erreur lors de la commande : ' + e.message);
  }
}
function closeOrderModal() {
  document.getElementById('orderModal').classList.remove('show');
  showPage('menu');
}

/* ---------------- Toast ---------------- */
let toastTimer;
function showToast(msg) {
  const t = document.getElementById('toast');
  t.innerHTML = '<span class="tick">✓</span> ' + msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 2600);
}

/* ---------------- Session utilisateur ---------------- */
function getStoredUser() {
  try { return JSON.parse(localStorage.getItem(USER_KEY)); }
  catch (e) { return null; }
}
function saveUser(user) {
  try { localStorage.setItem(USER_KEY, JSON.stringify(user)); } catch (e) {}
  updateAuthUI();
}
function logout() {
  try { localStorage.removeItem(USER_KEY); } catch (e) {}
  updateAuthUI();
  showToast('Vous êtes déconnecté');
  showPage('home');
}
function updateAuthUI() {
  const user = getStoredUser();
  ['navAuth', 'navAuthM'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = user ? 'none' : '';
  });
  ['navLogout', 'navLogoutM'].forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    el.style.display = user ? '' : 'none';
    if (user) {
      const first = (user.name || 'Compte').split(' ')[0];
      el.textContent = '👤 ' + first + ' · Déconnexion';
      el.style.color = 'var(--gold-light)';
    }
  });
}
async function doLogin(e) {
  e.preventDefault();
  const email = (document.getElementById('loginEmail').value || '').trim();
  const password = document.getElementById('loginPassword').value || '';
  try {
    const user = await api.post('/api/auth/login', { email, password });
    saveUser(user);
    showToast('Bonjour ' + user.name.split(' ')[0] + ' 👋');
    showPage('home');
  } catch (err) {
    showToast(err.message || 'E-mail ou mot de passe incorrect');
  }
}
async function doSignup(e) {
  e.preventDefault();
  const name = (document.getElementById('signupName').value || '').trim();
  const email = (document.getElementById('signupEmail').value || '').trim();
  const password = document.getElementById('signupPassword').value || '';
  const password2 = document.getElementById('signupPassword2').value || '';
  if (password !== password2) { showToast('Les mots de passe ne correspondent pas'); return; }
  try {
    const user = await api.post('/api/auth/register', { name, email, password });
    saveUser(user);
    showToast('Bienvenue ' + user.name.split(' ')[0] + ' 🎉');
    showPage('home');
  } catch (err) {
    showToast(err.message || 'Impossible de créer le compte');
  }
}

/* ---------------- Réservation ---------------- */
const WD = ['dim.', 'lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.'];
const MO = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];
let dates = [];
const res = { step: 1, dateIndex: 2, people: 4, service: 'diner', time: '19:30', name: '', phone: '', email: '', notes: '' };
const SLOTS = {
  dejeuner: ['12:00', '12:30', '13:00', '13:30', '14:00', '14:30'],
  diner: ['19:00', '19:30', '20:00', '20:30', '21:00', '21:30', '22:00'],
  custom: ['18:00', '18:30', '19:00', '20:00', '21:00']
};

function buildDates() {
  dates = [];
  const now = new Date();
  for (let i = 0; i < 7; i++) {
    const d = new Date(now);
    d.setDate(now.getDate() + i);
    dates.push({ date: d, wd: WD[d.getDay()], day: d.getDate(), mon: MO[d.getMonth()] });
  }
}
function renderDates() {
  if (!dates.length) buildDates();
  const el = document.getElementById('dateList');
  if (!el) return;
  el.innerHTML = dates.map((d, i) => `
    <div class="p-date ${i === res.dateIndex ? 'active' : ''}" onclick="selectDate(${i})">
      <small>${d.wd}</small><b>${d.day}</b><span>${d.mon}</span>
    </div>`).join('');
}
function selectDate(i) { res.dateIndex = i; renderDates(); }

function renderPeople() {
  const el = document.getElementById('peopleList');
  if (!el) return;
  el.innerHTML = Array.from({ length: 8 }, (_, i) => i + 1).map(n => `
    <button class="${n === res.people ? 'active' : ''}" onclick="selectPeople(${n})">${n}</button>`).join('');
  const lbl = document.getElementById('peopleLabel');
  if (lbl) lbl.textContent = res.people + (res.people > 1 ? ' personnes' : ' personne');
}
function selectPeople(n) { res.people = n; renderPeople(); }

function renderSlots() {
  const el = document.getElementById('slotList');
  if (!el) return;
  const slots = SLOTS[res.service] || SLOTS.diner;
  if (!slots.includes(res.time)) res.time = slots[0];
  el.innerHTML = slots.map(t => `
    <button class="p-slot ${t === res.time ? 'active' : ''}" onclick="selectSlot('${t}')">${t}</button>`).join('');
}
function selectSlot(t) { res.time = t; renderSlots(); }

document.querySelectorAll('#serviceList button').forEach(b => {
  b.addEventListener('click', () => {
    document.querySelectorAll('#serviceList button').forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    res.service = b.dataset.s;
    res.time = SLOTS[res.service][0];
    renderSlots();
  });
});

function resShow(step) {
  res.step = step;
  ['resStep1', 'resStep2', 'resStep3', 'resSuccess'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.style.display = 'none';
  });
  if (step === 1) document.getElementById('resStep1').style.display = 'block';
  if (step === 2) {
    document.getElementById('resStep2').style.display = 'block';
    document.getElementById('resName').value = res.name;
    document.getElementById('resPhone').value = res.phone;
    document.getElementById('resEmail').value = res.email;
    document.getElementById('resNotes').value = res.notes;
  }
  if (step === 3) {
    document.getElementById('resStep3').style.display = 'block';
    renderResSummary();
  }
  if (step === 4) document.getElementById('resSuccess').style.display = 'block';
  const st = [document.getElementById('st1'), document.getElementById('st2'), document.getElementById('st3')];
  st.forEach((el, i) => {
    const n = i + 1;
    el.className = 'p-step' + (step > n ? ' done' : (step === n ? ' active' : ''));
    if (step === 4) el.className = 'p-step done';
  });
}
function resNext() {
  if (res.step === 1) { resShow(2); return; }
  if (res.step === 2) {
    res.name = document.getElementById('resName').value.trim();
    res.phone = document.getElementById('resPhone').value.trim();
    res.email = document.getElementById('resEmail').value.trim();
    res.notes = document.getElementById('resNotes').value.trim();
    if (!res.name || !res.phone) { showToast("Merci d'indiquer votre nom et téléphone"); return; }
    resShow(3);
  }
}
function resPrev() { if (res.step > 1) resShow(res.step - 1); }
function serviceLabel(s) {
  return s === 'dejeuner' ? 'Déjeuner (12h – 15h)'
    : s === 'diner' ? 'Dîner (19h – 22h30)'
    : 'Service personnalisé';
}
function ymd(d) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}
function renderResSummary() {
  const d = dates[res.dateIndex];
  const dateStr = d.date.toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  document.getElementById('resSummary').innerHTML = `
    <h3>Vérifiez votre réservation</h3>
    <div class="p-res-row"><span>Date</span><b style="text-transform:capitalize">${dateStr}</b></div>
    <div class="p-res-row"><span>Heure d'arrivée</span><b>${res.time}</b></div>
    <div class="p-res-row"><span>Nombre de personnes</span><b>${res.people} ${res.people > 1 ? 'personnes' : 'personne'}</b></div>
    <div class="p-res-row"><span>Service</span><b>${serviceLabel(res.service)}</b></div>
    <div class="p-res-row"><span>Nom</span><b>${res.name}</b></div>
    <div class="p-res-row"><span>Téléphone</span><b>${res.phone}</b></div>
    ${res.email ? `<div class="p-res-row"><span>E-mail</span><b>${res.email}</b></div>` : ''}
    ${res.notes ? `<div class="p-res-row"><span>Demande</span><b>${res.notes}</b></div>` : ''}`;
}
async function confirmRes() {
  const d = dates[res.dateIndex];
  try {
    const r = await api.post('/api/reservations', {
      date: ymd(d.date), time: res.time, people: res.people, service: res.service,
      name: res.name, phone: res.phone, email: res.email, notes: res.notes
    });
    document.getElementById('resSuccessName').textContent = res.name;
    document.getElementById('resRef').textContent = r.ref;
    resShow(4);
    showToast('Votre table est réservée ✓');
  } catch (e) {
    showToast('Erreur lors de la réservation : ' + e.message);
  }
}

/* ---------------- Auth : onglets ---------------- */
function authTab(t) {
  document.getElementById('tabLogin').classList.toggle('active', t === 'login');
  document.getElementById('tabSignup').classList.toggle('active', t === 'signup');
  document.getElementById('loginForm').style.display = t === 'login' ? 'block' : 'none';
  document.getElementById('signupForm').style.display = t === 'signup' ? 'block' : 'none';
}

/* ---------------- Navigation ---------------- */
function showPage(id) {
  // Si déjà connecté et tentative d'aller sur la page auth → redirection accueil
  if (id === 'auth' && getStoredUser()) {
    showToast('Vous êtes déjà connecté');
    id = 'home';
  }
  document.querySelectorAll('.p-page').forEach(p => p.classList.remove('active'));
  const el = document.getElementById('p-' + id);
  if (el) el.classList.add('active');
  document.querySelectorAll('.p-nav a').forEach(a => a.classList.toggle('active', a.dataset.p === id));
  const mn = document.getElementById('mobileNav');
  if (mn) mn.classList.remove('open');
  if (id === 'menu') { renderCats(); renderMenu(); }
  if (id === 'cart') { renderCart(); loadFreeTables(); }
  if (id === 'reservation') { if (res.step === 4) res.step = 1; resShow(res.step); }
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function toggleMobileNav() {
  const mn = document.getElementById('mobileNav');
  if (mn) mn.classList.toggle('open');
}

document.addEventListener('DOMContentLoaded', initPublic);