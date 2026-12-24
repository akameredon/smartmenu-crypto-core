#!/usr/bin/python3
"""Generate the editable EVT-A pin-level schematic and engineering mappings."""

from pathlib import Path
import csv
import uuid


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "hardware" / "kicad" / "SmartMenu_EVT-A.kicad_sch"
MAP_CSV = ROOT / "hardware" / "kicad" / "EVT-A-COMPONENT-FOOTPRINT-MAP.csv"
UNRESOLVED = ROOT / "hardware" / "kicad" / "EVT-A-UNRESOLVED-DECISIONS.md"
EVIDENCE = ROOT / "build" / "evidence"
SHEET_UUID = uuid.uuid4()


def esc(value):
    return str(value).replace("\\", "\\\\").replace('"', '\\"')


def extract_symbol(path, name):
    text = Path(path).read_text()
    needle = f'  (symbol "{name}"'
    start = text.find(needle)
    if start < 0:
        raise RuntimeError(f"Symbol {name} not found in {path}")
    depth = 0
    end = start
    in_string = False
    escaped = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end == start:
        raise RuntimeError(f"Could not terminate symbol {name}")
    return text[start:end]


def custom_symbol(name, ref, footprint, datasheet, pins, mpn=None):
    lines = [
        f'  (symbol "{name}" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
        f'    (property "Reference" "{ref}" (at -10.16 15.24 0)',
        '      (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "{mpn or name}" (at 0 0 0)',
        '      (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{footprint}" (at 0 -17.78 0)',
        '      (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Datasheet" "{datasheet}" (at 0 0 0)',
        '      (effects (font (size 1.27 1.27)) hide))',
        '    (symbol "' + name + '_0_1"',
        '      (rectangle (start -10.16 15.24) (end 10.16 -15.24)',
        '        (stroke (width 0.254) (type default)) (fill (type background))))',
        '    (symbol "' + name + '_1_1"',
    ]
    for pin in pins:
        kind, side, position, length, name_text, number = pin
        if side == "left":
            at = f"-12.7 {position} 0"
        elif side == "right":
            at = f"12.7 {position} 180"
        elif side == "top":
            at = "0 17.78 270"
        else:
            at = "0 -17.78 90"
        lines.append(
            f'      (pin {kind} line (at {at}) (length {length})\n'
            f'        (name "{name_text}" (effects (font (size 1.27 1.27))))\n'
            f'        (number "{number}" (effects (font (size 1.27 1.27))))\n'
            '      )'
        )
    lines.extend(["    )", "  )"])
    return "\n".join(lines)


def symbol_instance(lib_id, ref, value, footprint, datasheet, at, rotation, mpn, uuid_value,
                    extra_properties=None, pin_numbers=None):
    lines = [
        '  (symbol',
        f'    (lib_id "{esc(lib_id)}")',
        f'    (at {at[0]} {at[1]} {rotation})',
        '    (unit 1)',
        '    (exclude_from_sim no)',
        '    (in_bom yes)',
        '    (on_board yes)',
        '    (dnp no)',
        f'    (uuid {uuid_value})',
        f'    (property "Reference" "{esc(ref)}" (at {at[0]} {at[1]+3} 0)',
        '      (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "{esc(value)}" (at {at[0]} {at[1]-3} 0)',
        '      (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{esc(footprint)}" (at {at[0]} {at[1]-5} 0)',
        '      (effects (font (size 1.27 1.27)) hide))',
        f'    (property "Datasheet" "{esc(datasheet)}" (at {at[0]} {at[1]-7} 0)',
        '      (effects (font (size 1.27 1.27)) hide))',
        f'    (property "MPN" "{esc(mpn)}" (at {at[0]} {at[1]-9} 0)',
        '      (effects (font (size 1.27 1.27)) hide))',
    ]
    for key, val in (extra_properties or {}).items():
        lines.extend([
            f'    (property "{esc(key)}" "{esc(val)}" (at {at[0]} {at[1]-11} 0)',
            '      (effects (font (size 1.27 1.27)) hide))',
        ])
    for pin_number in pin_numbers or ["1", "2"]:
        lines.append(f'    (pin "{esc(pin_number)}" (uuid {uuid.uuid4()}))')
    lines.append('    (instances')
    lines.extend([
        '      (project "SmartMenu_EVT-A"',
        f'        (path "/{SHEET_UUID}" (reference "{esc(ref)}") (unit 1))))',
        '  )',
    ])
    return "\n".join(lines)


