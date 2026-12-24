# SmartMenu electronic system design — Prototype 1

## Guest and staff experience
Guest presses an item key to add one; pressing it again increases quantity. UNDO reverses the most recent unconfirmed change. SEND transmits the basket. The display must never say confirmed until the local hub durably acknowledges. No guest login, phone, QR, NFC, internet or payment entry. Staff assign the menu ID to a table before placing it.

## Physical construction
Use a fixed, sealed electronic spine with a replaceable membrane overlay. Printed pages are passive and carry no conductors across a moving hinge. This avoids flex fatigue. Start with a compact 4–6 page booklet/card. Membrane supplier must provide overlay material, circuit construction, spacer stack, dome type, tail stiffener, connector pitch, contact resistance, actuation force, bounce, cycle life and spill limitations.

## Controller and radio
Candidate MCU: ESP32-C3 module with integrated 2.4 GHz Wi-Fi/BLE. Prototype uses Wi-Fi on a dedicated restaurant LAN/VLAN to a local hub. Internet is not part of the order path. Disable BLE in normal operation unless a controlled service procedure needs it. This is a prototype transport choice; range, coexistence and power must be measured. A future sub-GHz design requires a separate gateway and target-country frequency/power validation. Do not assume one frequency is legal everywhere.

Use TLS or an independently reviewed authenticated protocol. Each menu has unique identity bound to one restaurant. Use secure-element-backed authentication and message integrity. Assess secure boot and flash encryption on the selected MCU alongside the secure element; neither replaces the other.

## Secure element
Candidate: Microchip ATECC608B family. Confirm exact suffix, package, supported library and provisioning flow at schematic freeze. Generate unique per-device credentials during controlled factory provisioning. Private key material must not be exported. Hub enrollment binds device ID to restaurant ID. Never use a universal fleet key.

## Display and controls
Prototype display: 1.3-inch monochrome 128x64 SSD1306-compatible I2C OLED module. Qualify brightness, viewing angle, lifetime, temperature and sleep current before production. Firmware dims/sleeps after inactivity and wakes on key press.

Eight zones: six item keys, UNDO, SEND. Do not add hidden gestures. Test whether SEND should be a single press with visible pending state or a review-then-send interaction; choose from observed usability tests, not assumption.

## Power
One protected 1-cell Li-ion 18650 pack in a secured, staff-serviceable compartment. Cell must be traceable and have documented protection. Candidate charger/power-path family: TI BQ2407x or reviewed equivalent. Engineer must select exact variant, calculate thermal/current limits and review the current datasheet. Include input protection, reverse-polarity/short protection, battery gauge, low-voltage warning and safe cutoff. No exposed cell contacts. Guests cannot access battery door. Staff replace/charge at a service station. Brownout must not corrupt queued or acknowledged orders.

## Tamper and theft controls
- Normally-closed enclosure/tether loop switch with defined bias and debounce.
- Tamper event persists in nonvolatile storage and clears only through authenticated owner/technician service.
- Short tether or dock with safe emergency release; test child safety, trip risk and cleaning.
- A disconnected/offline tamper event cannot be reported until reconnect.
- No GPS/SIM tracking in prototype one. Heartbeat expiry is a security lock, not location tracking.

## Board partition and layout review
Prototype can use one controller PCB plus a separate membrane tail. PCB review must cover antenna keep-out/ground plane, battery current path and thermal rise, ESD on exposed lines, I2C pull-ups, test pads, keyed battery connector, strain relief, enclosure ingress and condensation. Provisioning pads must be disabled/locked after factory setup. Verify every GPIO against the exact module datasheet before routing.

## Hub interface contract
Menu sends protocol version, device ID, menu version, table assignment token, monotonic counter, unique order UUID, item IDs/quantities and authenticated integrity tag. Hub checks registration, revocation, tamper, table assignment, menu version, prices and replay state. Hub atomically persists order, counter and deduplication record before ACK. If ACK is lost, retry the same UUID; hub returns the original result, not a second order. Hub owns authoritative prices; confirmed orders retain immutable price snapshots. If menu catalogue is stale, refresh before send.

## Known limits
Wi-Fi range and battery runtime are unknown until measured in the actual restaurant. Component proposals are not a certified product. Secure-element suffix, antenna, cell, charger and PCB layout require engineer review and supplier datasheets. Do not represent the prototype as theft-proof, waterproof or commercially certified.