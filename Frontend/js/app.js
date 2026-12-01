/* ============================================================
   COPA DEL MARE — Logique applicative (Connectée à l'API)
   ============================================================ */

const API_URL = "http://127.0.0.1:8000/api";

/* ---------- STATE ---------- */
const state = {
  cart: JSON.parse(localStorage.getItem('copa_cart') || '[]'),
  currentProduct: null,
  currentQty: 1,
  currentCategory: 'Tout',
  user: JSON.parse(localStorage.getItem('copa_user') || 'null'),
  products: [],
  tables: []
};

const saveCart = () => localStorage.setItem('copa_cart', JSON.stringify(state.cart));
const saveUser = () => localStorage.setItem('copa_user', JSON.stringify(state.user));

/* ---------- ROUTING & SÉCURITÉ ---------- */
function showPage(id) {
  const adminPages = ['salle', 'commande', 'cuisine', 'caisse', 'stock', 'dash', 'adds'];
  if (adminPages.includes(id)) {
    if (!state.user || state.user.role !== 'admin') {
      document.querySelectorAll('.view').forEach(v => v.classList.remove('on'));
      document.getElementById('admin-login').classList.add('on');
      return;
    }
  }

  document.querySelectorAll('.view').forEach(v => v.classList.remove('on'));
  const el = document.getElementById(id);
  if (el) el.classList.add('on');
  document.querySelectorAll('.subnav button').forEach(b =>
    b.classList.toggle('on', b.dataset.page === id)
  );
  
  if (id === 'cuisine') fetchKitchenOrders();
  if (id === 'dash') fetchDashboardStats();

  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function setMode(mode) {
  if (mode === 'admin' && (!state.user || state.user.role !== 'admin')) {
    document.body.className = 'mode-admin';
    document.querySelectorAll('.mode-switch button').forEach(b =>
      b.classList.toggle('on', b.dataset.mode === mode)
    );
    showPage('admin-login');
    return;
  }

  document.body.className = 'mode-' + mode;
  document.querySelectorAll('.mode-switch button').forEach(b =>
    b.classList.toggle('on', b.dataset.mode === mode)
  );
  
  showPage(mode === 'public' ? 'accueil' : 'salle');
}

document.addEventListener('click', e => {
  const target = e.target.closest('[data-page]');
  if (target) {
    e.preventDefault();
    showPage(target.dataset.page);
  }
});

/* ---------- CHARGEMENT DES DONNÉES (API) ---------- */
async function fetchInitialData() {
  try {
    const resProd = await fetch(`${API_URL}/products`);
    state.products = await resProd.json();
    
    const resTables = await fetch(`${API_URL}/tables`);
    state.tables = await resTables.json();

    renderSignature();
    renderMenu('Tout');
    renderAdminMenu();
    renderTables();
  } catch (error) {
    console.error("Erreur API:", error);
    toast("Erreur de connexion au serveur backend.");
  }
}

/* ---------- SUIVI DE COMMANDE (CLIENT) ---------- */
async function trackOrder() {
  const orderId = document.getElementById('trackOrderId').value;
  if (!orderId) { toast("Veuillez entrer un numéro."); return; }

  try {
    const res = await fetch(`${API_URL}/orders/${orderId}`);
    if (!res.ok) {
      toast("Commande introuvable.");
      document.getElementById('trackingResult').style.display = 'none';
      return;
    }
    
    const order = await res.json();
    document.getElementById('trackingResult').style.display = 'block';
    
    document.getElementById('trackIdDisplay').textContent = order.id;
    document.getElementById('trackStatusDisplay').textContent = order.status.replace('_', ' ');
    document.getElementById('trackDetails').textContent = `Total : ${formatPrice(order.total)} · ${order.items.length} article(s)`;

    const steps = ['step-1', 'step-2', 'step-3', 'step-4'];
    steps.forEach(s => {
      document.getElementById(s).className = 'tl-step';
    });

    const status = order.status;
    if (status === 'OUVERTE') {
      document.getElementById('step-1').classList.add('active');
    } 
    else if (status === 'EN_PREPARATION') {
      document.getElementById('step-1').classList.add('done');
      document.getElementById('step-2').classList.add('active');
    } 
    else if (status === 'PRETE') {
      document.getElementById('step-1').classList.add('done');
      document.getElementById('step-2').classList.add('done');
      document.getElementById('step-3').classList.add('active');
    } 
    else if (status === 'TERMINEE') {
      document.getElementById('step-1').classList.add('done');
      document.getElementById('step-2').classList.add('done');
      document.getElementById('step-3').classList.add('done');
      document.getElementById('step-4').classList.add('active');
    }

  } catch (error) {
    console.error(error);
    toast("Erreur de connexion.");
  }
}

/* ---------- KDS (CUISINE EN TEMPS RÉEL) ---------- */
async function fetchKitchenOrders() {
  const grid = document.getElementById('kitchenGrid');
  if (!grid) return;

  try {
    const res = await fetch(`${API_URL}/orders`);
    const orders = await res.json();
    const activeOrders = orders.filter(o => o.status !== 'TERMINEE');

    if (activeOrders.length === 0) {
      grid.innerHTML = '<p class="muted" style="padding:20px">Aucune commande en cours. Le calme avant la tempête ! ☕</p>';
      return;
    }

    grid.innerHTML = activeOrders.map(o => {
      let borderColor = 'var(--or)'; 
      let btnHtml = `<button class="btn sm" style="margin-top:12px; width:100%" onclick="updateOrderStatus(${o.id}, 'EN_PREPARATION')">▶ Démarrer</button>`;
      
      if (o.status === 'EN_PREPARATION') {
        borderColor = 'var(--bleu)';
        btnHtml = `<button class="btn vert sm" style="margin-top:12px; width:100%" onclick="updateOrderStatus(${o.id}, 'PRETE')">✓ Marquer Prêt</button>`;
      } else if (o.status === 'PRETE') {
        borderColor = 'var(--vert)';
        btnHtml = `<button class="btn or sm" style="margin-top:12px; width:100%; color:#000" onclick="updateOrderStatus(${o.id}, 'TERMINEE')">Servi / Terminer</button>`;
      }

      const itemsHtml = o.items.map(i => 
        `<div style="display:flex; justify-content:space-between; border-bottom:1px dashed #eee; padding:6px 0;">
           <span><b>${i.quantity}x</b> ${i.product_name}</span>
           ${i.note ? `<span style="font-size:11px; color:red;">(${i.note})</span>` : ''}
         </div>`
      ).join('');

      return `
        <div class="ticket" style="border-left-color:${borderColor}; display:flex; flex-direction:column;">
          <b>Commande #${o.id}</b>
          <small style="margin-bottom:10px; display:block;">Statut : ${o.status}</small>
          <div style="flex:1;">${itemsHtml}</div>
          ${btnHtml}
        </div>
      `;
    }).join('');
  } catch (error) {
    console.error("Erreur KDS:", error);
    grid.innerHTML = '<p class="muted">Erreur de chargement des commandes.</p>';
  }
}

async function updateOrderStatus(orderId, newStatus) {
  try {
    const res = await fetch(`${API_URL}/orders/${orderId}/status?status=${newStatus}`, {
      method: 'PATCH'
    });
    if (res.ok) {
      toast(`Commande #${orderId} mise à jour`);
      fetchKitchenOrders();
    }
  } catch (error) {
    console.error(error);
    toast("Erreur de connexion.");
  }
}

/* ---------- DASHBOARD (STATISTIQUES) ---------- */
async function fetchDashboardStats() {
  try {
    const res = await fetch(`${API_URL}/stats`);
    const stats = await res.json();
    document.getElementById('statCA').textContent = formatPrice(stats.total_revenue);
    document.getElementById('statOrders').textContent = stats.total_orders;
    document.getElementById('statAvg').textContent = formatPrice(stats.avg_ticket);
  } catch (error) {
    console.error("Erreur stats:", error);
  }
}

/* ---------- PRODUITS ---------- */
function productCard(p) {
  // 🛡️ SÉCURITÉ : Empêche le plantage si l'image ou la description est vide
  const mediaHtml = p.image_url 
    ? `<img src="${p.image_url}" alt="${p.name}">` 
    : (p.emoji || '🍽️');
    
  const safeDesc = p.desc ? `${p.desc.substring(0, 40)}…` : 'Délicieux plat préparé avec soin.';

  return `
    <div class="prod" data-product-id="${p.id}">
      <div class="prod-img">${mediaHtml}</div>
      <div class="prod-body">
        <h3>${p.name}</h3>
        <p>${safeDesc}</p>
        <div class="prod-foot">
          <span class="price">${formatPrice(p.price)}</span>
          <button class="btn sm" data-add-id="${p.id}">Ajouter</button>
        </div>
      </div>
    </div>`;
}

function renderMenu(category = 'Tout') {
  state.currentCategory = category;
  const list = category === 'Tout' ? state.products : state.products.filter(p => p.category === category);
  document.getElementById('menuGrid').innerHTML = list.map(p => productCard(p)).join('');
  document.querySelectorAll('#categoryFilters button').forEach(b =>
    b.classList.toggle('on', b.dataset.cat === category)
  );
}

function renderSignature() {
  document.getElementById('signatureGrid').innerHTML = state.products.slice(0, 3).map(p => productCard(p)).join('');
}

function renderAdminMenu() {
  document.getElementById('adminMenuGrid').innerHTML = state.products.map(p => `
    <div class="card" style="padding:12px;cursor:pointer" data-add-id="${p.id}">
      <b>${p.name}</b><br>
      <span style="font-size:11px;color:var(--gris)">${p.category} · ${formatPrice(p.price)}</span>
    </div>`).join('');
}

function renderFilters() {
  const categories = ['Tout', 'Entrées', 'Poissons', 'Viandes', 'Pâtes', 'Pizzas', 'Desserts', 'Cocktails', 'Vins'];
  document.getElementById('categoryFilters').innerHTML = categories.map(c =>
    `<button data-cat="${c}" ${c === 'Tout' ? 'class="on"' : ''}>${c}</button>`
  ).join('');
}

/* ---------- DÉTAIL PRODUIT ---------- */
function showProduct(id) {
  const p = state.products.find(x => x.id === id);
  if (!p) return;
  state.currentProduct = p;
  state.currentQty = 1;
  
  const pImg = document.getElementById('pImg');
  if (p.image_url) {
    pImg.innerHTML = `<img src="${p.image_url}" alt="${p.name}" style="width:100%; height:100%; object-fit:cover;">`;
  } else {
    pImg.innerHTML = (p.emoji || '🍽️');
  }

  document.getElementById('pName').textContent = p.name;
  document.getElementById('pPrice').textContent = formatPrice(p.price);
  document.getElementById('pCat').textContent = p.category;
  document.getElementById('pDesc').textContent = p.desc || 'Délicieux plat préparé avec soin.';
  document.getElementById('pQty').textContent = '1';
  document.getElementById('pNote').value = '';
  updateProductTotal();
  showPage('produit');
}

function updateProductTotal() {
  if (!state.currentProduct) return;
  document.getElementById('pTotal').textContent = formatPrice(state.currentProduct.price * state.currentQty);
}

/* ---------- PANIER ---------- */
function addToCart(productId, qty = 1, note = '', cook = '') {
  if (!state.user) {
    toast("Veuillez vous connecter pour ajouter au panier.");
    showPage('connexion');
    return false;
  }

  const p = state.products.find(x => x.id === productId);
  if (!p) return false;
  
  const key = `${productId}|${cook}|${note}`;
  const existing = state.cart.find(i => i.key === key);
  if (existing) {
    existing.qty += qty;
  } else {
    state.cart.push({ key, id: p.id, name: p.name, emoji: p.emoji, image_url: p.image_url, price: p.price, qty, note, cook });
  }
  saveCart();
  updateCartUI();
  toast(`${p.name} ajouté au panier ✓`);
  return true;
}

function removeFromCart(key) {
  state.cart = state.cart.filter(i => i.key !== key);
  saveCart(); updateCartUI();
}

function changeQty(key, delta) {
  const item = state.cart.find(i => i.key === key);
  if (!item) return;
  item.qty += delta;
  if (item.qty <= 0) removeFromCart(key);
  else { saveCart(); updateCartUI(); }
}

function cartSubtotal() { return state.cart.reduce((s, i) => s + i.price * i.qty, 0); }
function cartDiscount() { return state.user ? 500 : 0; }
function cartTotal() { const sub = cartSubtotal(); return sub === 0 ? 0 : sub + 1500 - cartDiscount(); }

function updateCartUI() {
  const count = state.cart.reduce((s, i) => s + i.qty, 0);
  document.getElementById('cartCount').textContent = count;

  const list = document.getElementById('cartItems');
  if (state.cart.length === 0) {
    list.innerHTML = `<p class="muted" style="text-align:center;padding:20px">Votre panier est vide.<br><a href="#" data-page="menu">Découvrir le menu →</a></p>`;
  } else {
    list.innerHTML = state.cart.map(i => {
      const imgHtml = i.image_url ? `<img src="${i.image_url}" alt="${i.name}" style="width:100%; height:100%; object-fit:cover; border-radius:9px;">` : (i.emoji || '🍽️');
      return `
      <div class="cart-item">
        <div class="cart-item-img">${imgHtml}</div>
        <div class="cart-item-info">
          <h4>${i.name}</h4>
          <small>${[i.cook, i.note].filter(Boolean).join(' · ') || '—'}</small>
          <div class="qty">
            <button data-qty-key="${i.key}" data-delta="-1">−</button><span>${i.qty}</span><button data-qty-key="${i.key}" data-delta="1">+</button>
          </div>
        </div>
        <div class="cart-item-price">${formatPrice(i.price * i.qty)}</div>
      </div>`;
    }).join('');
  }

  const sub = cartSubtotal();
  document.getElementById('cartSubtotal').textContent = formatPrice(sub);
  document.getElementById('cartDelivery').textContent = sub > 0 ? formatPrice(1500) : '0 F';
  document.getElementById('cartDiscount').textContent = '−' + formatPrice(cartDiscount());
  document.getElementById('cartTotal').textContent = formatPrice(cartTotal());

  const coSub = document.getElementById('coSubtotal');
  if (coSub) {
    coSub.textContent = formatPrice(sub);
    document.getElementById('coTotal').textContent = formatPrice(cartTotal());
  }

  const adminList = document.getElementById('adminCartItems');
  if (adminList) {
    adminList.innerHTML = state.cart.length ? state.cart.map(i => `
        <div class="totals-row" style="padding:10px 0;border-bottom:1px dashed #ddd">
          <span>${i.name} ×${i.qty}</span><span>${formatPrice(i.price * i.qty)}</span>
        </div>`).join('') : '<p class="muted" style="padding:10px 0">Panier vide</p>';
    document.getElementById('adminCartTotal').textContent = formatPrice(cartSubtotal());
  }
}

/* ---------- TOAST ---------- */
let toastTimer;
function toast(msg) {
  const t = document.getElementById('toast');
  t.textContent = msg;
  t.classList.add('on');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('on'), 2600);
}

