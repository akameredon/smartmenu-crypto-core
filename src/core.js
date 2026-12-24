// SmartMenu core: guest cards, orders, cancellations and stock check. No dependencies.
(function (root) {
  const MENU = [
    { id: 'jollof', name: 'Jollof & Chicken', price: 4500, icon: '🍛' },
    { id: 'egusi', name: 'Egusi & Pounded Yam', price: 5200, icon: '🍲' },
    { id: 'suya', name: 'Suya', price: 3500, icon: '🍢' },
    { id: 'fish', name: 'Grilled Fish', price: 8500, icon: '🐟' },
    { id: 'zobo', name: 'Zobo', price: 1000, icon: '🥤' },
    { id: 'water', name: 'Water', price: 400, icon: '💧' },
  ];
  const START_STOCK = 20;
  const CARDS = ['1', '2', '3', '4', '5', '6'];

  const newState = () => ({
    cards: Object.fromEntries(CARDS.map((c) => [c, 0])),
    stock: Object.fromEntries(MENU.map((m) => [m.id, START_STOCK])),
    orders: [],
    loads: [],
  });

  const item = (id) => {
    const found = MENU.find((m) => m.id === id);
    if (!found) throw new Error('Unknown item');
    return found;
  };
  const whole = (n) => Number.isInteger(n) && n >= 0;

  function total(cart) {
    return Object.entries(cart).reduce((sum, [id, qty]) => {
      if (!whole(qty)) throw new Error('Bad quantity');
      return sum + item(id).price * qty;
    }, 0);
  }

  function load(state, card, amount, waiter) {
    if (!(card in state.cards)) throw new Error('Unknown card');
    if (!whole(amount) || amount === 0) throw new Error('Bad amount');
    return {
      ...state,
      cards: { ...state.cards, [card]: state.cards[card] + amount },
      loads: [...state.loads, { card, amount, waiter }],
    };
  }

  function sell(state, card, cart, waiter) {
    if (!(card in state.cards)) throw new Error('Unknown card');
    const sum = total(cart);
    if (sum === 0) throw new Error('Pick food first');
    if (sum > state.cards[card]) throw new Error('Not enough money on card');
    const stock = { ...state.stock };
    for (const [id, qty] of Object.entries(cart)) {
      if (qty > stock[id]) throw new Error('Not enough ' + item(id).name);
      stock[id] -= qty;
    }
    return {
      ...state,
      stock,
      cards: { ...state.cards, [card]: state.cards[card] - sum },
      orders: [...state.orders, { n: state.orders.length + 1, card, waiter, items: { ...cart }, sum, status: 'waiting' }],
    };
  }

  const waitingOrder = (state, n) => {
    const order = state.orders.find((o) => o.n === n);
    if (!order || order.status !== 'waiting') throw new Error('Order is not waiting');
    return order;
  };
  const setStatus = (state, n, status) => state.orders.map((o) => (o.n === n ? { ...o, status } : o));

  function serve(state, n) {
    waitingOrder(state, n);
    return { ...state, orders: setStatus(state, n, 'given') };
  }

  // Only before the food is given. The record stays, so the manager sees every cancel.
  function cancel(state, n) {
    const order = waitingOrder(state, n);
    const stock = { ...state.stock };
    for (const [id, qty] of Object.entries(order.items)) stock[id] += qty;
    return {
      ...state,
      stock,
      cards: { ...state.cards, [order.card]: state.cards[order.card] + order.sum },
      orders: setStatus(state, n, 'cancelled'),
    };
  }

  // Positive number = items gone with no sale recorded.
  const missing = (state, id, counted) => state.stock[id] - counted;

  function report(state) {
    const waiters = {};
    const row = (name) => (waiters[name] ||= { sales: 0, loaded: 0, cancelled: 0 });
    state.loads.forEach((l) => { row(l.waiter).loaded += l.amount; });
    state.orders.forEach((o) => {
      if (o.status === 'cancelled') row(o.waiter).cancelled += 1;
      else row(o.waiter).sales += o.sum;
    });
    return waiters;
  }

  const api = { MENU, CARDS, START_STOCK, newState, total, load, sell, serve, cancel, missing, report };
  if (typeof module !== 'undefined') module.exports = api;
  else root.SmartMenu = api;
})(this);
