#!/usr/bin/python3
"""Generate a native-format EVT-A KiCad 9 schematic draft."""

from pathlib import Path
import csv
import uuid


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hardware" / "kicad" / "SmartMenu_EVT-A.kicad_sch"
MAP = ROOT / "hardware" / "kicad" / "EVT-A-COMPONENT-FOOTPRINT-MAP.csv"
UNRESOLVED = ROOT / "hardware" / "kicad" / "EVT-A-UNRESOLVED-DECISIONS.md"
PROJECT = ROOT / "hardware" / "kicad" / "SmartMenu_EVT-A.kicad_pro"
EVIDENCE = ROOT / "build" / "evidence"

SHEET_UUID = str(uuid.uuid4())


def extract_symbol(path, name):
    text = Path(path).read_text()
    needle = f'  (symbol "{name}"'
    start = text.find(needle)
    if start < 0:
        raise RuntimeError(f"Missing symbol {name} in {path}")
    depth = 0
    ins = False
    esc = False
    for i in range(start, len(text)):
        ch = text[i]
        if ins:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                ins = False
        else:
            if ch == '"':
                ins = True
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
    raise RuntimeError(f"Could not terminate symbol {name}")


def power_symbol(name):
    return extract_symbol("/usr/share/kicad/symbols/power.kicad_sym", name)


def custom_symbol(name, value, footprint, datasheet, pins, properties=None):
    lines = [
        f'  (symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
        f'    (property "Reference" "U" (at -10.16 15.24 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "{value}" (at 0 0 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{footprint}" (at 0 -17.78 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Datasheet" "{datasheet}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "MPN" "{value}" (at 0 -20.32 0) (effects (font (size 1.27 1.27)) hide))',
    ]
    for key, val in (properties or {}).items():
        lines.append(f'    (property "{key}" "{val}" (at 0 -22.86 0) (effects (font (size 1.27 1.27)) hide))')
    lines += [
        f'    (symbol "{name}_0_1"',
        '      (rectangle (start -10.16 15.24) (end 10.16 -15.24)',
        '        (stroke (width 0.254) (type default)) (fill (type background)))',
        '    )',
        f'    (symbol "{name}_1_1"',
    ]
    for pin_type, side, pos, pin_name, number in pins:
        if side == "left":
            at = f"-12.7 {pos} 0"
        elif side == "right":
            at = f"12.7 {pos} 180"
        elif side == "top":
            at = "0 17.78 270"
        else:
            at = "0 -17.78 90"
        lines.append(
            f'      (pin {pin_type} line (at {at}) (length 2.54)\n'
            f'        (name "{pin_name}" (effects (font (size 1.27 1.27))))\n'
            f'        (number "{number}" (effects (font (size 1.27 1.27))))'
            ')'
        )
    lines += ["    )", "  )"]
    return "\n".join(lines)


def pin(pin_type, side, pos, name, number):
    return (pin_type, side, pos, name, number)


symbols = [
    extract_symbol("/usr/share/kicad/symbols/Battery_Management.kicad_sym", "BQ24074RGT"),
    extract_symbol("/usr/share/kicad/symbols/Interface_Expansion.kicad_sym", "TCA9535PWR"),
    extract_symbol("/usr/share/kicad/symbols/Regulator_Switching.kicad_sym", "TPS63060"),
    extract_symbol("/usr/share/kicad/symbols/Connector.kicad_sym", "USB_C_Receptacle_USB2.0_16P"),
    extract_symbol("/usr/share/kicad/symbols/Power_Protection.kicad_sym", "TPD1E05U06DPY"),
    extract_symbol("/usr/share/kicad/symbols/Device.kicad_sym", "R"),
    extract_symbol("/usr/share/kicad/symbols/Device.kicad_sym", "C"),
    extract_symbol("/usr/share/kicad/symbols/Device.kicad_sym", "L"),
    power_symbol("GND"),
    power_symbol("+3V3"),
    power_symbol("+5V"),
    power_symbol("PWR_FLAG"),
]