symbols = [
    extract_symbol("/usr/share/kicad/symbols/Battery_Management.kicad_sym", "BQ24074RGT"),
    extract_symbol("/usr/share/kicad/symbols/Interface_Expansion.kicad_sym", "TCA9535PWR"),
    extract_symbol("/usr/share/kicad/symbols/Regulator_Switching.kicad_sym", "TPS63060"),
    extract_symbol("/usr/share/kicad/symbols/Connector.kicad_sym", "USB_C_Receptacle_USB2.0_16P"),
    extract_symbol("/usr/share/kicad/symbols/Device.kicad_sym", "R"),
    extract_symbol("/usr/share/kicad/symbols/Device.kicad_sym", "C"),
    extract_symbol("/usr/share/kicad/symbols/Device.kicad_sym", "L"),
]

symbols.append(custom_symbol(
    "ESP32-C3-MINI-1-N4", "U", "RF_Module:ESP32-C3-MINI-1",
    "https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf",
    [
        ("power_in", "top", 10, "2.54", "3V3", "3"), ("power_in", "bottom", -10, "2.54", "GND", "1"),
        ("bidirectional", "left", 12, "2.54", "GPIO4/SDA", "3"),
        ("bidirectional", "left", 8, "2.54", "GPIO5/SCL", "4"),
        ("bidirectional", "left", 4, "2.54", "GPIO18/USB_D-", "17"),
        ("bidirectional", "left", 0, "2.54", "GPIO19/USB_D+", "18"),
        ("input", "left", -4, "2.54", "EN", "8"),
        ("output", "right", 12, "2.54", "TXD0", "25"),
        ("input", "right", 8, "2.54", "RXD0", "26"),
    ], "ESP32-C3-MINI-1-N4"))

symbols.append(custom_symbol(
    "MAX17048G+T10", "U", "Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm",
    "https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf",
    [
        ("power_in", "top", 10, "2.54", "VDD", "1"), ("power_in", "bottom", -10, "2.54", "GND", "4"),
        ("bidirectional", "left", 8, "2.54", "SDA", "5"), ("input", "left", 4, "2.54", "SCL", "6"),
        ("passive", "left", 0, "2.54", "CELL", "2"), ("output", "right", 8, "2.54", "ALERT", "3"),
    ], "MAX17048G+T10"))

symbols.append(custom_symbol(
    "ATECC608C-SSHDA-T", "U", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    "https://www.microchip.com/en-us/product/ATECC608C",
    [
        ("power_in", "top", 10, "2.54", "VCC", "8"), ("power_in", "bottom", -10, "2.54", "GND", "4"),
        ("bidirectional", "right", 8, "2.54", "SDA", "5"), ("input", "right", 4, "2.54", "SCL", "6"),
    ], "ATECC608C-SSHDA-T"))

symbols.append(custom_symbol(
    "OLED-128X64-I2C-J3", "J", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
    "Manufacturer module datasheet required",
    [
        ("power_in", "left", 10, "2.54", "VCC", "1"), ("power_in", "left", 6, "2.54", "GND", "2"),
        ("bidirectional", "right", 8, "2.54", "SCL", "3"), ("bidirectional", "right", 4, "2.54", "SDA", "4"),
    ], "UNRESOLVED-OLED-MODULE"))

symbols.append(custom_symbol(
    "PROTECTED-1S-BATTERY", "BT", "Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal",
    "Exact protected pack datasheet required",
    [
        ("passive", "left", 8, "2.54", "BAT+", "1"), ("passive", "left", 4, "2.54", "NTC", "2"),
        ("passive", "left", 0, "2.54", "GND", "3"),
    ], "UNRESOLVED-PACK-MPN"))

