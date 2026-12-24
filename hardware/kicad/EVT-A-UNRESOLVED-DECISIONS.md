# EVT-A Unresolved Electrical Decisions

These items must not be fabricated or purchased until the listed engineering information is supplied. They are intentionally not guessed.

## Protected battery pack
- Exact pack manufacturer, model, capacity and protection-circuit MPN are unresolved.
- The BQ24074 charge current, ILIM/ISET resistors, TS network and thermal limits depend on the selected pack.
- R7/R8 at 1.78 kOhm are provisional 500 mA targets only and require review against the exact charger datasheet and pack limits.

## OLED module
- Exact 128x64 I2C module MPN, voltage compatibility, address and 4-pin pinout are unresolved.
- The schematic uses J3 only as a module interface placeholder.

## Membrane and tamper hardware
- Membrane FPC pitch, pin count, tail stiffener, connector and pinout require supplier drawings.
- Tether/enclosure normally-closed switch MPN and connector footprint require supplier/mechanical drawings.

## 3.3 V regulator
- TPS63060DSCR is selected for the 3.3 V buck-boost role.
- XAL4020-222ME is a candidate 2.2 uH inductor; its saturation current and TPS63060 datasheet recommendation require load-measurement validation.
- R10/R11 set approximately 3.3 V; final divider tolerance, ripple, startup and transient behavior require prototype measurement.
