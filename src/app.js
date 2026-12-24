const S = window.SmartMenu;
const KEY = 'smartmenu-v2';
const $ = (s) => document.querySelector(s);
const naira = (n) => '₦' + n.toLocaleString('en-NG');
const WAITERS = ['Ada', 'Emeka', 'Joy'];
const COLOURS = ['#e8593c', '#2f7de1', '#1f9d63', '#8b52d9', '#d99a12', '#d6428a'];

let state = S.newState();
try {
  const saved = JSON.parse(localStorage.getItem(KEY));
  if (saved && saved.cards && saved.orders && saved.stock) state = saved;
} catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {} };

let tab = 'waiter';
let card = null;
let cart = {};
let waiter = WAITERS[0];
let note = '';
let counts = {};

const list = (items) => Object.entries(items).map(([id, q]) => `${q} × ${S.MENU.find((m) => m.id === id).name}`).join(', ');
const art = (c, small) => `<button class="card" style="--c:${COLOURS[c - 1]}" data-card="${c}">
  <b>Card ${c}</b>${small ? '' : `<span>${naira(state.cards[c])}</span>`}</button>`;
const pickCard = (title) => `<h2>${title}</h2><div class="grid">${S.CARDS.map((c) => art(c)).join('')}</div>`;

const views = {
  waiter() {
    const who = `<div class="row">${WAITERS.map((w) => `<button data-waiter="${w}" class="${w === waiter ? 'on' : ''}">${w}</button>`).join('')}</div>`;
    if (!card) return who + pickCard('👆 Tap the guest’s card');
    const sum = S.total(cart);
    const short = sum - state.cards[card];
    return `${who}
      <div class="money" style="--c:${COLOURS[card - 1]}"><span>Card ${card} has</span><b>${naira(state.cards[card])}</b></div>
      <div class="row"><button data-back>⬅ Cards</button><button data-load="5000">+ ₦5,000 cash</button><button data-load="20000">+ ₦20,000 cash</button></div>
      <div class="grid">${S.MENU.map((m) => `<div class="food">
        <button data-add="${m.id}"><i>${m.icon}</i>${m.name}<span>${naira(m.price)}</span></button>
        ${cart[m.id] ? `<button class="minus" data-less="${m.id}" aria-label="Remove one ${m.name}">−</button><em>${cart[m.id]}</em>` : ''}</div>`).join('')}</div>
      ${sum ? `<button class="big ${short > 0 ? 'stop' : 'go'}" data-send ${short > 0 ? 'disabled' : ''}>${short > 0 ? `Add ${naira(short)} more` : `✅ PAY ${naira(sum)}`}</button>` : ''}`;
  },
  bar() {
    const waiting = state.orders.filter((o) => o.status === 'waiting');
    return '<h2>Give only what is on this list</h2>' + (waiting.map((o) => `<article>
      <b>#${o.n} · Card ${o.card} · ${o.waiter}</b><p>${list(o.items)}</p>
      <div class="row"><button class="go" data-serve="${o.n}">✅ Given</button><button data-cancel="${o.n}">✖ Cancel</button></div></article>`).join('') || '<p>Nothing waiting 👍</p>');
  },
  guest() {
    if (!card) return pickCard('👆 Tap your card');
    const mine = state.orders.filter((o) => o.card === card && o.status !== 'cancelled').reverse();
    return `<div class="money" style="--c:${COLOURS[card - 1]}"><span>You have</span><b>${naira(state.cards[card])}</b></div>
      <h2>What you bought</h2>${mine.map((o) => `<article><b>${naira(o.sum)}</b><p>${list(o.items)}</p>
      <p>${o.status === 'given' ? '✅ Given to you' : '⏳ Coming'}</p></article>`).join('') || '<p>Nothing yet</p>'}
      <button class="big" data-back>Done</button>`;
  },
  boss() {
    const rows = Object.entries(S.report(state)).map(([name, r]) => `<article><b>${name}</b>
      <p>Sold ${naira(r.sales)}</p><p>Cash taken ${naira(r.loaded)}</p><p>${r.cancelled ? '⚠️ ' : ''}Cancelled: ${r.cancelled}</p></article>`).join('');
    const stock = S.MENU.map((m) => {
      const gone = counts[m.id] === undefined ? null : S.missing(state, m.id, counts[m.id]);
      return `<label><span>${m.icon} ${m.name}<small>Should be ${state.stock[m.id]}</small></span>
        <input type="number" min="0" inputmode="numeric" data-count="${m.id}" value="${counts[m.id] ?? ''}" placeholder="count">
        <output>${gone === null ? '' : gone === 0 ? '✅' : gone > 0 ? `🚨 ${gone} missing` : `❓ ${-gone} extra`}</output></label>`;
    }).join('');
    return `<h2>Each waiter</h2>${rows || '<p>No sales yet</p>'}<h2>Count the stock</h2>${stock}<button class="big" data-reset>Start a new day</button>`;
  },
};

function render() {
  $('#view').innerHTML = (note ? `<p class="note" role="status">${note}</p>` : '') + views[tab]();
  document.querySelectorAll('nav button').forEach((b) => b.classList.toggle('on', b.dataset.tab === tab));
}

function act(change, message) {
  try { state = change(); save(); note = message; return true; }
  catch (e) { note = '⚠️ ' + e.message; return false; }
}

document.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  const d = b.dataset;
  note = '';
  if (d.tab) { tab = d.tab; card = null; cart = {}; }
  else if (d.waiter) waiter = d.waiter;
  else if (d.card) { card = d.card; cart = {}; }
  else if ('back' in d) { card = null; cart = {}; }
  else if (d.add) cart[d.add] = (cart[d.add] || 0) + 1;
  else if (d.less) { if (--cart[d.less] === 0) delete cart[d.less]; }
  else if (d.load) {
    if (confirm(`Did you collect ${naira(+d.load)} cash?`)) act(() => S.load(state, card, +d.load, waiter), '💵 Money added');
  }
  else if ('send' in d) {
    if (!confirm(`Show the guest:\n\n${list(cart)}\nTotal ${naira(S.total(cart))}\n\nIs it correct?`)) return;
    if (act(() => S.sell(state, card, cart, waiter), '✅ Sent to the bar')) { cart = {}; card = null; }
  }
  else if (d.serve) act(() => S.serve(state, +d.serve), '✅ Given');
  else if (d.cancel) { if (confirm('Cancel this order?')) act(() => S.cancel(state, +d.cancel), 'Cancelled. Money is back on the card.'); }
  else if ('reset' in d) { if (confirm('Delete all orders and card money?')) { state = S.newState(); counts = {}; save(); } }
  render();
});

document.addEventListener('change', (e) => {
  const id = e.target.dataset.count;
  if (!id) return;
  const value = e.target.value;
  if (value === '' || +value < 0) delete counts[id];
  else counts[id] = Math.floor(+value);
  render();
});

render();
