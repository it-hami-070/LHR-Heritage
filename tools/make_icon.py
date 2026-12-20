"""Draws the LHR Heritage logo (vector SVG), the PNG logo, the Windows icon and two background graphics.

The logo is written as assets/logo.svg.  The PNG and .ico files are rendered from it with
Chromium via Playwright (pip install playwright) - the finished files are already committed,
so you only need to run this if you change the design.
"""
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" role="img" aria-label="LHR Heritage logo">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1431"/><stop offset=".55" stop-color="#16265e"/><stop offset="1" stop-color="#2a1f5c"/>
    </linearGradient>
    <radialGradient id="glow" cx=".5" cy=".88" r=".62">
      <stop offset="0" stop-color="#ffcf6b" stop-opacity=".34"/><stop offset="1" stop-color="#ffcf6b" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff0b8"/><stop offset=".45" stop-color="#e8b94a"/><stop offset="1" stop-color="#a8741a"/>
    </linearGradient>
    <linearGradient id="door" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff6d8"/><stop offset=".6" stop-color="#f4cf7a"/><stop offset="1" stop-color="#e0a93c"/>
    </linearGradient>
    <clipPath id="tile"><rect width="1024" height="1024" rx="236"/></clipPath>
  </defs>
  <g clip-path="url(#tile)">
    <rect width="1024" height="1024" fill="url(#bg)"/>
    <rect width="1024" height="1024" fill="url(#glow)"/>
    <!-- fine geometric lattice -->
    <g fill="none" stroke="#f4cf7a" stroke-opacity=".07" stroke-width="2">
      <path d="M0 256L256 0M0 512L512 0M0 768L768 0M0 1024L1024 0M256 1024L1024 256M512 1024L1024 512M768 1024L1024 768"/>
      <path d="M1024 256L768 0M1024 512L512 0M1024 768L256 0M1024 1024L0 0M768 1024L0 256M512 1024L0 512M256 1024L0 768"/>
    </g>
    <!-- minarets -->
    <g fill="url(#gold)" opacity=".92">
      <rect x="138" y="420" width="38" height="390" rx="8"/><rect x="848" y="420" width="38" height="390" rx="8"/>
      <rect x="126" y="400" width="62" height="26" rx="10"/><rect x="836" y="400" width="62" height="26" rx="10"/>
      <path d="M140 400Q157 330 157 300Q157 330 174 400Z"/><path d="M850 400Q867 330 867 300Q867 330 884 400Z"/>
      <circle cx="157" cy="284" r="13"/><circle cx="867" cy="284" r="13"/>
    </g>
    <!-- arch -->
    <path d="M250 810V478C250 340 396 262 512 128C628 262 774 340 774 478V810"
          fill="none" stroke="url(#gold)" stroke-width="50" stroke-linejoin="round"/>
    <path d="M318 810V486C318 384 424 318 512 222C600 318 706 384 706 486V810Z" fill="url(#door)"/>
    <path d="M356 810V492C356 410 440 358 512 284C584 358 668 410 668 492V810Z" fill="#0b1431" fill-opacity=".10"/>
    <!-- finial -->
    <path d="M512 52L538 92L512 132L486 92Z" fill="url(#gold)"/>
    <!-- LHR monogram -->
    <g fill="none" stroke="#0b1431" stroke-width="26" stroke-linecap="round" stroke-linejoin="round">
      <path d="M372 560V682H440"/>
      <path d="M468 560V682M556 560V682M468 620H556"/>
      <path d="M586 682V560H628A31 31 0 0 1 628 622H586M626 622L664 682"/>
    </g>
    <!-- base -->
    <rect x="96" y="806" width="832" height="34" rx="17" fill="url(#gold)"/>
    <rect x="176" y="858" width="672" height="12" rx="6" fill="#f4cf7a" fill-opacity=".45"/>
  </g>
  <rect x="14" y="14" width="996" height="996" rx="224" fill="none" stroke="#f4cf7a" stroke-opacity=".35" stroke-width="3"/>
</svg>
"""


def render_png(svg_text, size):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": size, "height": size})
        page.set_content(f"<style>html,body{{margin:0;background:transparent}}svg{{width:{size}px;height:{size}px;display:block}}</style>{svg_text}")
        data = page.screenshot(omit_background=True)
        browser.close()
    return data


def main():
    from PIL import Image
    assets, images = ROOT / "assets", ROOT / "static" / "images"
    (assets / "icons").mkdir(parents=True, exist_ok=True)
    images.mkdir(parents=True, exist_ok=True)

    (assets / "logo.svg").write_text(LOGO_SVG, encoding="utf-8")
    (images / "logo.svg").write_text(LOGO_SVG, encoding="utf-8")
    big = Image.open(BytesIO(render_png(LOGO_SVG, 1024))).convert("RGBA")
    big.resize((512, 512), Image.LANCZOS).save(images / "logo.png")
    big.save(assets / "icons" / "app.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])

    path = "M{x} 300V150Q{x} 70 {m} 20Q{r} 70 {r} 150V300"
    shapes = "".join(f'<path d="{path.format(x=x, m=x + 60, r=x + 120)}"/>' for x in (20, 170, 320, 470))
    style = 'fill="none" stroke="#d6aa48" stroke-width="3"'
    (images / "arches.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 610 300" opacity=".3"><g {style}>{shapes}</g></svg>')
    (images / "placeholder.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><rect width="400" height="300" fill="#14213d"/>'
        f'<g {style}><path d="M110 300V170Q110 90 200 40Q290 90 290 170V300"/><path d="M135 300V175Q135 110 200 70'
        'Q265 110 265 175V300"/></g></svg>')
    print("Logo and icon created.")


if __name__ == "__main__":
    main()