symbols.append(custom_symbol(
    "MEMBRANE-8KEY-FPC", "J", "UNRESOLVED-MEMBRANE-FPC",
    "Membrane supplier drawing required",
    [
        ("passive", "right", 12, "2.54", "KEY1", "1"), ("passive", "right", 10, "2.54", "KEY2", "2"),
        ("passive", "right", 8, "2.54", "KEY3", "3"), ("passive", "right", 6, "2.54", "KEY4", "4"),
        ("passive", "right", 4, "2.54", "KEY5", "5"), ("passive", "right", 2, "2.54", "KEY6", "6"),
        ("passive", "right", 0, "2.54", "UNDO", "7"), ("passive", "right", -2, "2.54", "SEND", "8"),
    ], "UNRESOLVED-MEMBRANE-FPC"))

symbols.append(custom_symbol(
    "TAMPER-NC-LOOP", "SW", "UNRESOLVED-TAMPER-CONNECTOR",
    "Enclosure/tether supplier drawing required",
    [
        ("passive", "left", 8, "2.54", "LOOP", "1"), ("passive", "right", 8, "2.54", "COM", "2"),
    ], "UNRESOLVED-TAMPER-SWITCH"))

lib_symbols = "\n".join(symbols)

instances = []
instances.append(symbol_instance(
    "SmartMenu:ESP32-C3-MINI-1-N4", "U1", "ESP32-C3-MINI-1-N4",
    "RF_Module:ESP32-C3-MINI-1", "https://www.espressif.com/sites/default/files/documentation/esp32-c3-mini-1_datasheet_en.pdf",
    (150, 80), 0, "ESP32-C3-MINI-1-N4", uuid.uuid4(),
    None, ["1", "3", "4", "8", "17", "18", "25", "26"]))
instances.append(symbol_instance(
    "Interface_Expansion:TCA9535PWR", "U2", "TCA9535PWR",
    "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", "https://www.ti.com/lit/ds/symlink/tca9535.pdf",
    (75, 105), 0, "TCA9535PWR", uuid.uuid4(),
    None, [str(i) for i in range(1,25)]))
instances.append(symbol_instance(
    "SmartMenu:ATECC608C-SSHDA-T", "U3", "ATECC608C-SSHDA-T",
    "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "https://www.microchip.com/en-us/product/ATECC608C",
    (150, 125), 0, "ATECC608C-SSHDA-T", uuid.uuid4(),
    None, [str(i) for i in range(1,9)]))
instances.append(symbol_instance(
    "SmartMenu:MAX17048G+T10", "U4", "MAX17048G+T10",
    "Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm",
    "https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17048-MAX17049.pdf",
    (75, 155), 0, "MAX17048G+T10", uuid.uuid4(),
    None, [str(i) for i in range(1,9)]))
instances.append(symbol_instance(
    "Battery_Management:BQ24074RGT", "U6", "BQ24074RGT",
    "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm",
    "https://www.ti.com/lit/ds/symlink/bq24074.pdf",
    (75, 205), 0, "BQ24074RGT", uuid.uuid4(),
    None, [str(i) for i in list(range(1,17))+[17]]))
instances.append(symbol_instance(
    "Regulator_Switching:TPS63060", "U5", "TPS63060DSCR",
    "Package_SON:Texas_S-PWSON-N10_ThermalVias", "https://www.ti.com/lit/ds/symlink/tps63060.pdf",
    (150, 205), 0, "TPS63060DSCR", uuid.uuid4(),
    None, [str(i) for i in range(1,12)]))
instances.append(symbol_instance(
    "Connector:USB_C_Receptacle_USB2.0_16P", "J1", "USB4105-GF-A",
    "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
    "https://gct.co/connector/usb4105",
    (25, 205), 0, "USB4105-GF-A", uuid.uuid4(),
    None, [str(i) for i in range(1,17)]))
instances.append(symbol_instance(
    "SmartMenu:OLED-128X64-I2C-J3", "J3", "OLED-128X64-I2C",
    "UNRESOLVED-OLED-MODULE", "Manufacturer module datasheet required",
    (220, 125), 0, "UNRESOLVED-OLED-MODULE", uuid.uuid4(),
    {"Status": "UNRESOLVED - exact 128x64 I2C module MPN required"},
    [str(i) for i in range(1,5)]))
instances.append(symbol_instance(
    "SmartMenu:PROTECTED-1S-BATTERY", "BT1", "PROTECTED-1S-LIION",
    "UNRESOLVED-PACK-CONNECTOR", "Exact protected pack datasheet required",
    (25, 155), 0, "UNRESOLVED-PACK-MPN", uuid.uuid4(),
    {"Status": "UNRESOLVED - exact protected pack MPN/capacity required"},
    ["1", "2", "3"]))