/* ---------- AUTH ---------- */
function updateAuthUI() {
  const btn = document.getElementById('btnAuth');
  if (state.user) {
    btn.textContent = '👤 ' + state.user.prenom;
    btn.dataset.page = 'compte';
    const profileName = document.getElementById('profileName');
    const profileEmail = document.getElementById('profileEmail');
    if (profileName) profileName.textContent = `${state.user.prenom} ${state.user.nom}`;
    if (profileEmail) profileEmail.textContent = state.user.email;
  } else {
    btn.textContent = 'Connexion';
    btn.dataset.page = 'connexion';
  }
}

/* ---------- TABLES ---------- */
function renderTables() {
  document.getElementById('tablesGrid').innerHTML = state.tables.map(t => `
    <div class="stat-card">
      <div class="t">${t.num} · ${t.zone} · ${t.couverts} couverts</div>
      <div class="big">${t.info}</div>
      <span class="tag ${t.status}">${t.status === 'libre' ? 'Libre' : t.status === 'occ' ? 'Occupée' : 'Réservée'}</span>
    </div>`).join('');
}

/* ---------- ÉCOUTEURS GLOBAUX ---------- */
document.addEventListener('click', e => {
  const prodCard = e.target.closest('[data-product-id]');
  if (prodCard) { showProduct(+prodCard.dataset.productId); return; }
  const addBtn = e.target.closest('[data-add-id]');
  if (addBtn) { e.stopPropagation(); addToCart(+addBtn.dataset.addId, 1); return; }
  const catBtn = e.target.closest('#categoryFilters button');
  if (catBtn) { renderMenu(catBtn.dataset.cat); return; }
  const qtyBtn = e.target.closest('[data-qty-key]');
  if (qtyBtn) { changeQty(qtyBtn.dataset.qtyKey, +qtyBtn.dataset.delta); return; }
});

