# SmartMenu controller pin map — revised schematic proposal

Target module: Espressif ESP32-C3-MINI-1. This revision removes individual button wiring from MCU GPIOs and uses a TCA9535 16-bit I2C expander. This reduces pin pressure and avoids using ESP32-C3 strapping pins for menu keys.

| ESP32-C3 signal | Connection | Notes |
|---|---|---|
| GPIO4 | I2C_SDA | Shared by TCA9535, ATECC608C, OLED and MAX17048; pull-ups to 3V3 only |
| GPIO5 | I2C_SCL | Shared I2C bus; start at 100 kHz until bus capacitance/timing verified |
| 3V3 | Logic rail | From reviewed low-IQ buck-boost regulator; decouple at each IC |
| GND | Common ground | Continuous reference plane; review return currents and RF layout |
| GPIO18/19 | Reserved | USB D-/D+ functions; do not allocate in this revision |
| GPIO0/1/2/3/6/7/8/9/10 | Reserved / test only | Avoid accidental strap or debug conflicts; allocate only after schematic review |
| EN | Reset/power enable | Defined pull-up and reset network per Espressif reference design; never float |
| TXD0/RXD0 | Factory test pads | UART programming/logging; access controlled in production |

## TCA9535 expander map
Address strap A0=A1=A2=GND for 7-bit address 0x20. Confirm no address conflict with actual display module and other bus devices.

| TCA9535 pin | Signal | Circuit |
|---|---|---|
| P0_0 | KEY_1_N | 10 kΩ pull-up to 3V3; membrane contact shorts to GND |
| P0_1 | KEY_2_N | Same |
| P0_2 | KEY_3_N | Same |
| P0_3 | KEY_4_N | Same |
| P0_4 | KEY_5_N | Same |
| P0_5 | KEY_6_N | Same |
| P0_6 | UNDO_N | Same |
| P0_7 | SEND_N | Same |
| P1_0 | TAMPER_NC | Normally-closed loop to GND when intact; open/high indicates tamper |
| P1_1..P1_7 | Spare/service | Leave with defined pull states; do not expose undocumented controls |
| INT | MCU spare GPIO / optional | Open-drain interrupt; optional for prototype, add pull-up if used |

## I2C devices
- TCA9535: address 0x20 when A0/A1/A2 are grounded.
- ATECC608C: address/configuration depends on provisioned part; set and record at factory. Do not assume an unconfigured default.
- OLED: confirm address and voltage compatibility for the purchased module.
- MAX17048: verify address against current datasheet and check for collisions.

## Electrical requirements
- External 10 kΩ pull-ups on each key/tamper input; TCA9535 has no per-pin pull-up assumed here.
- I2C pull-ups sized from total bus capacitance and sink capability; do not blindly fit pull-ups on every module.
- Use 3.3V logic throughout. No 5V pull-up may reach ESP32-C3 pins.
- Fit local decoupling at every IC and protect USB-C/tether interfaces against ESD.
- Verify GPIO4/GPIO5 availability on exact module and all boot/USB/debug constraints against the current datasheet before layout.
- This is a schematic proposal, not fabrication authorization.