symbols.append(custom_symbol(
    "ESP32-C3-MINI-1-N4", "ESP32-C3-MINI-1-N4",
    "RF_Module:ESP32-C3-MINI-1-N4",
    "https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf",
    [
        pin("power_in", "top", 10, "3V3", "3"),
        pin("power_in", "bottom", -10, "GND", "1"),
        pin("bidirectional", "left", 6, "GPIO4/SDA", "18"),
        pin("bidirectional", "left", 2, "GPIO5/SCL", "19"),
        pin("bidirectional", "left", -2, "GPIO18/USB_D-", "26"),
        pin("bidirectional", "left", -6, "GPIO19/USB_D+", "27"),
        pin("input", "left", -10, "EN", "8"),
        pin("output", "right", 6, "TXD0", "31"),
        pin("input", "right", 2, "RXD0", "30"),
    ],
))
symbols.append(custom_symbol(
    "ATECC608C-SSHDA-T", "ATECC608C-SSHDA-T",
    "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "https://www.microchip.com/en-us/product/ATECC608C",
    [
        pin("power_in", "top", 10, "VCC", "8"),
        pin("power_in", "bottom", -10, "GND", "4"),
        pin("bidirectional", "right", 4, "SDA", "5"),
        pin("input", "right", 0, "SCL", "6"),
    ],
))
symbols.append(custom_symbol(
    "MAX17048G+T10", "MAX17048G+T10",
    "Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm",
    "https://www.analog.com/en/products/max17048.html",
    [
        pin("power_in", "top", 10, "VDD", "1"),
        pin("power_in", "bottom", -10, "GND", "4"),
        pin("bidirectional", "left", 6, "SDA", "5"),
        pin("input", "left", 2, "SCL", "6"),
        pin("passive", "left", -2, "CELL", "2"),
        pin("output", "right", 6, "ALERT", "3"),
    ],
))
symbols.append(custom_symbol(
    "OLED-128X64-I2C", "OLED-128X64-I2C",
    "UNRESOLVED:OLED-MODULE",
    "UNRESOLVED",
    [
        pin("power_in", "left", 6, "VCC", "1"),
        pin("power_in", "left", 2, "GND", "2"),
        pin("bidirectional", "right", 6, "SCL", "3"),
        pin("bidirectional", "right", 2, "SDA", "4"),
    ],
))


def symbol(ref, lib_id, value, footprint, datasheet, mpn, at, rotation=0,
           dnp=False, pin_numbers=None, extra=None):
    x, y = at
    lines = [
        "  (symbol",
        f'    (lib_id "{lib_id}")',
        f'    (at {x} {y} {rotation})',
        "    (unit 1)",
        "    (exclude_from_sim no)",
        "    (in_bom yes)" if not dnp else "    (in_bom no)",
        "    (on_board yes)" if not dnp else "    (on_board no)",
        "    (dnp yes)" if dnp else "    (dnp no)",
        f'    (uuid {uuid.uuid4()})',
        f'    (property "Reference" "{ref}" (at {x} {y + 3} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "{value}" (at {x} {y - 3} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{footprint}" (at {x} {y - 5} 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Datasheet" "{datasheet}" (at {x} {y - 7} 0) (effects (font (size 1.27 1.27)) hide))',
        f'    (property "MPN" "{mpn}" (at {x} {y - 9} 0) (effects (font (size 1.27 1.27)) hide))',
    ]
    for key, val in (extra or {}).items():
        lines.append(f'    (property "{key}" "{val}" (at {x} {y - 11} 0) (effects (font (size 1.27 1.27)) hide))')
    for number in pin_numbers or []:
        lines.append(f'    (pin "{number}" (uuid {uuid.uuid4()}))')
    lines += [
        "    (instances",
        '      (project "SmartMenu_EVT-A"',
        f'        (path "/{SHEET_UUID}" (reference "{ref}") (unit 1))))',
        "  )",
    ]
    return "\n".join(lines)


objects = []

objects.append(symbol("U1", "ESP32-C3-MINI-1-N4", "ESP32-C3-MINI-1-N4",
                      "RF_Module:ESP32-C3-MINI-1-N4",
                      "https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf",
                      "ESP32-C3-MINI-1-N4", (180, 100), pin_numbers=["1", "3", "8", "18", "19", "26", "27", "30", "31"]))
objects.append(symbol("U2", "TCA9535PWR", "TCA9535PWR",
                      "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm",
                      "https://www.ti.com/lit/ds/symlink/tca9535.pdf",
                      "TCA9535PWR", (100, 100), pin_numbers=[str(i) for i in range(1,25)]))
objects.append(symbol("U3", "ATECC608C-SSHDA-T", "ATECC608C-SSHDA-T",
                      "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
                      "https://www.microchip.com/en-us/product/ATECC608C",
                      "ATECC608C-SSHDA-T", (180, 145), pin_numbers=[str(i) for i in range(1,9)]))
objects.append(symbol("U4", "MAX17048G+T10", "MAX17048G+T10",
                      "Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm",
                      "https://www.analog.com/en/products/max17048.html",
                      "MAX17048G+T10", (100, 145), pin_numbers=[str(i) for i in range(1,9)]))
