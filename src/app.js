const { MENU, COINS, STATUSES, total, quote, createOrder, advance } = window.SmartMenu;
const $ = (s) => document.querySelector(s);
const naira = (n) => '₦' + n.toLocaleString('en-NG');
const table = (new URLSearchParams(location.search).get('table') || '1').replace(/\D/g, '').slice(0, 3) || '1';
let cart = {};
let coin = 'USDT';
let orders = [];
try { orders = JSON.parse(localStorage.getItem('smartmenu-orders')) || []; } catch (e) {}
const save = () => { try { localStorage.setItem('smartmenu-orders', JSON.stringify(orders)); } catch (e) {} };

function renderMenu() {
  $('#menu').innerHTML = [...new Set(MENU.map((m) => m.cat))].map((cat) => `<h2>${cat}</h2>` +
    MENU.filter((m) => m.cat === cat).map((m) => `
      <article><span class="icon">${m.icon}</span>
        <div class="info"><b>${m.name}</b><span>${naira(m.price)}</span></div>
        <div class="qty">${cart[m.id] ? `<button data-dec="${m.id}" aria-label="Remove one ${m.name}">−</button><span>${cart[m.id]}</span>` : ''}
          <button data-inc="${m.id}" aria-label="Add one ${m.name}">+</button></div>
      </article>`).join('')).join('');
  const sum = total(cart);
  $('#bar').hidden = sum === 0;
  $('#bar').textContent = `Checkout · ${naira(sum)}`;
}

function renderPay() {
  const sum = total(cart);
  $('#pay-body').innerHTML = `
    <h2>Table ${table} · ${naira(sum)}</h2>
    <div class="coins">${Object.keys(COINS).map((c) => `<button data-coin="${c}" class="${c === coin ? 'on' : ''}">${c}</button>`).join('')}</div>
    <p class="amount">${quote(sum, coin)} ${coin}</p>
    <p class="note">Sample rate: 1 ${coin} = ${naira(COINS[coin].rate)}. Demo only: no wallet is connected and no money moves.</p>
    <button class="primary" data-confirm>Simulate payment</button>
    <button data-close>Back to menu</button>`;
}

function renderKitchen() {
  $('#kitchen').innerHTML = orders.length ? [...orders].reverse().map((o) => `
    <article><div class="info"><b>Order #${o.number} · Table ${o.table}</b>
      <span>${Object.entries(o.items).map(([id, q]) => `${q}× ${MENU.find((m) => m.id === id).name}`).join(', ')}</span>
      <span>${naira(o.naira)} · ${o.amount} ${o.symbol} · <em>${o.status}</em></span></div>
      ${o.status !== STATUSES[STATUSES.length - 1] ? `<button data-next="${o.number}">Next</button>` : ''}
    </article>`).join('') : '<p class="note">No orders yet. Place one from the Menu tab.</p>';
}

function show(view) {
  $('#menu').hidden = view !== 'menu';
  $('#kitchen').hidden = view !== 'kitchen';
  document.querySelectorAll('nav button').forEach((b) => b.classList.toggle('on', b.dataset.view === view));
  if (view === 'menu') renderMenu();
  else { $('#bar').hidden = true; renderKitchen(); }
}

document.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  const d = b.dataset;
  if (d.inc) { cart[d.inc] = (cart[d.inc] || 0) + 1; renderMenu(); }
  else if (d.dec) { if (--cart[d.dec] === 0) delete cart[d.dec]; renderMenu(); }
  else if (b.id === 'bar') { renderPay(); $('#pay').showModal(); }
  else if (d.coin) { coin = d.coin; renderPay(); }
  else if ('confirm' in d) {
    orders.push(createOrder(cart, coin, table, orders.length + 1));
    save(); cart = {}; $('#pay').close(); show('kitchen');
  }
  else if ('close' in d) $('#pay').close();
  else if (d.next) { orders = orders.map((o) => (o.number === +d.next ? advance(o) : o)); save(); renderKitchen(); }
  else if (d.view) show(d.view);
});

$('#table').textContent = 'Table ' + table;
show('menu');
