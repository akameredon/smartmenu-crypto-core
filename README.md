# SmartMenu

SmartMenu is a low-friction printed restaurant menu with integrated tactile selection buttons and a local restaurant hub. Guests need no phone, app, QR code, mobile data or internet connection.

## Existing printable-card workflow
The original paper order-card prototype is preserved in `print/`. It remains a separate low-cost fallback, not the electronic menu.

## Electronic menu security foundation
- Per-device identity bound to one restaurant.
- One-time challenge-response authentication.
- Hub-side revocation for missing or stolen menus.
- Tamper latch requiring owner-authorised service to clear.
- Fail-closed menu gate when authenticated hub heartbeats expire.
- HMAC-authenticated order packets, monotonic counters and duplicate order-ID rejection.
- Standard-library automated tests.

Run tests:
```sh
cd security && python3 -m unittest -v
```

## Important boundary
This is an executable reference security core, not production-ready embedded firmware or a complete POS. It does not yet drive a radio, switch matrix, display, battery monitor, tether sensor or physical secure element. Production devices need per-device keys in a secure element, signed firmware and a regulator-approved radio. The hub must persist revocations, counters and accepted order IDs before acknowledging orders.

Without an authenticated hub, electronic ordering locks. Printed text remains readable; no system can remotely erase ink from a stolen paper menu. A powered-off menu cannot be live-tracked without a separate tracker, intentionally excluded from the low-cost first prototype.

See `docs/SECURITY-AND-HARDWARE-PLAN.md` for the engineering plan and acceptance checklist.