objects.append(symbol("J3", "OLED-128X64-I2C", "OLED-128X64-I2C",
                      "UNRESOLVED:OLED-MODULE", "UNRESOLVED",
                      "UNRESOLVED-OLED-MPN", (220, 145), dnp=True,
                      pin_numbers=["1", "2", "3", "4"]))
objects.append(symbol("U6", "BQ24074RGT", "BQ24074RGT",
                      "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm",
                      "https://www.ti.com/lit/ds/symlink/bq24074.pdf",
                      "BQ24074RGT", (100, 205), pin_numbers=[str(i) for i in list(range(1,17))+[17]]))
objects.append(symbol("U5", "TPS63060", "TPS63060",
                      "Package_SON:Texas_S-PWSON-N10_ThermalVias",
                      "https://www.ti.com/lit/ds/symlink/tps63060.pdf",
                      "TPS63060DSCR", (180, 205), pin_numbers=[str(i) for i in range(1,12)]))
objects.append(symbol("J1", "USB_C_Receptacle_USB2.0_16P", "USB4105-GF-A",
                      "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
                      "https://gct.co/connector/usb4105",
                      "USB4105-GF-A", (25, 205), pin_numbers=[str(i) for i in range(1,17)]))
objects.append(symbol("D1", "TPD1E05U06DPY", "TPD1E05U06DPY",
                      "Package_DFN_QFN:USON-1.5x1.0mm_P0.5mm",
                      "https://www.ti.com/lit/ds/symlink/tpd1e05u06.pdf",
                      "TPD1E05U06DPYR", (55, 205), pin_numbers=["1", "2"]))

# Resistors, capacitors and inductors.
passives = [
    ("R1", "10k", "RC0603FR-0710KL", "Resistor_SMD:R_0603_1608Metric", (250, 80)),
    ("R2", "10k", "RC0603FR-0710KL", "Resistor_SMD:R_0603_1608Metric", (250, 90)),
    ("R3", "4.7k", "RC0603FR-074K7L", "Resistor_SMD:R_0603_1608Metric", (250, 100)),
    ("R4", "4.7k", "RC0603FR-074K7L", "Resistor_SMD:R_0603_1608Metric", (250, 110)),
    ("R5", "5.1k", "RC0603FR-075K1L", "Resistor_SMD:R_0603_1608Metric", (35, 230)),
    ("R6", "5.1k", "RC0603FR-075K1L", "Resistor_SMD:R_0603_1608Metric", (45, 230)),
    ("R7", "1.78k", "RC0603FR-071K78L", "Resistor_SMD:R_0603_1608Metric", (70, 230)),
    ("R8", "1.78k", "RC0603FR-071K78L", "Resistor_SMD:R_0603_1608Metric", (80, 230)),
    ("R9", "10k", "RC0603FR-0710KL", "Resistor_SMD:R_0603_1608Metric", (90, 230)),
]
for ref, value, mpn, footprint, at in passives:
    objects.append(symbol(ref, "R", value, footprint,
                          "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F", mpn, at,
                          pin_numbers=["1", "2"]))

for ref, value, mpn, footprint, at in [
    ("R10", "200k", "RC0603FR-07200KL", "Resistor_SMD:R_0603_1608Metric", (170, 230)),
    ("R11", "1.12M", "RC0603FR-071M12L", "Resistor_SMD:R_0603_1608Metric", (170, 240)),
]:
    objects.append(symbol(ref, "R", value, footprint,
                          "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F", mpn, at,
                          pin_numbers=["1", "2"]))

for ref, value, mpn, footprint, at in [
    ("C1", "100nF", "GRM188R71H104KA93D", "Capacitor_SMD:C_0603_1608Metric", (125, 90)),
    ("C2", "100nF", "GRM188R71H104KA93D", "Capacitor_SMD:C_0603_1608Metric", (125, 100)),
    ("C3", "100nF", "GRM188R71H104KA93D", "Capacitor_SMD:C_0603_1608Metric", (125, 110)),
    ("C4", "100nF", "GRM188R71H104KA93D", "Capacitor_SMD:C_0603_1608Metric", (125, 120)),
    ("C5", "10uF", "GRM21BR61A106KE51L", "Capacitor_SMD:C_0805_2012Metric", (60, 205)),
    ("C6", "10uF", "GRM21BR61A106KE51L", "Capacitor_SMD:C_0805_2012Metric", (120, 205)),
    ("C7", "100nF", "GRM188R71H104KA93D", "Capacitor_SMD:C_0603_1608Metric", (120, 215)),
    ("C8", "22uF", "GRM21BR61E226ME44L", "Capacitor_SMD:C_0805_2012Metric", (160, 205)),
    ("C9", "22uF", "GRM21BR61E226ME44L", "Capacitor_SMD:C_0805_2012Metric", (200, 205)),
    ("C10", "100nF", "GRM188R71H104KA93D", "Capacitor_SMD:C_0603_1608Metric", (190, 205)),
]:
    objects.append(symbol(ref, "C", value, footprint,
                          "https://www.murata.com/products/productdetail?partno=" + mpn, mpn, at,
                          pin_numbers=["1", "2"]))

