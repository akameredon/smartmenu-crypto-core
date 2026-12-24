# SmartMenu electronic system design — Prototype 1

## Guest and staff experience
Guest presses an item key to add one; pressing it again increases quantity. UNDO reverses the most recent unconfirmed change. SEND transmits the basket. The display must never say confirmed until the local hub durably acknowledges. No guest login, phone, QR, NFC, internet or payment entry. Staff assign the menu ID to a table before placing it.

## Physical construction
Use a fixed, sealed electronic spine with a replaceable membrane overlay. Printed pages are passive and carry no conductors across a moving hinge. This avoids flex fatigue. Start with a compact 4–6 page booklet/card. Membrane supplier must provide overlay material, circuit construction, spacer stack, dome type, tail stiffener, connector pitch, contact resistance, actuation force, bounce, cycle life and spill limitations.

## Controller and radio
Use Espressif ESP32-C3-MINI-1 as the prototype controller with 2.4 GHz Wi-Fi to a dedicated restaurant LAN/VLAN and local hub. Internet is not part of the order path. Disable BLE in normal operation unless controlled service requires it. Respect the module antenna keep-out and reference layout; validate range and coexistence in the final enclosure. A future sub-GHz design requires a separate gateway and target-country frequency/power validation.

## Input architecture
The MCU uses GPIO4/GPIO5 for one 3.3V I2C bus. A TI TCA9535 16-bit expander reads six item keys, UNDO, SEND and the normally-closed tamper loop. Each membrane key is an independent contact to ground with a defined external pull-up. This avoids routing eight separate button signals into MCU strapping/debug pins. OLED, MAX17048 and ATECC608C share the I2C bus only after address, capacitance and timing checks. Start at 100 kHz for prototype validation.

## Secure element
Use Microchip ATECC608C for a new design; do not select ATECC608B because Microchip marks B NRND and recommends C for new designs. Confirm exact suffix/package and choose TrustCUSTOM or TrustFLEX provisioning profile with Microchip/distributor. Generate unique device credentials in controlled factory provisioning. Private key material must not be exported. Hub enrollment binds device ID to restaurant ID. Never use a universal fleet key.

## Display and controls
Prototype display: 1.3-inch monochrome 128x64 SSD1306-compatible I2C OLED module. Qualify brightness, viewing angle, lifetime, temperature and sleep current. Firmware dims/sleeps after inactivity and wakes on key press. Eight controls remain: six item keys, UNDO and SEND. No hidden gestures.

## Power architecture
Use one protected 1-cell Li-ion 18650 pack in a secured staff-serviceable compartment. Candidate charger/power-path IC: TI BQ24074. It is a 1-cell linear charger with dynamic power path; calculate charge current, thermal rise and enclosure temperature from the selected input and battery. The system rail is not assumed to be a regulated 3.3V output: add a low-quiescent-current 3.3V buck-boost regulator sized for ESP32 Wi-Fi peak current and the actual load profile. Candidate fuel gauge: MAX17048. Include input protection, cell temperature monitoring where required by the cell/charger design, undervoltage handling and safe cutoff. No exposed cell contacts. Guests cannot access the battery door. Staff charge/replace at a service station.

## Tamper and theft controls
- Normally-closed enclosure/tether loop input through TCA9535 with external pull-up and ESD-aware routing.
- Tamper event persists in nonvolatile storage and clears only through authenticated owner/technician service.
- Short tether or dock with safe emergency release; test child safety, trip risk and cleaning.
- A disconnected/offline tamper event cannot be reported until reconnect.
- No GPS/SIM tracking in prototype one. Heartbeat expiry is a security lock, not location tracking.

## PCB layout requirements
Use a 4-layer PCB as the preferred starting point, subject to engineering review. Place ESP32-C3 module at a board edge with its antenna keep-out respected and no copper/components in the specified zone. Keep switching/charger noise and battery current loops away from the antenna and I2C. Use a continuous ground reference, short I2C routes, local decoupling, ESD protection on USB-C and tether interfaces, test pads for rails/reset/UART/I2C, keyed battery connector and strain relief. Final stack-up, copper, clearances and thermal layout must follow module and IC datasheets.

## Hub interface contract
Menu sends protocol version, device ID, menu version, table assignment token, monotonic counter, unique order UUID, item IDs/quantities and authenticated integrity tag. Hub checks registration, revocation, tamper, table assignment, menu version, prices and replay state. Hub atomically persists order, counter and deduplication record before ACK. If ACK is lost, retry the same UUID; hub returns the original result, not a second order. Hub owns authoritative prices; confirmed orders retain immutable price snapshots. If menu catalogue is stale, refresh before send.

## Known limits
Wi-Fi range and battery runtime are unknown until measured in the actual restaurant. Component proposals are not a certified product. Exact secure-element configuration, regulator, battery cell, charger values and PCB layout require engineer review and supplier datasheets. Do not represent the prototype as theft-proof, waterproof or commercially certified.