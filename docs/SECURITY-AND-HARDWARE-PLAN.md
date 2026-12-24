# SmartMenu theft protection and hardware acceptance plan

## Core rule
Assume menus may be stolen, copied, opened, damaged or taken home. Protect electronic ordering without customer accounts, phones, GPS, SIM subscriptions or internet.

## Device-to-hub protocol
1. Provision each menu with a unique device ID, restaurant ID and random 256-bit secret.
2. Store the secret in a secure element; never print, log or expose it through diagnostics.
3. Hub sends a fresh unpredictable challenge. Menu proves possession with HMAC-SHA-256; challenges are single-use.
4. Hub accepts only registered, non-revoked, non-tamper-locked devices assigned to that restaurant.
5. Orders include unique order ID, monotonic device counter and authenticated payload. Reject altered payloads, stale counters and duplicate IDs.
6. Persist order, counter and deduplication key atomically before acknowledging. Menu displays “Sent” only after durable hub acknowledgement.
7. Menu requires a fresh authenticated hub heartbeat. On timeout, electronic ordering locks and display says “Restaurant connection unavailable”.
8. Revocation is stored durably at the hub and applied before another order is accepted.

## Theft response
| Event | Required response |
|---|---|
| Menu taken home | Hub heartbeat expires; electronic ordering locks |
| Paired to another restaurant | Restaurant binding fails |
| Staff takes it | Same hub-bound lock; closing inventory marks overdue |
| Tether cut/enclosure opened | Tamper input latches locally and reports on reconnect |
| Powered off | Hub marks heartbeat overdue; restart requires fresh authentication |
| Reported stolen | Owner revokes device identity |
| Recorded order replayed | Challenge, counter and order-ID checks reject replay |
| Destroyed | Report missing and revoke; do not claim remote tracking |

A disconnected tamper event cannot be reported immediately. Store it in non-volatile memory and report on reconnect. A determined attacker can destroy the board or battery; do not promise invulnerability.

## Low-cost physical protection
1. Discreet short tether or locking table dock, tested for comfort and emergency release.
2. Enclosure-open/tether-removal switch with latched event.
3. Serviceable enclosure and staff-replaceable battery.
4. No GPS/SIM tracker in prototype one. A tether is a deterrent, not a guarantee; check child safety, sharp edges, cleaning and emergency release.

## Simple guest experience
- Press food item to add; press again to increase quantity.
- One UNDO control; one SEND ORDER control.
- Small display shows basket, total and sending/confirmed status.
- No customer login, QR, NFC, phone or payment entry.
- Never show “Order confirmed” before durable hub acknowledgement.

## Prototype hardware
- Printed PET/PC overlay, sealed membrane switch stack and tactile domes.
- Low-power MCU, non-volatile storage and secure element.
- Low-power display; staff-replaceable battery with protection and low-battery warning.
- Radio selected only after target-country frequency, power, coexistence and certification review. Do not assume 433.92 MHz is approved.
- Local hub with durable database, backup power and LAN interfaces for kitchen, cashier and owner.

## Open page-hinge decision
Manufacturer compares (A) flex circuits through moving pages with protected hinge versus (B) fixed electronic spine/control strip and mechanically indexed printed pages. Test page-turn endurance, spills, drops, cleaning and repair. Do not assume a paper hinge can carry a repeatedly flexed circuit.

## Acceptance tests
### Security
- Unknown device, wrong restaurant, wrong proof and reused challenge rejected.
- Revoked device cannot authenticate or order.
- Tamper latch blocks ordering and requires owner authorisation to clear.
- Altered payload, replayed counter and duplicate order ID rejected.
- Hub restart preserves revocations, counters and deduplication records.
- Expired heartbeat locks ordering; reconnection requires fresh authentication.

### Reliability and usability
- 100 consecutive orders with no loss, duplicate or misprice.
- Concurrent menus cannot cross-assign tables.
- Range tested at all tables and restaurant boundary during busy service.
- Menu and hub power-loss recovery tested.
- First-time customer can select, undo and send without coaching.
- Battery life measured against declared duty cycle; no unmeasured lifetime claims.
- Tether, tamper switch, spill cleaning and battery service tested.

### Operations
- Owner can register, disable, revoke and replace a menu.
- Closing report lists present, overdue, tampered, revoked and maintenance devices.
- Staff maintenance mode is role-restricted and audited.
- Confirmed orders retain original price snapshots.

## Production cautions
- No universal/default key shared across menus.
- No plaintext secrets in ordinary flash if secure element is feasible.
- Radio signal strength is not proof of exact location.
- Heartbeats are not GPS tracking.
- Never acknowledge before durable order storage.
- Require signed firmware, rollback plan and documented factory key provisioning.
- Obtain independent security review before commercial deployment.