instances.append(symbol_instance(
    "SmartMenu:MEMBRANE-8KEY-FPC", "J4", "MEMBRANE-8KEY-FPC",
    "UNRESOLVED-MEMBRANE-FPC", "Membrane supplier drawing required",
    (220, 105), 0, "UNRESOLVED-MEMBRANE-FPC", uuid.uuid4(),
    {"Status": "UNRESOLVED - exact FPC/connector drawing required"},
    [str(i) for i in range(1,9)]))
instances.append(symbol_instance(
    "SmartMenu:TAMPER-NC-LOOP", "SW2", "TAMPER-NC-LOOP",
    "UNRESOLVED-TAMPER-CONNECTOR", "Enclosure/tether supplier drawing required",
    (220, 155), 0, "UNRESOLVED-TAMPER-SWITCH", uuid.uuid4(),
    {"Status": "UNRESOLVED - exact switch/connector MPN required"},
    ["1", "2"]))

passives = [
    ("R1", "10k", "Resistor_SMD:R_0603_1608Metric", "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F-10KL", "RC0603FR-0710KL", (195, 75)),
    ("R2", "10k", "Resistor_SMD:R_0603_1608Metric", "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F-10KL", "RC0603FR-0710KL", (195, 85)),
    ("R3", "4.7k", "Resistor_SMD:R_0603_1608Metric", "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F-4K7L", "RC0603FR-074K7L", (195, 95)),
    ("R4", "4.7k", "Resistor_SMD:R_0603_1608Metric", "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F-4K7L", "RC0603FR-074K7L", (195, 105)),
    ("R5", "5.1k", "Resistor_SMD:R_0603_1608Metric", "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F-5K1L", "RC0603FR-075K1L", (35, 225)),
    ("R6", "5.1k", "Resistor_SMD:R_0603_1608Metric", "https://www.yageo.com/en/Chart/Download/pdf/RC0603-F-5K1L", "RC0603FR-075K1L", (45, 225)),
    ("R7", "1.78k", "Resistor_SMD:R_0603_1608Metric", "Yageo datasheet; provisional 500 mA charge target", "RC0603FR-071K78L", (40, 240)),
    ("R8", "1.78k", "Resistor_SMD:R_0603_1608Metric", "Yageo datasheet; provisional 500 mA input limit", "RC0603FR-071K78L", (50, 240)),
    ("R9", "10k", "Resistor_SMD:R_0603_1608Metric", "Yageo datasheet", "RC0603FR-0710KL", (100, 240)),
    ("R10", "1M", "Resistor_SMD:R_0603_1608Metric", "Yageo datasheet", "RC0603FR-071ML", (125, 230)),
    ("R11", "221k", "Resistor_SMD:R_0603_1608Metric", "Yageo datasheet", "RC0603FR-07221KL", (125, 240)),
]
for ref, value, footprint, datasheet, mpn, at in passives:
    lib_id = "Device:R"
    instances.append(symbol_instance(lib_id, ref, value, footprint, datasheet, at, 0, mpn, uuid.uuid4()))

