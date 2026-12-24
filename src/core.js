// SmartMenu core: menu, cart maths, crypto quotes, order status. No dependencies.
(function (root) {
  const MENU = [
    { id: 'jollof', cat: 'Meals', name: 'Smoky Jollof Rice & Chicken', price: 4500, icon: '🍛' },
    { id: 'egusi', cat: 'Meals', name: 'Egusi Soup & Pounded Yam', price: 5200, icon: '🍲' },
    { id: 'friedrice', cat: 'Meals', name: 'Fried Rice & Turkey', price: 6000, icon: '🍚' },
    { id: 'suya', cat: 'Grills', name: 'Beef Suya Platter', price: 3500, icon: '🍢' },
    { id: 'fish', cat: 'Grills', name: 'Grilled Catfish', price: 8500, icon: '🐟' },
    { id: 'zobo', cat: 'Drinks', name: 'Chilled Zobo', price: 1000, icon: '🥤' },
    { id: 'chapman', cat: 'Drinks', name: 'Chapman', price: 1800, icon: '🍹' },
    { id: 'water', cat: 'Drinks', name: 'Bottled Water', price: 400, icon: '💧' },
  ];

  // Sample rates (naira per 1 coin), NOT live market prices.
  const COINS = {
    USDT: { rate: 1500, decimals: 2 },
    BTC: { rate: 130000000, decimals: 8 },
    ETH: { rate: 5000000, decimals: 6 },
  };

  const STATUSES = ['Paid (demo)', 'Preparing', 'Served'];

  function total(cart, menu = MENU) {
    return Object.entries(cart).reduce((sum, [id, qty]) => {
      const item = menu.find((m) => m.id === id);
      if (!item) throw new Error('Unknown menu item: ' + id);
      if (!Number.isInteger(qty) || qty < 0) throw new Error('Bad quantity for ' + id);
      return sum + item.price * qty;
    }, 0);
  }

  // Rounds up so the restaurant is never underpaid.
  function quote(naira, symbol) {
    const coin = COINS[symbol];
    if (!coin) throw new Error('Unsupported coin: ' + symbol);
    const scale = 10 ** coin.decimals;
    return (Math.ceil((naira * scale) / coin.rate) / scale).toFixed(coin.decimals);
  }

  function createOrder(cart, symbol, table, number) {
    const naira = total(cart);
    if (naira <= 0) throw new Error('Cart is empty');
    return { number, table, symbol, naira, amount: quote(naira, symbol), items: { ...cart }, status: STATUSES[0] };
  }

  function advance(order) {
    const next = Math.min(STATUSES.indexOf(order.status) + 1, STATUSES.length - 1);
    return { ...order, status: STATUSES[next] };
  }

  const api = { MENU, COINS, STATUSES, total, quote, createOrder, advance };
  if (typeof module !== 'undefined') module.exports = api;
  else root.SmartMenu = api;
})(this);
