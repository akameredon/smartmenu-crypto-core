const test = require('node:test');
const assert = require('node:assert');
const { total, quote, createOrder, advance } = require('../src/core.js');

test('totals the cart', () => assert.equal(total({ jollof: 2, zobo: 1 }), 10000));
test('rejects unknown items and bad quantities', () => {
  assert.throws(() => total({ pizza: 1 }));
  assert.throws(() => total({ zobo: -1 }));
});
test('quotes round up', () => {
  assert.equal(quote(10000, 'USDT'), '6.67');
  assert.equal(quote(1500, 'USDT'), '1.00');
  assert.throws(() => quote(100, 'DOGE'));
});
test('order moves to Served and stays there', () => {
  let o = createOrder({ suya: 1 }, 'BTC', '4', 1);
  assert.equal(o.naira, 3500);
  o = advance(advance(advance(o)));
  assert.equal(o.status, 'Served');
});
test('empty cart cannot be ordered', () => assert.throws(() => createOrder({}, 'USDT', '1', 1)));
