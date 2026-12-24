# SmartMenu electronic hardware — Prototype 1

This folder defines the EVT-A electronic prototype direction: a fixed electronic spine with passive printed pages and an eight-zone tactile membrane. No flex circuits cross page hinges.

## Current prototype decisions
- 4–6 printed pages, 8–12 menu items, 2 categories.
- Eight membrane controls: six item keys, UNDO and SEND.
- ESP32-C3-MINI-1 module with local 2.4 GHz Wi-Fi to the restaurant hub.
- TI TCA9535 I2C expander for eight keys and the tamper loop.
- Microchip ATECC608C secure element (not the older ATECC608B for a new design).
- 1.3-inch 128x64 I2C OLED.
- Protected, staff-replaceable single-cell 18650 battery, BQ24074 charger/power path and a separately selected 3.3V buck-boost regulator.
- MAX17048 fuel gauge.
- Staff-only USB-C service charging; no GPS or SIM in prototype one.

## Architecture
Printed PET/PC overlay -> sealed membrane switch/FPC -> TCA9535 input expander -> fixed spine PCB -> ESP32-C3 -> local Wi-Fi hub. Shared I2C bus connects expander, secure element, OLED and fuel gauge. Power path is USB-C/BQ24074 or protected cell/BQ24074 -> system rail -> 3.3V buck-boost -> logic.

## Engineering files
- SYSTEM-DESIGN.md: architecture and electrical decisions.
- BOM-PRELIMINARY.csv: candidate components and engineering gates.
- PIN-MAP.md: revised MCU and expander pin allocation.
- SCHEMATIC-REVIEW.md: electrical net and schematic-capture handoff.
- POWER-BUDGET.md: measurement model; no untested runtime claim.
- MANUFACTURING-AND-TEST.md: prototype build and acceptance gates.
- firmware/: PlatformIO firmware scaffold using the I2C input expander.

## Status boundary
This is a schematic-capture specification and firmware scaffold, not an actual KiCad schematic, PCB layout, Gerber package or assembled device. A qualified electronics engineer must capture and peer-review the schematic, select the exact regulator/cell/secure-element configuration, complete PCB layout, antenna and thermal review, DFM/DFT and target-market regulatory review before fabrication.

The firmware scaffold still needs authenticated Wi-Fi, secure-element integration, durable order queue/ACK, hub protocol, battery management and signed update implementation. It has not been reported as compiled or tested on physical hardware.

## Release gates
1. Engineer-reviewed schematic and PCB layout.
2. Battery cell and charger validated as a matched system.
3. Secure-element provisioning and firmware security reviewed.
4. Hub protocol passes replay, duplicate, disconnect and power-loss tests.
5. Physical samples pass spill, drop, tether, switch-life and battery-service tests.
6. Target-country radio, EMC, battery transport and product-safety review.

A repository build is not proof that a physical device is manufactured or production-ready.