capacitors = [
    ("C1", "100nF", "100nF X7R 50V", "Capacitor_SMD:C_0603_1608Metric", "https://www.murata.com/products/productdetail?partno=GRM188R71H104KA93%23", "GRM188R71H104KA93D", (165, 70)),
    ("C2", "100nF", "100nF X7R 50V", "Capacitor_SMD:C_0603_1608Metric", "https://www.murata.com/products/productdetail?partno=GRM188R71H104KA93%23", "GRM188R71H104KA93D", (165, 80)),
    ("C3", "100nF", "100nF X7R 50V", "Capacitor_SMD:C_0603_1608Metric", "https://www.murata.com/products/productdetail?partno=GRM188R71H104KA93%23", "GRM188R71H104KA93D", (165, 90)),
    ("C4", "100nF", "100nF X7R 50V", "Capacitor_SMD:C_0603_1608Metric", "https://www.murata.com/products/productdetail?partno=GRM188R71H104KA93%23", "GRM188R71H104KA93D", (165, 100)),
    ("C5", "10uF", "10uF X5R 10V", "Capacitor_SMD:C_0805_2012Metric", "https://www.murata.com/products/productdetail?partno=GRM21BR61A106KE51%23", "GRM21BR61A106KE51L", (65, 225)),
    ("C6", "10uF", "10uF X5R 10V", "Capacitor_SMD:C_0805_2012Metric", "https://www.murata.com/products/productdetail?partno=GRM21BR61A106KE51%23", "GRM21BR61A106KE51L", (115, 225)),
    ("C7", "100nF", "100nF X7R 50V", "Capacitor_SMD:C_0603_1608Metric", "https://www.murata.com/products/productdetail?partno=GRM188R71H104KA93%23", "GRM188R71H104KA93D", (115, 215)),
    ("C8", "10uF", "10uF X5R 10V", "Capacitor_SMD:C_0805_2012Metric", "https://www.murata.com/products/productdetail?partno=GRM21BR61A106KE51%23", "GRM21BR61A106KE51L", (175, 225)),
    ("C9", "10uF", "10uF X5R 10V", "Capacitor_SMD:C_0805_2012Metric", "https://www.murata.com/products/productdetail?partno=GRM21BR61A106KE51%23", "GRM21BR61A106KE51L", (185, 225)),
]
for ref, value, description, footprint, datasheet, mpn, at in capacitors:
    instances.append(symbol_instance(
        "Device:C", ref, value, footprint, datasheet, at, 0, mpn, uuid.uuid4(),
        {"Description": description}))

instances.append(symbol_instance(
    "Device:L", "L1", "2.2uH 3A", "Inductor_SMD:L_Coilcraft_XAL4020-XXX",
    "https://www.coilcraft.com/en-us/products/power/shielded-inductors/xal/xal4020/xal4020-222/",
    (150, 235), 0, "XAL4020-222ME", uuid.uuid4(),
    {"Status": "2.2 uH, 6.3 A saturation candidate - verify TPS63060 datasheet and load test"}))

instances.append(symbol_instance(
    "Device:R", "R12", "10k NTC", "Resistor_SMD:R_0603_1608Metric",
    "UNRESOLVED - final pack NTC curve required",
    (30, 250), 0, "UNRESOLVED-NTC-MPN", uuid.uuid4(),
    {"Status": "UNRESOLVED - exact BQ24074 TS network must match protected pack"}))

labels = [
    ('USB_5V', "USB_5V", 25, 190),
    ('BAT+', "BAT+", 25, 145),
    ('SYS_RAW', "SYS_RAW", 115, 205),
    ('3V3', "3V3", 180, 205),
    ('GND', "GND", 180, 250),
    ('SDA', "SDA", 125, 125),
    ('SCL', "SCL", 125, 115),
    ('KEY_1', "KEY_1", 95, 120),
    ('KEY_2', "KEY_2", 95, 117),
    ('KEY_3', "KEY_3", 95, 114),
    ('KEY_4', "KEY_4", 95, 111),
    ('KEY_5', "KEY_5", 95, 108),
    ('KEY_6', "KEY_6", 95, 105),
    ('UNDO', "UNDO", 95, 102),
    ('SEND', "SEND", 95, 99),
    ('TAMPER_NC', "TAMPER_NC", 105, 160),
]

global_labels = []
for net, text, x, y in labels:
    global_labels.append(
        f'  (label "{esc(text)}" (at {x} {y} 0) (fields_autoplaced)\n'
        '    (effects (font (size 1.27 1.27)))\n'
        '    (uuid ' + str(uuid.uuid4()) + '))')

wires = [
    "USB_5V",
    "BAT+",
    "SYS_RAW",
    "3V3",
    "GND",
    "SDA",
    "SCL",
]
wire_lines = []
for net in wires:
    text = net
    match = next((item for item in labels if item[0] == net), None)
    if match:
        _, _, x, y = match
        wire_lines.append(
            f'  (wire (pts (xy {x-5} {y}) (xy {x+5} {y}))'
            f' (stroke (width 0.254) (type default))'
            f' (uuid {uuid.uuid4()}))')

