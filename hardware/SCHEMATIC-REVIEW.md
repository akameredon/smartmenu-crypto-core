# SmartMenu EVT-A schematic capture specification

**Status: schematic input specification, not a released schematic or PCB.** This document is the electrical handoff for a qualified hardware engineer to capture and review in KiCad/Altium. Do not order bare boards from this document alone.

## 1. Approved prototype architecture

ESP32-C3-MINI-1 module + TCA9535 16-bit I/O expander + ATECC608C secure element + OLED + MAX17048 fuel gauge + protected 1S cell + BQ24074 charger/power path + a separately selected 3.3V buck-boost regulator.

The membrane is eight independent normally-open switch contacts to ground. TCA9535 reads the eight keys and the normally-closed enclosure/tether tamper loop. Printed menu pages remain passive.

## 2. Signal/net table

| Net | Source | Destinations | Requirements |
|---|---|---|---|
| USB_5V | USB-C VBUS | BQ24074 IN, input protection | Staff-only service port; ESD and input protection |
| BAT+ | Protected 1S cell | BQ24074 BAT, MAX17048 BAT | Keyed connector, cell protection, NTC strategy |
| SYS_RAW | BQ24074 OUT | 3V3 buck-boost VIN | Variable system rail; do not connect directly to 3V3 devices |
| 3V3 | Buck-boost output | ESP32 3V3, TCA9535 VCC, ATECC608C VCC, OLED logic, MAX17048 VDD | Regulator sized for Wi-Fi transient current; local decoupling |
| GND | Battery/system return | All devices | Continuous ground reference; keep high-current loops compact |
| I2C_SDA | ESP32-C3 GPIO4 | TCA9535, ATECC608C, OLED, MAX17048 | 3V3 pull-up sized for total bus capacitance |
| I2C_SCL | ESP32-C3 GPIO5 | Same I2C devices | Start at 100 kHz; validate rise time and bus loading |
| KEY_1_N..KEY_6_N | Membrane | TCA9535 P0_0..P0_5 | Each switch shorts input to GND; 10 kΩ external pull-up to 3V3 |
| UNDO_N | Membrane | TCA9535 P0_6 | Same |
| SEND_N | Membrane | TCA9535 P0_7 | Same |
| TAMPER_NC | Normally-closed switch loop | TCA9535 P1_0 | Intact loop = GND/logic low; open = high; external pull-up |
| TCA_INT_N | TCA9535 INT | Optional MCU spare GPIO test pad | Open-drain; pull-up required if connected |
| UART_TX/RX | ESP32-C3 TXD0/RXD0 | Factory test pads | No exposed production debug header in customer enclosure |
| EN | ESP32-C3 EN | Reset network/test pad | Defined pull-up and reset timing per Espressif reference design |

## 3. I2C address plan

- TCA9535: strap A0/A1/A2 low for address 0x20.
- MAX17048: verify device address from current datasheet; expected address is 0x36, confirm before schematic release.
- OLED: verify the purchased module's address, commonly 0x3C or 0x3D.
- ATECC608C: address depends on device configuration/provisioning; record the configured address in factory traveller. Do not assume an unconfigured address.

Check the complete bus for address collisions. Fit one calculated set of pull-ups, not duplicate pull-ups on every breakout/module. Confirm total capacitance and rise-time at 100 kHz before raising bus speed.

## 4. Power tree

USB-C 5V -> input protection -> BQ24074 IN.
Protected 1-cell battery -> BQ24074 BAT.
BQ24074 OUT/SYS -> low-IQ 3.3V buck-boost -> 3V3 logic rail.

The BQ24074 is a linear 1-cell charger with dynamic power-path management. Select charge current only after the exact cell and pack data sheet are approved. Calculate worst-case linear dissipation as approximately (VIN - VBAT) x ICHG and verify IC thermal limits, PCB copper and enclosure temperature. Use the required battery temperature monitoring/TS network for the selected cell/pack. Do not bypass pack protection.

