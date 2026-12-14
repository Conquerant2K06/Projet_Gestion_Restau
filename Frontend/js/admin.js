/* LA CASE BLEUE — back-office gérant (API FastAPI) */
const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

const labels = {
  dashboard: 'Tableau de bord', orders: 'Commandes', menu: 'Carte & produits',
  tables: 'Salle & réservations', kitchen: 'Cuisine & bar', stock: 'Stocks & achats',
  delivery: 'Livraisons', cash: 'Caisse & paiements', clients: 'Clients & fidélité', reports: 'Rapports'
};

const STATUS = {
  en_attente: ['En attente', 'blue'],
  en_cuisine: ['En cuisine', 'orange'],
  prete: ['Prête', ''],
  servie: ['Servie', ''],
  livree: ['Livrée', ''],
  annulee: ['Annulée', 'red']
};
const RES_STATUS = { confirmee: ['Confirmée', ''], en_attente: ['En attente', 'blue'], annulee: ['Annulée', 'red'] };
const TABLE_STATUS = { free: ['Libre', ''], busy: ['Occupée', 'orange'], booked: ['Réservée', 'blue'] };
const STOCK_STATUS = { critique: ['Critique', 'red'], bas: ['Bas', 'orange'], normal: ['Normal', ''], attente: ['À réceptionner', 'blue'] };

const cache = { dishes: [], categories: [] };
const ordersFilters = { status: 'all', channel: 'all', q: '' };
const menuFilters = { cat: 'all', q: '' };

