"""Builds the printable order cards. Run: python3 make_cards.py [first_number]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

MENU = [('🍛', 'Jollof & Chicken', 4500), ('🍲', 'Egusi & Pounded Yam', 5200), ('🍢', 'Suya', 3500),
        ('🐟', 'Grilled Fish', 8500), ('🥤', 'Zobo', 1000), ('💧', 'Water', 400)]
COLOURS = ['#e8593c', '#2f7de1', '#1f9d63', '#8b52d9']
CARDS = 40
first = int(sys.argv[1]) if len(sys.argv) > 1 else 1
out = Path(__file__).parent

def card(n, colour):
    rows = ''.join(f'<div class="item"><i>{icon}</i><div><b>{name}</b><small>₦{price:,}</small></div>'
                   f'<span>{"<u></u>" * 5}</span></div>' for icon, name, price in MENU)
    return f'''<section style="--c:{colour}"><header><b>SmartMenu</b><strong>No. {n:04d}</strong></header>
      <p class="how">Shade one circle for each one you want</p>{rows}
      <div class="line"><span>TOTAL ₦</span></div>
      <div class="line small"><span>Table</span><span>Waiter</span><span>Given by</span></div>
      <div class="stub"><em>✂ GUEST KEEPS THIS</em><strong>No. {n:04d}</strong>
      <div class="line"><span>TOTAL ₦</span><span>Waiter</span></div></div></section>'''

sheets = ''.join('<div class="sheet">' + ''.join(card(first + i + j, COLOURS[j]) for j in range(4)) + '</div>'
                 for i in range(0, CARDS, 4))
count_rows = ''.join(f'<tr><td>{icon} {name}</td>' + '<td></td>' * 5 + '</tr>' for icon, name, _ in MENU)
boss = f'''<div class="boss"><h1>Boss count sheet</h1><p>Date: ______________</p>
  <table><tr><th>Item</th><th>Start</th><th>Left</th><th>Gone<br>(start − left)</th><th>Shaded<br>on cards</th><th>Missing<br>(gone − shaded)</th></tr>{count_rows}</table>
  <h2>Card numbers</h2><p>First given out: ______ &nbsp; Last given out: ______</p>
  <p>Numbers not returned: ______________________________</p>
  <h2>Money</h2><p>Total on cards ₦__________ &nbsp; Money received ₦__________ &nbsp; Short ₦__________</p></div>'''

css = '''@page{size:A4;margin:0}*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui,sans-serif;color:#111;-webkit-print-color-adjust:exact}
.sheet{width:210mm;height:296mm;display:grid;grid-template:148mm 148mm/105mm 105mm;break-after:page}
section{padding:6mm;border:1px dashed #bbb;display:flex;flex-direction:column}
header{display:flex;justify-content:space-between;background:var(--c);color:#fff;border-radius:3mm;padding:2.5mm 3mm;font-size:13pt}
.how{font-size:9pt;text-align:center;margin:1.5mm 0}
.item{display:flex;align-items:center;gap:2mm;height:12mm;border-bottom:1px solid #ddd}
.item i{font-style:normal;font-size:19pt;width:10mm}.item div{flex:1}.item b{display:block;font-size:10pt}.item small{font-size:9pt}
u{display:inline-block;width:6mm;height:6mm;border:1.5px solid #333;border-radius:50%;margin-left:1mm}
.line{display:flex;margin-top:2mm;gap:3mm}.line span{flex:1;border-bottom:1.5px solid #111;height:8mm;font-weight:700;font-size:12pt;display:flex;align-items:flex-end}
.line.small span{font-size:8pt;font-weight:400}
.stub{margin-top:auto;border-top:2px dashed #111;padding-top:2mm;display:flex;flex-wrap:wrap;justify-content:space-between;font-size:10pt}
.stub em{font-style:normal;font-weight:700}.stub .line{width:100%;margin-top:0}
.boss{padding:15mm;font-size:12pt}.boss h2{margin-top:10mm;font-size:14pt}.boss p{margin-top:5mm}
table{border-collapse:collapse;width:100%;margin-top:6mm}td,th{border:1px solid #333;height:13mm;padding:2mm;font-size:11pt}'''

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    for name, body in (('order-cards.pdf', sheets), ('boss-count-sheet.pdf', boss)):
        page.set_content(f'<!DOCTYPE html><meta charset="utf-8"><style>{css}</style>{body}')
        page.pdf(path=str(out / name), prefer_css_page_size=True, print_background=True)
    browser.close()
