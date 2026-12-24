# SmartMenu

Art-card ordering for lounges, hotels and restaurants, made for a waiter's phone.

**Status: demo.** Orders and card money are saved in one browser only. There are no logins, so it must not be used with real money.

## How it works
1. **Waiter:** tap your name, the guest's card, the food, then PAY.
2. **Bar:** give only what is on the list, then tap Given.
3. **Guest:** tap your card to see your money and what you bought.
4. **Boss:** see each waiter's sales, cash and cancels, then count the stock to find what is missing.

## Run it
Open `index.html`. No install or build step. Test with `node --test`.

## Before real use
- Shared server so every phone sees the same data
- Staff PINs and separate access for waiter, bar and boss
- Printed cards with secure QR or NFC
- Verified payments (card, transfer, crypto) through a licensed provider

## Layout
`src/core.js` rules · `src/app.js` screens · `src/style.css` look · `test/` tests