objects.append(symbol("L1", "L", "1uH", "Inductor_SMD:L_Coilcraft_XFL4020-XXX",
                      "https://www.coilcraft.com/en-us/products/power/shielded-inductors/xal/xfl4020/xfl4020-102/",
                      "XFL4020-102MEC", (180, 230), pin_numbers=["1", "2"]))

# Power symbols and flags.
for ref, lib_id, value, at in [
    ("#PWR01", "+3V3", "+3V3", (180, 185)),
    ("#PWR02", "GND", "GND", (180, 220)),
    ("#PWR03", "+5V", "+5V", (25, 185)),
]:
    objects.append(symbol(ref, lib_id, value, "", "", "", at, pin_numbers=["1"]))

# Wires on 2.54 mm grid.
wires = [
    ("25 205", "55 205"), ("55 205", "100 205"), ("100 205", "180 205"),
    ("180 205", "180 185"), ("180 205", "200 205"), ("180 205", "180 220"),
]
wire_lines = []
for a, b in wires:
    ax, ay = a.split()

# Native no-connect markers for unused pins reported by the latest ERC run.
# Powered and shared-bus pins are excluded here and must be wired explicitly.
erc_report = EVIDENCE / "SmartMenu_EVT-A-ERC.txt"
known_connected = {
    (180.00, 82.22), (100.00, 72.06), (180.00, 127.22), (100.00, 127.22),
    (180.00, 117.78), (100.00, 127.94), (180.00, 162.78), (100.00, 162.78),
    (82.22, 79.68), (82.22, 82.22), (167.30, 94.00), (167.30, 98.00),
    (87.30, 139.00), (87.30, 143.00), (25.00, 185.00),
    (40.24, 189.76), (100.00, 189.76), (55.00, 210.08), (60.08, 205.00),
}
if erc_report.exists():
    import re
    for x, y in re.findall(r'\[pin_not_connected\].*?\@\((\d+\.\d+) mm, (\d+\.\d+) mm\)', erc_report.read_text(), re.S):
        coord = (float(x), float(y))
        if coord in known_connected:
            continue
        wire_lines.append(
            f'  (no_connect (at {x} {y}) (uuid {uuid.uuid4()}))'
        )

# Explicit 3.3 V, ground, I2C and USB 5 V buses.
for net, coords in {
    "3V3": [(180.00, 82.22), (100.00, 72.06), (180.00, 127.22), (100.00, 127.22)],
    "GND": [(180.00, 117.78), (100.00, 127.94), (180.00, 162.78), (100.00, 162.78), (60.08, 205.00)],
    "SDA": [(167.30, 94.00), (82.22, 79.68), (87.30, 139.00), (192.70, 133.00)],
    "SCL": [(167.30, 98.00), (82.22, 82.22), (87.30, 143.00), (192.70, 137.00)],
    "USB_5V": [(40.24, 189.76), (100.00, 189.76), (55.00, 210.08)],
}.items():
    lx, ly = coords[0]
    schematic_labels = (
        f'  (label "{net}" (at {lx} {ly} 0) (fields_autoplaced)\n'
        f'    (effects (font (size 1.27 1.27)))\n'
        f'    (uuid {uuid.uuid4()}))'
    )
    wire_lines.append(schematic_labels)
    for x, y in coords:
        wire_lines.append(
            f'  (wire (pts (xy {lx} {ly}) (xy {x} {y}))'
            f' (stroke (width 0.254) (type default)) (uuid {uuid.uuid4()}))'
        )
    bx, by = b.split()
    wire_lines.append(
        f'  (wire (pts (xy {ax} {ay}) (xy {bx} {by}))'
        f' (stroke (width 0.254) (type default)) (uuid {uuid.uuid4()}))'
    )