# Draw explicit pin-to-net wiring so labels are electrically anchored.
for net, xa, ya, xb, yb in [
    ("3V3", 150, 97.78, 180, 205),
    ("GND", 150, 62.22, 180, 250),
    ("SDA", 137.3, 92, 125, 125),
    ("SCL", 137.3, 88, 125, 115),
    ("BAT+", 25, 145, 87.7, 207.54),
    ("SYS_RAW", 87.7, 215.16, 115, 205),
    ("USB_5V", 25, 190, 75, 220.24),
    ("TAMPER_NC", 92.78, 102.54, 105, 160),
]:
    wire_lines.append(
        f'  (wire (pts (xy {xa} {ya}) (xy {xb} {yb}))'
        f' (stroke (width 0.254) (type default))'
        f' (uuid {uuid.uuid4()}))')

for net, px, py in [
    ("KEY_1", 92.78, 125.32), ("KEY_2", 92.78, 122.78),
    ("KEY_3", 92.78, 120.24), ("KEY_4", 92.78, 117.70),
    ("KEY_5", 92.78, 115.16), ("KEY_6", 92.78, 112.62),
    ("UNDO", 92.78, 110.08), ("SEND", 92.78, 107.54),
]:
    match = next(item for item in labels if item[0] == net)
    _, _, lx, ly = match
    wire_lines.append(
        f'  (wire (pts (xy {px} {py}) (xy {lx} {ly}))'
        f' (stroke (width 0.254) (type default))'
        f' (uuid {uuid.uuid4()}))')

texts = [
    (20, 18, "SMARTMENU EVT-A - PIN-LEVEL SCHEMATIC REV 1.0"),
    (20, 24, "3.3 V buck-boost: TPS63060DSCR / 2.2 uH / 1M:221k feedback divider"),
    (20, 30, "USB-C: 5.1 k CC pull-downs, ESD protection, staff-only service input"),
    (20, 36, "Unresolved: OLED module MPN, protected 18650 pack/capacity, membrane FPC, tamper connector, BQ thermistor network"),
]
text_lines = []
for x, y, text in texts:
    text_lines.append(
        f'  (text "{esc(text)}" (at {x} {y} 0)'
        ' (effects (font (size 1.27 1.27))))')

schematic = [
    '(kicad_sch',
    '  (version 20250114)',
    '  (generator "eeschema")',
    f'  (uuid {SHEET_UUID})',
    '  (paper "A3")',
    '  (title_block',
    '    (title "SmartMenu EVT-A - Pin-Level Electrical Schematic")',
    '    (date "2026-12-24")',
    '    (rev "1.0-DRAFT")',
    '    (company "SmartMenu")',
    '    (comment 1 "Pin-level engineering capture - not fabrication released")',
    '    (comment 2 "ERC and exact BQ/NTC, OLED, membrane, pack decisions remain open")',
    '  )',
    '  (lib_symbols',
    lib_symbols,
    '  )',
]
schematic.extend(text_lines)
schematic.extend(instances)
schematic.extend(global_labels)
schematic.extend(wire_lines)
schematic.extend([
    '  (sheet_instances (path "/" (page "1")))',
    ')',
])

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(schematic) + "\n")

