# SmartMenu controller pin map — preliminary

Target module: ESP32-C3-MINI-1. GPIO assignments below are a proposal, not a released schematic. Check exact module pinout, strapping pins, flash connections, USB/JTAG and board routing before PCB layout.

| Function | Proposed GPIO | Notes |
|---|---:|---|
| Membrane K1 | GPIO0 | Active-low input, defined pull-up |
| Membrane K2 | GPIO1 | Active-low input |
| Membrane K3 | GPIO2 | Check boot-strapping constraints |
| Membrane K4 | GPIO3 | Active-low input |
| Membrane K5 | GPIO4 | Active-low input |
| Membrane K6 | GPIO5 | Active-low input |
| UNDO | GPIO6 | Active-low input |
| SEND | GPIO7 | Active-low input |
| OLED SDA | GPIO8 | I2C; verify module routing |
| OLED SCL | GPIO9 | I2C; verify module routing and boot implications |
| Tamper loop | GPIO10 | Normally-closed loop; bias and ESD protection required |
| Fuel gauge alert | Optional GPIO18 | Only if available on selected module and board |
| UART test | Board-specific | Expose test pads without conflicting with USB/JTAG/boot pins |

## Critical pinout gate
Do not send this table to PCB fabrication. Verify exact ESP32-C3 module datasheet and development-board variant. GPIO availability, strapping behavior, USB/JTAG and flash reservations differ by module/board. Engineer must approve final pin map and test-point map.

## Electrical rules
- Inputs need defined idle states; no floating GPIO.
- Use software debounce and suitable hardware conditioning for long membrane traces.
- Protect external/tether/service lines against ESD and transients.
- I2C pull-up voltage must match MCU I/O rail; verify OLED module pull-ups are not tied to 5 V.
- Confirm absolute maximum ratings and boot behavior before attaching membrane.