/* ---------- INITIALISATION ---------- */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.mode-switch button').forEach(b => {
    b.addEventListener('click', () => setMode(b.dataset.mode));
  });
  document.querySelector('.logo').addEventListener('click', () => setMode('public'));

  renderFilters();
  updateCartUI();
  updateAuthUI();
  fetchInitialData();

  const btnTrackOrder = document.getElementById('btnTrackOrder');
  if (btnTrackOrder) {
    btnTrackOrder.addEventListener('click', trackOrder);
  }

  const secretAdminLink = document.getElementById('secretAdminLink');
  if (secretAdminLink) {
    secretAdminLink.addEventListener('click', (e) => {
      e.preventDefault(); setMode('admin'); 
    });
  }

  document.getElementById('qMinus').addEventListener('click', () => {
    if (state.currentQty > 1) {
      state.currentQty--;
      document.getElementById('pQty').textContent = state.currentQty;
      updateProductTotal();
    }
  });
  document.getElementById('qPlus').addEventListener('click', () => {
    state.currentQty++;
    document.getElementById('pQty').textContent = state.currentQty;
    updateProductTotal();
  });
  
  document.getElementById('btnAddToCart').addEventListener('click', () => {
    const success = addToCart(state.currentProduct.id, state.currentQty, document.getElementById('pNote').value.trim(), document.getElementById('pCook').value);
    if (success) showPage('panier'); 
  });

  document.getElementById('btnConfirmOrder').addEventListener('click', async () => {
    if (!state.user) { toast("Veuillez vous connecter."); showPage('connexion'); return; }
    if (state.cart.length === 0) { toast('Votre panier est vide !'); return; }
    
    const orderData = { items: state.cart.map(item => ({ product_id: item.id, quantity: item.qty, note: item.note || "" })) };
    
    try {
      const response = await fetch(`${API_URL}/orders`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(orderData)
      });
      if (response.ok) {
        const result = await response.json();
        toast(`Commande n°${result.id} validée !`);
        state.cart = []; saveCart(); updateCartUI();
        
        document.getElementById('trackOrderId').value = result.id;
        setTimeout(() => { showPage('suivi'); trackOrder(); }, 1000);
        
      } else { toast("Erreur lors de la validation."); }
    } catch (error) { toast("Erreur de connexion."); }
  });

  document.getElementById('btnSendKitchen').addEventListener('click', () => {
    if (state.cart.length === 0) { toast('Panier vide'); return; }
    toast('Commande envoyée en cuisine ✓'); state.cart = []; saveCart(); updateCartUI();
  });

  document.getElementById('btnResa').addEventListener('click', () => toast('Réservation enregistrée !'));
  document.getElementById('btnContact').addEventListener('click', () => toast('Message envoyé !'));

  document.getElementById('btnRegister').addEventListener('click', async () => {
    const data = { prenom: document.getElementById('regPrenom').value, nom: document.getElementById('regNom').value, email: document.getElementById('regEmail').value, password: document.getElementById('regPassword').value, role: 'client' };
    try {
      const res = await fetch(`${API_URL}/register`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
      if (res.ok) {
        const user = await res.json(); state.user = user; saveUser(); updateAuthUI(); toast('Compte créé !'); showPage('compte');
      } else { const err = await res.json(); toast("Erreur : " + err.detail); }
    } catch (e) { toast("Erreur de connexion."); }
  });

  document.getElementById('btnLogin').addEventListener('click', async () => {
    const data = { email: document.getElementById('loginEmail').value, password: document.getElementById('loginPassword').value };
    try {
      const res = await fetch(`${API_URL}/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
      if (res.ok) {
        const user = await res.json(); state.user = user; saveUser(); updateAuthUI(); toast('Connexion réussie !'); showPage('compte');
      } else { toast("Email ou mot de passe incorrect."); }
    } catch (e) { toast("Erreur de connexion."); }
  });

  const btnAdminLogin = document.getElementById('btnAdminLogin');
  if (btnAdminLogin) {
    btnAdminLogin.addEventListener('click', async () => {
      const data = { email: document.getElementById('adminEmail').value, password: document.getElementById('adminPassword').value };
      try {
        const res = await fetch(`${API_URL}/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
        if (res.ok) {
          const user = await res.json();
          if (user.role === 'admin') {
            state.user = user; saveUser(); updateAuthUI(); toast('✅ Accès autorisé'); setMode('admin');
          } else { toast('❌ Accès refusé.'); }
        } else { toast("Email ou mot de passe incorrect."); }
      } catch (e) { toast("Erreur de connexion."); }
    });
  }

  document.getElementById('btnLogout').addEventListener('click', () => {
    state.user = null; saveUser(); updateAuthUI(); updateCartUI(); toast('Déconnecté'); setMode('public');
  });
});