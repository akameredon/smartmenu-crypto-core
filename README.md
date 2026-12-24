# SmartMenu

SmartMenu is a low-friction printed restaurant menu with integrated tactile selection buttons and a local restaurant hub. Guests need no phone, app, QR code, mobile data or internet connection.

## Existing printable-card workflow
The original paper order-card prototype is preserved in print/. It remains a separate low-cost fallback, not the electronic menu.

## Electronic menu security foundation
- Per-device identity bound to one restaurant.
- One-time challenge-response authentication.
- Hub-side revocation for missing or stolen menus.
- Tamper latch requiring owner-authorised service to clear.
- Fail-closed menu gate when authenticated hub heartbeats expire.
- HMAC-authenticated order packets, monotonic counters and duplicate order-ID rejection.
- Standard-library automated tests.

Run tests with: cd security && python3 -m unittest -v

## Electronic hardware prototype package
The hardware/ folder now contains the prototype system design, preliminary component BOM, proposed pin map, power-budget measurement plan, manufacturing/test gates and an ESP32-C3 firmware scaffold. The selected prototype direction is a fixed electronic spine with passive printed pages, membrane keys, OLED, staff-serviceable protected battery, secure element and local Wi-Fi to the hub.

## Important boundary
The Python security core is a reference model, not production firmware. The embedded scaffold is not yet connected to authenticated Wi-Fi, the secure element, durable order storage or a working hub. The hardware files are not a released schematic or PCB fabrication package. Production requires engineer-reviewed schematic/layout, per-device secure-element provisioning, signed firmware, a regulator-approved radio, battery/charger validation and physical testing.

Without an authenticated hub, electronic ordering locks. Printed text remains readable; no system can remotely erase ink from a stolen paper menu. A powered-off menu cannot be live-tracked without a separate tracker, intentionally excluded from the low-cost first prototype.

See docs/SECURITY-AND-HARDWARE-PLAN.md and hardware/README.md.