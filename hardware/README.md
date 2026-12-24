# SmartMenu electronic hardware — Prototype 1

This folder defines the first electronic prototype direction. It uses a fixed electronic spine with passive printed pages. No flex circuits cross page hinges.

## Prototype decisions
- 4–6 printed pages, 8–12 menu items, 2 categories.
- Eight sealed tactile membrane zones: six item keys, UNDO and SEND.
- Fixed spine contains controller, display, battery, antenna and tamper sensor.
- ESP32-C3 module with 2.4 GHz Wi-Fi on an isolated local restaurant LAN. Internet is not required for ordering.
- ATECC608B-family secure element for unique per-device credentials.
- 1.3-inch 128x64 I2C OLED for basket, total and status.
- Protected, staff-replaceable single-cell 18650 battery; staff-only USB-C service charging.
- Enclosure-open/tether-loop tamper input. No GPS or SIM in prototype one.

## Architecture
Printed PET/PC overlay -> sealed membrane switch/FPC -> fixed spine PCB -> ESP32-C3 -> local Wi-Fi hub. The PCB also connects the secure element, OLED, fuel gauge, protected battery/charger and tamper loop.

## Engineering status
The repository now contains an electrical architecture, preliminary BOM, pin map, power budget, manufacturing/test gates and firmware scaffold. This is not yet a released PCB fabrication package. A qualified electronics engineer must complete and review schematic capture, PCB layout, antenna keep-out, battery/charger calculations, DFM/DFT and target-market regulatory review before boards are ordered.

## Files
- SYSTEM-DESIGN.md: system and electrical decisions.
- BOM-PRELIMINARY.csv: candidate components and gates.
- PIN-MAP.md: proposed GPIO assignments.
- POWER-BUDGET.md: measurement model; no untested runtime claim.
- MANUFACTURING-AND-TEST.md: build and acceptance gates.
- firmware/: PlatformIO controller scaffold.

## Release gates
1. Engineer-reviewed schematic and PCB layout.
2. Battery cell and charger validated as a matched system.
3. Secure-element integration; no production secret in source or ordinary flash.
4. Hub protocol passes replay, duplicate, disconnect and power-loss tests.
5. Physical samples pass spill, drop, tether, switch-life and battery-service tests.
6. Target-country radio, EMC, battery transport and product-safety review.

A repository build is not proof that a physical device is manufactured or production-ready.