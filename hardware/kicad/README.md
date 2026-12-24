# SmartMenu EVT-A — KiCad engineering source

This directory contains the first editable KiCad design artifact and its accompanying connectivity contract.

## Open

Open `SmartMenu_EVT-A.kicad_sch` in KiCad 9 or a compatible newer release. It is an **A3 block-level electrical architecture schematic** showing the selected functional blocks and unresolved power/RF boundaries.

## Important status

This is a real KiCad schematic document, but it is **not yet a pin-to-pin circuit schematic and is not released for fabrication**. The CSV is an engineering net contract, not a KiCad-generated netlist. It must be reconciled against the exact manufacturer datasheets and package variants before schematic capture is considered complete.

## EVT-A architecture

- ESP32-C3-MINI-1 local Wi-Fi controller.
- TCA9535 at I²C address 0x20 for eight keys and tamper input.
- ATECC608C secure element.
- 128×64 I²C OLED.
- MAX17048 fuel gauge.
- BQ24074 1-cell power-path charger.
- Protected 1S 18650 cell with temperature monitoring.
- 3.3 V buck-boost regulator is deliberately **not selected**. It must be chosen after measuring Wi-Fi burst current, OLED load, cold-start and low-battery behavior.

## Before PCB release

1. Freeze exact manufacturer part numbers, package suffixes and approved footprints.
2. Confirm ESP32 module pin numbering and antenna keepout against the current Espressif datasheet.
3. Confirm TCA9535, ATECC608C, BQ24074 and MAX17048 pinouts/package variants.
4. Calculate I²C pull-ups, bus capacitance and power sequencing.
5. Add USB-C CC resistors, ESD protection, battery NTC/pack protection, charge-current and thermal calculations.
6. Complete ERC, PCB DRC, RF layout review, battery safety review and design-for-assembly review.
7. Route and verify all nets; generate Gerbers, drill files, BOM and centroid/PnP files only after DRC is clean.

No Gerbers or drill files are included because an unrouted block architecture is not a manufacturable board.
