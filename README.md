# SmartMenu

A phone menu for restaurants: the guest orders from the table, pays in crypto, and the order shows on the kitchen screen.

**Status: demo.** Payments are simulated. No wallet is connected, no money moves, and the coin rates are fixed samples.

## Run it
Open `index.html` in a browser. No install or build step. Add `?table=7` to the address to set the table number.

Test: `node --test`

## What works
- Menu by category, cart and naira total
- USDT / BTC / ETH quote at checkout
- Kitchen view: Paid → Preparing → Served

## Not built yet
- Real payments through a licensed payment provider, verified on a server
- Live exchange rates
- Shared backend (orders are currently saved only in one browser)
- Restaurant login, menu editor, table QR codes

## Layout
`src/core.js` business logic · `src/app.js` screen logic · `src/style.css` styling · `test/` tests