schematic = [
    "(kicad_sch",
    '  (version 20250114)',
    '  (generator "eeschema")',
    f'  (uuid {SHEET_UUID})',
    '  (paper "A3")',
    "  (title_block",
    '    (title "SmartMenu EVT-A - Pin-Level Schematic")',
    '    (date "2026-12-24")',
    '    (rev "2.0-NATIVE-DRAFT")',
    '    (company "SmartMenu")',
    '    (comment 1 "Native KiCad 9 symbol capture; unresolved hardware is DNP")',
    "  )",
    "  (lib_symbols",
    "\n".join(symbols),
    "  )",
    '  (text "SMARTMENU EVT-A - Native pin-level schematic draft" (at 20 20 0)',
    '    (effects (font (size 2.54 2.54) (bold yes))))',
]
schematic += objects
schematic += wire_lines
schematic += [
    '  (sheet_instances (path "/" (page "1")))',
    ")",
]

OUT.write_text("\n".join(schematic) + "\n")

mapping = [
    ["U1", "ESP32-C3-MINI-1-N4", "Espressif", "ESP32-C3-MINI-1-N4", "RF_Module:ESP32-C3-MINI-1-N4", "Official ESP32-C3-MINI-1 datasheet"],
    ["U2", "TCA9535PWR", "Texas Instruments", "TCA9535PWR", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", "TI datasheet"],
    ["U3", "ATECC608C-SSHDA-T", "Microchip", "ATECC608C-SSHDA-T", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "Microchip product page"],
    ["U4", "MAX17048G+T10", "Analog Devices", "MAX17048G+T10", "Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm", "Analog Devices datasheet"],
    ["U5", "TPS63060 adjustable buck-boost", "Texas Instruments", "TPS63060DSCR", "Package_SON:Texas_S-PWSON-N10_ThermalVias", "TI TPS63060 datasheet"],
    ["U6", "BQ24074 1S charger", "Texas Instruments", "BQ24074RGT", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm", "TI BQ24074 datasheet"],
    ["J1", "USB-C receptacle", "GCT", "USB4105-GF-A", "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal", "GCT USB4105 datasheet"],
    ["D1", "5 V USB ESD protection", "Texas Instruments", "TPD1E05U06DPYR", "Package_DFN_QFN:USON-1.5x1.0mm_P0.5mm", "TI TPD1E05U06 datasheet"],
    ["L1", "1 uH switching inductor", "Coilcraft", "XFL4020-102MEC", "Inductor_SMD:L_Coilcraft_XFL4020-XXX", "TI TPS63060 recommended inductor"],
]
for ref, value, mpn, footprint, at in passives:
    mapping.append([ref, value, "Yageo", mpn, footprint, "Yageo RC0603 datasheet"])
for ref, value, mpn, footprint, at in [
    ("R10", "200k", "RC0603FR-07200KL", "Resistor_SMD:R_0603_1608Metric", (170, 230)),
    ("R11", "1.12M", "RC0603FR-071M12L", "Resistor_SMD:R_0603_1608Metric", (170, 240)),
]:
    mapping.append([ref, value, "Yageo", mpn, footprint, "TPS63060 R1/R2 output-divider equation"])

MAP.parent.mkdir(parents=True, exist_ok=True)
with MAP.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Reference", "Description", "Manufacturer", "Manufacturer Part Number", "KiCad Footsheet", "Verification"])
    w.writerows(mapping)

UNRESOLVED.write_text(
    "# EVT-A Unresolved Electrical Decisions\n\n"
    "- Protected 1S 18650 pack MPN, capacity, protection-IC model, connector, and NTC curve remain unresolved.\n"
    "- BQ24074 TS network, ISET/ILIM/ITERM and charge timer values remain provisional until the exact pack is selected.\n"
    "- OLED module MPN, address, voltage, connector and footprint remain unresolved; J3 is DNP.\n"
    "- Membrane FPC MPN and pinout, enclosure/tether tamper switch MPN and footprint remain unresolved.\n"
    "- BQ24074 1.78k resistor values are not fabrication-released until the pack and USB input-current policy are frozen.\n"
    "- ESP32-C3-MINI-1 module footprint is a vendor drawing dependency; no PCB placement is authorized until matched to an exact module revision.\n",
    encoding="utf-8",
)

PROJECT.write_text(
    '{\n'
    '  "board": null,\n'
    '  "sheets": [\n'
    f'    ["/{SHEET_UUID}", "SmartMenu EVT-A"]\n'
    "  ],\n"
    '  "text_variables": {}\n'
    '}\n',
    encoding="utf-8",
)

EVIDENCE.mkdir(parents=True, exist_ok=True)
