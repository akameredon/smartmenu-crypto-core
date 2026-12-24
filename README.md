# SmartMenu art cards

Paper order cards for lounges, hotels and restaurants. No phones.

## Print
- `print/order-cards.pdf`: 40 numbered cards (No. 0001–0040), 4 per A4 page, A6 each
- `print/boss-count-sheet.pdf`: one A4 sheet per day

Use art card (about 300gsm), print at 100% size, cut along the dotted lines and perforate the guest stub.

## Use
1. Waiter gives the guest a card, or shades it for them.
2. Waiter writes the total on the card and the stub. The guest keeps the stub.
3. Bar gives only what is shaded and signs "Given by".
4. Boss collects the cards, checks that no number is missing, and counts stock and money.

A cancelled card is crossed out and returned, never thrown away.

## Change food, prices or numbers
Edit `print/make_cards.py`, then run `python3 print/make_cards.py 41` to start at No. 0041.
Needs Python with Playwright and Chromium.

Food, prices and names are examples.