mapping_rows = [
    ("U1", "ESP32-C3-MINI-1-N4", "Espressif", "ESP32-C3-MINI-1-N4", "RF_Module:ESP32-C3-MINI-1", "Official Espressif module datasheet"),
    ("U2", "TCA9535PWR", "Texas Instruments", "TCA9535PWR", "Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm", "TI TCA9535 datasheet"),
    ("U3", "ATECC608C-SSHDA-T", "Microchip", "ATECC608C-SSHDA-T", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "Microchip ATECC608C datasheet"),
    ("U4", "MAX17048G+T10", "Analog Devices", "MAX17048G+T10", "Package_DFN_QFN:TDFN-8-1EP_2x2mm_P0.5mm_EP0.8x1.2mm", "Analog Devices MAX17048 datasheet"),
    ("U5", "TPS63060DSCR", "Texas Instruments", "TPS63060DSCR", "Package_SON:Texas_S-PWSON-N10_ThermalVias", "TI TPS63060 datasheet"),
    ("U6", "BQ24074RGT", "Texas Instruments", "BQ24074RGT", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm", "TI BQ24074 datasheet"),
    ("J1", "USB4105-GF-A", "GCT", "USB4105-GF-A", "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal", "GCT USB4105 datasheet"),
    ("L1", "XAL4020-222ME", "Coilcraft", "XAL4020-222ME", "Inductor_SMD:L_Coilcraft_XAL4020-XXX", "Coilcraft XAL4020 datasheet"),
]
for ref, value, footprint, datasheet, mpn, at in []:
    pass

for ref, value, footprint, datasheet, mpn, at in passives:
    mapping_rows.append((ref, value, "Yageo / manufacturer", mpn, footprint, datasheet))
for ref, value, description, footprint, datasheet, mpn, at in capacitors:
    mapping_rows.append((ref, value, "Murata", mpn, footprint, datasheet))

mapping_rows.extend([
    ("L1", "2.2 uH", "Coilcraft", "XAL4020-222ME", "Inductor_SMD:L_Coilcraft_XAL4020-XXX", "Coilcraft XAL4020 datasheet"),
    ("R12", "10k NTC - unresolved", "UNRESOLVED", "UNRESOLVED-NTC-MPN", "UNRESOLVED", "Exact protected pack NTC curve required"),
    ("BT1", "Protected 1S Li-ion pack", "UNRESOLVED", "UNRESOLVED-PACK-MPN", "UNRESOLVED-PACK-CONNECTOR", "Capacity, NTC, protection and connector required"),
    ("J3", "128x64 I2C OLED module", "UNRESOLVED", "UNRESOLVED-OLED-MODULE", "UNRESOLVED-OLED-MODULE", "Voltage, address, connector pinout and MPN required"),
    ("J4", "8-key membrane FPC", "UNRESOLVED", "UNRESOLVED-MEMBRANE-FPC", "UNRESOLVED-MEMBRANE-FPC", "Pitch, pinout, tail and connector drawing required"),
    ("SW2", "Normally closed tamper loop", "UNRESOLVED", "UNRESOLVED-TAMPER-SWITCH", "UNRESOLVED-TAMPER-CONNECTOR", "Switch and enclosure/tether connector required"),
])

MAP_CSV.parent.mkdir(parents=True, exist_ok=True)
with MAP_CSV.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Reference", "Description / Value", "Manufacturer", "Manufacturer Part Number",
        "KiCad Footprint", "Verification / Datasheet",
    ])
    writer.writerows(mapping_rows)

UNRESOLVED.write_text(
    "# EVT-A Unresolved Electrical Decisions\n\n"
    "These items must not be fabricated or purchased until the listed engineering information is supplied. "
    "They are intentionally not guessed.\n\n"
    "## Protected battery pack\n"
    "- Exact pack manufacturer, model, capacity and protection-circuit MPN are unresolved.\n"
    "- The BQ24074 charge current, ILIM/ISET resistors, TS network and thermal limits depend on the selected pack.\n"
    "- R7/R8 at 1.78 kOhm are provisional 500 mA targets only and require review against the exact charger datasheet and pack limits.\n\n"
    "## OLED module\n"
    "- Exact 128x64 I2C module MPN, voltage compatibility, address and 4-pin pinout are unresolved.\n"
    "- The schematic uses J3 only as a module interface placeholder.\n\n"
    "## Membrane and tamper hardware\n"
    "- Membrane FPC pitch, pin count, tail stiffener, connector and pinout require supplier drawings.\n"
    "- Tether/enclosure normally-closed switch MPN and connector footprint require supplier/mechanical drawings.\n\n"
    "## 3.3 V regulator\n"
    "- TPS63060DSCR is selected for the 3.3 V buck-boost role.\n"
    "- XAL4020-222ME is a candidate 2.2 uH inductor; its saturation current and TPS63060 datasheet recommendation require load-measurement validation.\n"
    "- R10/R11 set approximately 3.3 V; final divider tolerance, ripple, startup and transient behavior require prototype measurement.\n",
    encoding="utf-8",
)

EVIDENCE.mkdir(parents=True, exist_ok=True)
(ROOT / "hardware" / "kicad" / "SmartMenu_EVT-A.kicad_pro").write_text(
    "{\n"
    '  "board": null,\n'
    '  "sheets": [\n'
    '    ["/' + str(SHEET_UUID) + '", "SmartMenu EVT-A"]\n'
    "  ],\n"
    '  "text_variables": {}\n'
    "}\n",
    encoding="utf-8",
)