const m = n => Number(n || 0).toLocaleString('fr-FR');
const hhmm = iso => new Date(iso).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
const pill = (label, cls) => `<span class="pill ${cls || ''}">${label}</span>`;
const esc = s => String(s || '').replace(/"/g, '&quot;').replace(/</g, '&lt;');
function debounce(fn, ms = 250) { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; }

function frDate(s) {
  if (!s) return '—';
  const d = new Date(s + 'T00:00:00');
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const diff = Math.round((d - today) / 864e5);
  if (diff === 0) return "Aujourd'hui";
  if (diff === 1) return 'Demain';
  return d.toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' });
}

/* ---------------- Toast / Modale ---------------- */
let toastTimer;
function showToast(msg) {
  const t = $('#toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 2600);
}
function openModal(html) {
  $('#modalBody').innerHTML = html;
  $('#modal').classList.add('show');
}
function closeModal() { $('#modal').classList.remove('show'); }

/* ---------------- Navigation ---------------- */
const loaders = {
  dashboard: loadDashboard, orders: loadOrders, menu: loadMenu, tables: loadTables,
  kitchen: loadKitchen, stock: loadStock, delivery: loadDelivery,
  cash: loadCash, clients: loadClients, reports: loadReports
};
function go(page) {
  $$('.page').forEach(p => p.classList.toggle('active', p.id === page));
  $$('.nav button').forEach(b => b.classList.toggle('active', b.dataset.page === page));
  $('#crumb').textContent = labels[page] || page;
  if (loaders[page]) loaders[page]().catch(e => showToast('Erreur : ' + e.message));
}

/* ---------------- DASHBOARD ---------------- */
async function loadDashboard() {
  const d = await api.get('/api/dashboard');
  $('#todayLabel').textContent = d.date.toUpperCase();
  $('#dateBox').textContent = '◷ ' + d.date;

  $('#stCa').innerHTML = `${m(d.ca_today)} <small style="font:12px Arial">FCFA</small>`;
  $('#stCaTrend').textContent = (d.ca_delta_pct >= 0 ? '↑ ' : '↓ ') + Math.abs(d.ca_delta_pct) + ' % vs hier';

  $('#stOrders').textContent = d.orders_today;
  $('#stOrdersTrend').textContent = (d.orders_delta >= 0 ? '↑ ' : '↓ ') + Math.abs(d.orders_delta) + ' par rapport à hier';

  $('#stTables').innerHTML = `${d.tables_occupied} <small style="font:12px Arial;color:#82908f">/ ${d.tables_total}</small>`;
  $('#stTablesTrend').textContent = (d.tables_total - d.tables_occupied) + ' tables disponibles';

  $('#stAlerts').textContent = String(d.alerts_count).padStart(2, '0');

  $('#dashOrders').innerHTML = d.recent_orders.map(o => `
    <tr>
      <td>${o.ref}</td><td>${o.customer}</td><td>${hhmm(o.created_at)}</td>
      <td>${m(o.total)} F</td><td>${pill(...STATUS[o.status])}</td>
    </tr>`).join('') || '<tr><td colspan="5" class="empty">Aucune commande</td></tr>';

  $('#dashActivity').innerHTML = d.activity.map(a => `
    <div class="event"><i class="dot"></i><div><b>${a.text}</b><small>${a.time}</small></div></div>`).join('');

  $('#catBars').innerHTML = d.categories.map(c => `
    <div class="barrow"><span>${c.name}</span><div class="track"><div class="fill" style="width:${c.pct}%"></div></div><b>${c.pct}%</b></div>`).join('')
    || '<div class="muted">Aucune vente aujourd’hui</div>';

  $('#alertsCount').textContent = d.alerts_count + ' alertes';
  $('#dashAlerts').innerHTML = d.alerts.map(a => `
    <div class="event"><i class="dot"></i><div><b>${a.ingredient}</b><small>Stock restant : ${a.qty} ${a.unit} · Seuil : ${a.min} ${a.unit}</small></div></div>`).join('')
    || '<div class="muted">Aucune alerte</div>';
}

/* ---------------- COMMANDES ---------------- */
async function loadOrders() {
  const params = new URLSearchParams();
  if (ordersFilters.status !== 'all') params.set('status', ordersFilters.status);
  if (ordersFilters.channel !== 'all') params.set('channel', ordersFilters.channel);
  if (ordersFilters.q) params.set('q', ordersFilters.q);
  const qs = params.toString();
  const orders = await api.get('/api/orders' + (qs ? '?' + qs : ''));

  $('#ordersBody').innerHTML = orders.map(o => `
    <tr>
      <td>${o.ref}</td>
      <td>${o.channel}</td>
      <td>${o.mode}${o.table_number ? ' · T' + o.table_number : ''}</td>
      <td>${o.items.reduce((s, i) => s + i.qty, 0)} articles</td>
      <td>${m(o.total)} F</td>
      <td>${pill(...STATUS[o.status])}</td>
      <td><button class="btn secondary" onclick="openOrder(${o.id})">Détails</button></td>
    </tr>`).join('') || '<tr><td colspan="7" class="empty">Aucune commande</td></tr>';
}

async function openOrder(id) {
  const o = await api.get('/api/orders/' + id);
  const statusButtons = Object.entries(STATUS).map(([k, v]) =>
    `<button class="btn ${k === o.status ? '' : 'secondary'}" onclick="setOrderStatus(${o.id}, '${k}')">${v[0]}</button>`).join('');

  openModal(`
    <h3 style="font:bold 20px Georgia;margin:0 0 4px;color:var(--navy)">${o.ref} <span class="muted" style="font:400 12px Inter">· ${hhmm(o.created_at)}</span></h3>
    <div class="muted" style="margin-bottom:12px">${o.mode}${o.table_number ? ' · Table ' + o.table_number : ''} · ${o.customer} · ${o.channel}</div>
    <table class="table" style="margin-bottom:10px">
      <thead><tr><th>Article</th><th>Qté</th><th>PU</th><th>Total</th></tr></thead>
      <tbody>${o.items.map(i => `<tr><td>${i.name}</td><td>${i.qty}</td><td>${m(i.price)} F</td><td>${m(i.price * i.qty)} F</td></tr>`).join('')}</tbody>
    </table>
    <div style="display:flex;justify-content:space-between;font-weight:700;color:var(--navy);margin:10px 0 6px">
      <span>Total</span><span>${m(o.total)} FCFA</span>
    </div>
    <div class="muted" style="margin-bottom:12px">Paiement : ${o.payment_method} · ${o.paid ? 'Payé ' + (o.invoice || '') : 'Non payé'}</div>
    <div class="muted" style="margin-bottom:6px">Changer le statut :</div>
    <div style="display:flex;gap:6px;flex-wrap:wrap">${statusButtons}</div>
    <div class="modal-actions">
      ${!o.paid ? `<button class="btn gold" onclick="payOrder(${o.id})">Encaisser</button>` : ''}
      <button class="btn secondary" onclick="closeModal()">Fermer</button>
    </div>
  `);
}

async function setOrderStatus(id, status) {
  try {
    await api.patch('/api/orders/' + id + '/status', { status });
    showToast('Statut mis à jour');
    closeModal();
    const active = $('.page.active');
    if (active) go(active.id);
  } catch (e) { showToast('Erreur : ' + e.message); }
}

async function payOrder(id) {
  try {
    await api.post('/api/orders/' + id + '/pay');
    showToast('Commande encaissée');
    closeModal();
    const active = $('.page.active');
    if (active) go(active.id);
  } catch (e) { showToast('Erreur : ' + e.message); }
}

async function openNewOrder() {
  const dishes = await api.get('/api/dishes?available=true');
  const tables = await api.get('/api/tables');
  const free = tables.filter(t => t.status === 'free');
  openModal(`
    <h3 style="font:bold 20px Georgia;margin:0 0 14px;color:var(--navy)">Nouvelle commande</h3>
    <div class="form-grid">
      <label>Mode</label>
      <select id="nMode"><option>Sur place</option><option>À emporter</option><option>Livraison</option></select>
      <label>Table (si sur place)</label>
      <select id="nTable"><option value="">—</option>${free.map(t => `<option value="${t.number}">Table ${t.number}</option>`).join('')}</select>
      <label>Client</label><input id="nCustomer" placeholder="Nom du client">
      <label>Paiement</label>
      <select id="nPay"><option>Espèces</option><option>Wave</option><option>Orange Money</option><option>Carte</option></select>
    </div>
    <div style="margin-top:12px;max-height:220px;overflow:auto;border:1px solid var(--line);border-radius:10px;padding:8px">
      ${dishes.map(d => `
        <div style="display:flex;align-items:center;gap:10px;padding:6px 4px;border-bottom:1px solid #f2f4f1;font-size:12px">
          <span style="flex:1">${d.name}</span>
          <span style="color:var(--muted)">${m(d.price)} F</span>
          <input type="number" min="0" value="0" data-dish="${d.id}" class="nQty" style="width:56px;border:1px solid var(--line);border-radius:6px;padding:4px 6px">
        </div>`).join('')}
    </div>
    <div class="modal-actions">
      <button class="btn secondary" onclick="closeModal()">Annuler</button>
      <button class="btn" onclick="submitNewOrder()">Enregistrer la commande</button>
    </div>
  `);
}

async function submitNewOrder() {
  const items = [];
  $$('.nQty').forEach(inp => {
    const q = Number(inp.value);
    if (q > 0) items.push({ dish_id: Number(inp.dataset.dish), qty: q });
  });
  if (!items.length) { showToast('Ajoutez au moins un article'); return; }
  const mode = $('#nMode').value;
  const table = $('#nTable').value || null;
  if (mode === 'Sur place' && !table) { showToast('Choisissez une table libre'); return; }
  const body = {
    mode,
    table_number: mode === 'Sur place' ? table : null,
    customer: $('#nCustomer').value.trim() || (mode === 'Sur place' ? 'Table ' + table : 'Client'),
    phone: '',
    payment_method: $('#nPay').value,
    channel: 'Serveur',
    items
  };
  try {
    const o = await api.post('/api/orders', body);
    closeModal();
    showToast('Commande ' + o.ref + ' créée');
    go('orders');
  } catch (e) { showToast('Erreur : ' + e.message); }
}

/* ---------------- CARTE ---------------- */
async function loadMenu() {
  const [dishes, cats] = await Promise.all([api.get('/api/dishes'), api.get('/api/categories')]);
  cache.dishes = dishes;
  cache.categories = cats;

  // Reconstruit dynamiquement le sélecteur de catégories
  const sel = $('#menuCat');
  if (sel) {
    const current = sel.value;
    sel.innerHTML = '<option value="all">Toutes les catégories</option>' +
      cats.map(c => `<option>${c.name}</option>`).join('');
    if (current && cats.some(c => c.name === current)) sel.value = current;
    else sel.value = 'all';
  }
  renderMenu();
}

function renderMenu() {
  let list = cache.dishes;
  if (menuFilters.cat !== 'all') list = list.filter(d => d.category && d.category.name === menuFilters.cat);
  if (menuFilters.q) list = list.filter(d => d.name.toLowerCase().includes(menuFilters.q.toLowerCase()));

  $('#menuCards').innerHTML = list.map(d => `
    <div class="food">
      <div class="foodpic" style="${d.image_url ? `background-image:url('${d.image_url}')` : ''}">${d.image_url ? '' : '🍽'}</div>
      <div class="foodbody">
        <h4>${d.name}</h4>
        <p>${d.description || ''}</p>
        <div class="foodfoot"><span>${m(d.price)} FCFA</span>${d.available ? pill('Disponible', '') : pill('Épuisé', 'orange')}</div>
        <div class="foodactions">
          <button class="btn secondary" onclick="openDish(${d.id})">Modifier</button>
          <button class="btn secondary" onclick="toggleDish(${d.id})">${d.available ? 'Désactiver' : 'Activer'}</button>
          <button class="btn secondary" onclick="deleteDish(${d.id})">Suppr.</button>
        </div>
      </div>
    </div>`).join('') || '<div class="empty" style="grid-column:1/-1">Aucun plat trouvé</div>';
}

async function openDish(id) {
  if (!cache.categories.length) cache.categories = await api.get('/api/categories');
  const d = id ? cache.dishes.find(x => x.id === id) : null;
  openModal(`
    <h3 style="font:bold 20px Georgia;margin:0 0 14px;color:var(--navy)">${d ? 'Modifier le plat' : 'Nouveau plat'}</h3>
    <div class="form-grid">
      <label>Nom</label><input id="fName" value="${d ? esc(d.name) : ''}">
      <label>Catégorie</label>
      <select id="fCat">${cache.categories.map(c => `<option value="${c.id}" ${d && d.category && d.category.id === c.id ? 'selected' : ''}>${c.name}</option>`).join('')}</select>
      <label>Prix (FCFA)</label><input id="fPrice" type="number" value="${d ? d.price : ''}">
      <label>Étiquette</label><input id="fTag" value="${d ? esc(d.tag) : ''}" placeholder="Signature, Populaire…">
      <label>Description</label><textarea id="fDesc" rows="2">${d ? esc(d.description) : ''}</textarea>
      <label>Image (URL)</label><input id="fImg" value="${d ? esc(d.image_url) : ''}">
      <label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="fAvail" ${!d || d.available ? 'checked' : ''}> Disponible à la carte</label>
    </div>
    <div class="modal-actions">
      <button class="btn secondary" onclick="closeModal()">Annuler</button>
      <button class="btn" onclick="saveDish(${d ? d.id : 'null'})">Enregistrer</button>
    </div>
  `);
}

async function saveDish(id) {
  const payload = {
    name: $('#fName').value.trim(),
    category_id: Number($('#fCat').value),
    price: Number($('#fPrice').value || 0),
    tag: $('#fTag').value.trim(),
    description: $('#fDesc').value.trim(),
    image_url: $('#fImg').value.trim(),
    available: $('#fAvail').checked
  };
  if (!payload.name) { showToast('Le nom est obligatoire'); return; }
  try {
    if (id) await api.put('/api/dishes/' + id, payload);
    else await api.post('/api/dishes', payload);
    closeModal();
    showToast(id ? 'Plat modifié' : 'Plat ajouté');
    loadMenu();
  } catch (e) { showToast('Erreur : ' + e.message); }
}

async function toggleDish(id) {
  try {
    await api.patch('/api/dishes/' + id + '/availability');
    showToast('Disponibilité mise à jour');
    loadMenu();
  } catch (e) { showToast('Erreur : ' + e.message); }
}

async function deleteDish(id) {
  if (!confirm('Supprimer ce plat de la carte ?')) return;
  try {
    await api.del('/api/dishes/' + id);
    showToast('Plat supprimé');
    loadMenu();
  } catch (e) { showToast('Erreur : ' + e.message); }
}

/* ---------------- SALLE & RÉSERVATIONS ---------------- */
async function loadTables() {
  const [tables, reservations] = await Promise.all([api.get('/api/tables'), api.get('/api/reservations')]);

  $('#tableGrid').innerHTML = tables.map(t => `
    <div class="tabletile ${t.status}" onclick="cycleTable(${t.id}, '${t.status}')" title="Cliquer pour changer le statut">
      Table<strong>${t.number}</strong>${pill(TABLE_STATUS[t.status][0] + ' · ' + t.seats + ' places', TABLE_STATUS[t.status][1])}
    </div>`).join('');

  const occupied = tables.filter(t => t.status !== 'free').length;
  $('#tableSummary').textContent = `${occupied} / ${tables.length} tables occupées ou réservées`;
  $('#tablesNote').textContent = tables.reduce((s, t) => s + t.seats, 0) + ' couverts au total';

  $('#resTable').innerHTML = reservations.filter(r => r.status !== 'annulee').map(r => `
    <tr>
      <td>${r.name}</td>
      <td>${frDate(r.date)} · ${r.time}</td>
      <td>${r.people}</td>
      <td>${r.deposit_amount ? m(r.deposit_amount) + ' F · ' + r.deposit_method : 'À régler'}</td>
      <td>${pill(...(RES_STATUS[r.status] || ['—', '']))}</td>
    </tr>`).join('') || '<tr><td colspan="5" class="empty">Aucune réservation</td></tr>';
}

function cycleTable(id, current) {
  const order = ['free', 'busy', 'booked'];
  const next = order[(order.indexOf(current) + 1) % order.length];
  api.patch('/api/tables/' + id, { status: next })
    .then(loadTables)
    .catch(e => showToast('Erreur : ' + e.message));
}

/* ---------------- CUISINE ---------------- */
async function loadKitchen() {
  const orders = await api.get('/api/kitchen');
  $('#kitchenCount').textContent = orders.length + ' tickets actifs';

  $('#kitchenTickets').innerHTML = orders.map(o => `
    <div class="ticket">
      ${pill(...STATUS[o.status])}
      <h4>${o.ref} · ${o.mode === 'Sur place' ? 'Table ' + o.table_number : o.mode}</h4>
      <div class="muted">${hhmm(o.created_at)} · ${o.channel}</div>
      <ul>${o.items.map(i => `<li>${i.qty} × ${i.name}</li>`).join('')}</ul>
      ${o.status === 'en_attente' ? `<button class="btn" onclick="setOrderStatus(${o.id}, 'en_cuisine')">Démarrer la préparation</button>` : ''}
      ${o.status === 'en_cuisine' ? `<button class="btn" onclick="setOrderStatus(${o.id}, 'prete')">Marquer comme prête</button>` : ''}
      ${o.status === 'prete' ? `<button class="btn secondary" onclick="setOrderStatus(${o.id}, '${o.mode === 'Livraison' ? 'livree' : 'servie'}')">Remise au client</button>` : ''}
    </div>`).join('') || '<div class="empty" style="grid-column:1/-1">Aucun ticket actif</div>';
}

/* ---------------- STOCKS ---------------- */
async function loadStock() {
  const items = await api.get('/api/stock');
  $('#stockActive').textContent = items.length;
  $('#stockLow').textContent = String(items.filter(i => ['critique', 'bas', 'attente'].includes(i.status)).length).padStart(2, '0');

  $('#stockBody').innerHTML = items.map(it => `
    <tr>
      <td>${it.ingredient}</td>
      <td>${it.qty} ${it.unit}</td>
      <td>${it.min_qty} ${it.unit}</td>
      <td>${pill(...(STOCK_STATUS[it.status] || ['—', '']))}</td>
      <td><button class="btn secondary" onclick="stockEntry(${it.id}, '${esc(it.ingredient)}')">Entrée</button></td>
    </tr>`).join('');
}

async function stockEntry(id, name) {
  const val = prompt(`Quantité à ajouter pour « ${name} » :`, '5');
  if (val === null) return;
  const qty = parseFloat(String(val).replace(',', '.'));
  if (!qty || qty <= 0) { showToast('Quantité invalide'); return; }
  try {
    await api.post('/api/stock/' + id + '/entry', { qty });
    showToast('Stock mis à jour');
    loadStock();
  } catch (e) { showToast('Erreur : ' + e.message); }
}

/* ---------------- LIVRAISONS ---------------- */
async function loadDelivery() {
  const orders = await api.get('/api/deliveries');
  $('#deliveryBody').innerHTML = orders.map(o => `
    <tr>
      <td>${o.ref}</td>
      <td>${o.customer}</td>
      <td>${o.driver || 'Non affecté'}</td>
      <td>${m(o.delivery_fee)} F</td>
      <td>${pill(...STATUS[o.status])}</td>
      <td>${o.driver ? '' : `<button class="btn secondary" onclick="assignDriver(${o.id})">Affecter</button>`}</td>
    </tr>`).join('') || '<tr><td colspan="6" class="empty">Aucune livraison</td></tr>';
}

async function assignDriver(id) {
  const name = prompt('Nom du livreur :', 'Yao K.');
  if (!name) return;
  try {
    await api.patch('/api/orders/' + id + '/driver', { driver: name });
    showToast('Livreur affecté');
    loadDelivery();
  } catch (e) { showToast('Erreur : ' + e.message); }
}

/* ---------------- CAISSE ---------------- */
async function loadCash() {
  const c = await api.get('/api/cash');
  $('#cashTotal').textContent = m(c.total) + ' F';
  $('#cashEspeces').textContent = m(c.especes) + ' F';
  $('#cashEspecesPct').textContent = c.especes_pct + ' % des paiements';
  $('#cashMobile').textContent = m(c.mobile) + ' F';
  $('#cashMobilePct').textContent = c.mobile_pct + ' % des paiements';
  $('#cashCarte').textContent = m(c.carte) + ' F';
  $('#cashCartePct').textContent = c.carte_pct + ' % des paiements';

  $('#cashBody').innerHTML = c.recent.map(o => `
    <tr><td>${o.ref}</td><td>${m(o.total)} F</td><td>${o.payment_method}</td>
    <td>${o.invoice || '—'}</td><td>${pill('Confirmé', '')}</td></tr>`).join('')
    || '<tr><td colspan="5" class="empty">Aucun règlement aujourd’hui</td></tr>';
}

/* ---------------- CLIENTS ---------------- */
async function loadClients() {
  const clients = await api.get('/api/clients');
  $('#clientsBody').innerHTML = clients.map(c => `
    <tr>
      <td>${c.name}</td><td>${c.phone}</td><td>${c.orders_count}</td>
      <td>${c.points} pts</td><td>${c.last_visit ? frDate(c.last_visit) : '—'}</td>
    </tr>`).join('') || '<tr><td colspan="5" class="empty">Aucun client</td></tr>';
}

/* ---------------- RAPPORTS ---------------- */
async function loadReports() {
  const r = await api.get('/api/reports/weekly');
  const max = Math.max(...r.days.map(d => d.ca), 1);
  $('#weeklyBars').innerHTML = r.days.map(d => `
    <div class="barrow">
      <span>${d.label}</span>
      <div class="track"><div class="fill" style="width:${Math.round(d.ca / max * 100)}%"></div></div>
      <b>${Math.round(d.ca / 1000)}k</b>
    </div>`).join('');
  $('#kpiPanier').textContent = m(r.panier_moyen) + ' FCFA';
}

/* ---------------- Init ---------------- */
document.addEventListener('DOMContentLoaded', () => {
  $$('.nav button').forEach(b => b.addEventListener('click', () => go(b.dataset.page)));

  $('#ordersSearch').addEventListener('input', debounce(e => { ordersFilters.q = e.target.value; loadOrders(); }));
  $('#ordersStatus').addEventListener('change', e => { ordersFilters.status = e.target.value; loadOrders(); });
  $('#ordersChannel').addEventListener('change', e => { ordersFilters.channel = e.target.value; loadOrders(); });

  $('#menuSearch').addEventListener('input', debounce(e => { menuFilters.q = e.target.value; renderMenu(); }));
  $('#menuCat').addEventListener('change', e => { menuFilters.cat = e.target.value; renderMenu(); });

  $('#modal').addEventListener('click', e => { if (e.target.id === 'modal') closeModal(); });

  go('dashboard');
});