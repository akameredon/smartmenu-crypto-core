const test = require('node:test');
const assert = require('node:assert');
const S = require('../src/core.js');

const funded = () => S.load(S.newState(), '1', 10000, 'Ada');

test('paying takes money from the card and stock from the shelf', () => {
  const s = S.sell(funded(), '1', { jollof: 2 }, 'Ada');
  assert.equal(s.cards['1'], 1000);
  assert.equal(s.stock.jollof, S.START_STOCK - 2);
});
test('cannot spend more than the card holds', () => {
  assert.throws(() => S.sell(funded(), '1', { fish: 2 }, 'Ada'), /Not enough money/);
});
test('rejects empty orders and bad amounts', () => {
  assert.throws(() => S.sell(funded(), '1', {}, 'Ada'));
  assert.throws(() => S.load(S.newState(), '1', -5, 'Ada'));
});
test('cancel returns money and stock and is recorded', () => {
  const s = S.cancel(S.sell(funded(), '1', { zobo: 1 }, 'Ada'), 1);
  assert.equal(s.cards['1'], 10000);
  assert.equal(s.stock.zobo, S.START_STOCK);
  assert.equal(S.report(s).Ada.cancelled, 1);
});
test('a given order cannot be cancelled', () => {
  const s = S.serve(S.sell(funded(), '1', { zobo: 1 }, 'Ada'), 1);
  assert.throws(() => S.cancel(s, 1));
});
test('stock count shows what is missing', () => {
  const s = S.sell(funded(), '1', { water: 1 }, 'Ada');
  assert.equal(S.missing(s, 'water', 17), 2);
});