The buck-boost must tolerate the full system input range and support ESP32 Wi-Fi transmit bursts without rail collapse. Set a design target of at least 600 mA transient capability at 3.3V pending measured peak-current data; verify startup, load-step response, efficiency and quiescent current. This is a sizing target, not a selected part number.

USB-C sink implementation must include correct CC pull-downs and ESD protection. Service charging is staff-only. No charging port should imply the device is safe to operate while wet.

## 5. MCU pin decisions

Use GPIO4 as I2C_SDA and GPIO5 as I2C_SCL. Keep GPIO2, GPIO8 and GPIO9 out of user key circuits because boot-strapping behavior must not depend on a key being held during reset. Reserve GPIO18/19 for USB D-/D+ and do not assign them to the fuel gauge or tamper in this revision. The I/O expander avoids consuming those MCU pins.

Verify all assignments against the exact ESP32-C3-MINI-1 module datasheet and current Espressif hardware design guidelines before layout.

## 6. Secure-element provisioning

Select an ATECC608C orderable variant and approved configuration profile with Microchip or an authorised distributor before schematic release. The MCU must not be able to read/export private key material. Factory flow must:
1. Record device serial and secure-element identity.
2. Generate or provision a unique device credential.
3. Bind the credential to the restaurant/device registry.
4. Lock configuration zones as specified by the approved profile.
5. Verify challenge-response against the local hub.
6. Record provisioning result without logging secrets.

Do not substitute ATECC608B for a new design without a documented lifecycle/security exception; Microchip lists B as not recommended for new designs and recommends C.

## 7. PCB placement/routing constraints

- Place ESP32-C3-MINI-1 at a board edge; reproduce its antenna keep-out exactly. No copper, components, battery, metal tether anchor or display frame in the antenna zone.
- Prefer a 4-layer board with a continuous ground plane, subject to actual module layout guide and fabrication capability.
- Separate charger/battery high-current loops from RF and sensitive I2C.
- Place regulator input/output capacitors at the pins per selected regulator datasheet.
- Place decoupling at each IC supply pin.
- Keep I2C short and away from switching nodes and antenna feed.
- Add test pads for BAT+, SYS_RAW, 3V3, GND, EN, UART, SDA and SCL.
- Use keyed battery connector and mechanical strain relief.
- Protect USB-C VBUS/CC and accessible tether/tamper wiring against ESD.
- Add mounting holes and enclosure keep-outs before final component placement.
- Include a membrane FPC connector with mechanical retention and tail bend-radius control.

## 8. Schematic review checklist

- [ ] Exact manufacturer part numbers and footprints selected.
- [ ] ESP32 module reference design, EN/reset and antenna zone checked.
- [ ] I2C pull-up calculation and address scan completed.
- [ ] TCA9535 external pull-ups and input configuration documented.
- [ ] Tamper loop fail-state and power-up state reviewed.
- [ ] ATECC608C provisioning profile and I2C configuration confirmed.
- [ ] BQ24074 charge current, NTC network and thermal calculations reviewed.
- [ ] 3V3 regulator selected against Wi-Fi peak and measured load.
- [ ] Cell/pack safety, protection and connector polarity reviewed.
- [ ] USB-C CC/ESD and service-port isolation reviewed.
- [ ] Test points, factory programming and production debug lock defined.
- [ ] DRC/ERC clean and independent peer review signed.

## 9. Verification references

- Espressif ESP32-C3-MINI-1 datasheet and module reference schematic: https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf
- Microchip ATECC608C product and documentation: https://www.microchip.com/en-us/product/atecc608c
- TI BQ24074 product and datasheet: https://www.ti.com/product/BQ24074
- Analog Devices MAX17048 product and datasheet: https://www.analog.com/en/products/max17048.html

This specification is a controlled engineering starting point. A licensed/qualified engineer must produce and sign the actual schematic, PCB, battery safety review and target-market compliance file before fabrication or sale.