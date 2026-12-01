"""Screenshots of the viewer for the README, light and dark.

With `make serve` running:
    uv run --with playwright --with pillow python docs/screenshots.py docs/img
(uses the installed Google Chrome; no browser download).
"""
import sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

OUT = Path(sys.argv[1])
BASE = "http://localhost:8000/viewer/?film="


def set_slider(page, nth, frac, select=None):
    page.evaluate(
        """([nth, frac, select]) => {
          const bar = document.querySelectorAll('.nc-net-bar')[nth];
          const s = bar.querySelector('.nc-slider');
          if (select !== null) { const w = bar.querySelector('select'); w.value = select; w.dispatchEvent(new Event('change')); }
          s.value = Math.round(+s.max * frac); s.dispatchEvent(new Event('input'));
        }""",
        [nth, frac, select],
    )


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for scheme in ("light", "dark"):
        for film, w in (("lww", 2320), ("hhgg", 2320)):
            pg = b.new_page(viewport={"width": w, "height": 1400}, color_scheme=scheme, device_scale_factor=1)
            pg.goto(BASE + film)
            pg.wait_for_timeout(2500)
            pg.locator("#nc-chart").screenshot(path=OUT / f"{film}_timeline_{scheme}.png")
            if film == "lww":
                # the lens: hover mid-chart
                box = pg.locator(".nc-scroll svg").bounding_box()
                pg.mouse.move(box["x"] + box["width"] * 0.62, box["y"] + box["height"] * 0.45)
                pg.wait_for_timeout(1200)
                pg.locator("#nc-chart").screenshot(path=OUT / f"{film}_lens_{scheme}.png")
                pg.mouse.move(5, 5)
            pg.close()
        pg = b.new_page(viewport={"width": 1100, "height": 1000}, color_scheme=scheme, device_scale_factor=2)
        pg.goto(BASE + "lww")
        pg.wait_for_timeout(2500)
        set_slider(pg, 0, 0.55, "all")
        pg.locator("#nc-network").scroll_into_view_if_needed()
        pg.wait_for_timeout(4000)
        pg.locator("#nc-network").screenshot(path=OUT / f"lww_network_{scheme}.png")
        set_slider(pg, 1, 0.62, None)
        pg.locator("#nc-knowledge").scroll_into_view_if_needed()
        pg.wait_for_timeout(4000)
        pg.locator("#nc-knowledge").screenshot(path=OUT / f"lww_knowledge_{scheme}.png")
        pg.close()
    b.close()

# trim the lens checkbox row off the timelines and the empty space under the networks
for f in OUT.glob("*.png"):
    im = Image.open(f)
    w, h = im.size
    box = (0, 30, w, h) if ("timeline" in f.name or "lens" in f.name) else (0, 0, w, 900 if "network" in f.name else 860)
    im.crop(box).save(f, optimize=True)
