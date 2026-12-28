#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Maakt per site een OG-afbeelding (1200x630) in de stijl van og-lachgas-brabant.png, met Playwright/Chromium en de
zelfgehoste Manrope. Gebruik: python3 _build/multisite/make_og.py [key ...]"""
import base64, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BUILD = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import multisite

FONT = base64.b64encode(open(os.path.join(BUILD, "speed", "fonts", "manrope.woff2"), "rb").read()).decode()
HTML = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Manrope;src:url(data:font/woff2;base64,%(font)s) format('woff2');font-weight:200 800;font-display:block}
html,body{margin:0;width:1200px;height:630px;overflow:hidden}
body{font-family:Manrope,system-ui,sans-serif;background:%(bg)s;color:#fff;position:relative}
.glow{position:absolute;right:-120px;top:-60px;width:620px;height:620px;border-radius:50%%;background:radial-gradient(circle at center,%(glow1)s 0%%,%(glow2)s 38%%,rgba(0,0,0,0) 68%%)}
.wrap{position:absolute;left:80px;top:88px;right:80px}
.logo{display:flex;align-items:center;gap:18px;font-size:34px;font-weight:800;letter-spacing:-.01em}
.logo b{display:inline-flex;width:74px;height:74px;border-radius:18px;background:%(box)s;align-items:center;justify-content:center;font-size:44px;font-weight:800;color:#fff}
.logo em{font-style:normal;color:%(word_color)s}
h1{margin:62px 0 0;font-size:%(h1size)dpx;line-height:1.08;font-weight:800;letter-spacing:-.025em;max-width:980px}
p{margin:34px 0 0;font-size:30px;color:#d6d3d1;font-weight:500}
.pills{position:absolute;left:80px;top:518px;display:flex;gap:18px}
.pill{display:inline-flex;align-items:center;height:54px;padding:0 26px;border-radius:999px;font-size:24px;font-weight:700}
.wa{background:#15803d;color:#fff}.dom{border:2px solid %(pill)s;color:#fff;font-weight:500}
</style></head><body><div class="glow"></div><div class="wrap">
<div class="logo"><b>L</b><span>Lachgas <em>%(word)s</em></span></div>
<h1>%(h1)s</h1><p>24/7 via WhatsApp · verzegeld bezorgd · uitsluitend 18+</p></div>
<div class="pills"><span class="pill wa">WhatsApp ons</span><span class="pill dom">%(domain)s</span></div></body></html>"""


from string import Template
FONT_BALOO = base64.b64encode(open(os.path.join(HERE, "fonts", "baloo2.woff2"), "rb").read()).decode()
CARTOON = Template("""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'Baloo 2';src:url(data:font/woff2;base64,$font) format('woff2');font-weight:400 800;font-display:block}
html,body{margin:0;width:1200px;height:630px;overflow:hidden}
body{font-family:'Baloo 2',system-ui,sans-serif;background:$paper radial-gradient($dot 3px,transparent 3.4px) 0 0/40px 40px;color:$ink;position:relative}
.card{position:absolute;left:70px;top:58px;width:1060px;height:514px;background:#fff;border:6px solid $ink;border-radius:40px;box-shadow:16px 16px 0 $brand2;transform:rotate(-1deg);padding:52px 64px;box-sizing:border-box}
.logo{display:flex;align-items:center;gap:18px;font-size:36px;font-weight:800}
.logo b{display:inline-flex;width:76px;height:76px;border-radius:20px;background:$brand;border:5px solid $ink;box-shadow:5px 5px 0 $ink;align-items:center;justify-content:center;font-size:46px;color:#fff;transform:rotate(-6deg)}
.logo em{font-style:normal;color:$brand_text}
h1{margin:40px 0 0;font-size:${h1size}px;line-height:1.05;font-weight:800;text-shadow:5px 5px 0 $pop;max-width:900px}
p{margin:24px 0 0;font-size:28px;font-weight:600;color:$ink2}
.pills{position:absolute;left:64px;bottom:46px;display:flex;gap:18px}
.pill{display:inline-flex;align-items:center;height:58px;padding:0 28px;border-radius:999px;font-size:25px;font-weight:700;border:4px solid $ink;box-shadow:4px 4px 0 $ink}
.wa{background:#16a34a;color:#fff}.dom{background:$pop;color:$ink}
.sticker{position:absolute;right:-28px;top:-34px;width:118px;height:118px;border-radius:50%;background:$pop;border:6px solid $ink;display:grid;place-items:center;font-size:34px;font-weight:800;transform:rotate(12deg)}
</style></head><body><div class="card"><div class="sticker">18+</div>
<div class="logo"><b>L</b><span>Lachgas <em>$word</em></span></div>
<h1>$h1</h1><p>24/7 via WhatsApp · verzegeld bezorgd · uitsluitend 18+</p>
<div class="pills"><span class="pill wa">WhatsApp ons</span><span class="pill dom">$domain</span></div></div></body></html>""")


NODE = """const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  for (const j of jobs) {
    await pg.goto('file://' + j.html);
    await pg.waitForTimeout(300);
    await pg.screenshot({ path: j.out, type: 'png' });
    console.log(j.out);
  }
  await b.close();
})();"""


def _rgba(hexcolor, a):
    h = hexcolor.lstrip("#")
    return "rgba(%d,%d,%d,%s)" % (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def main(keys):
    import json, subprocess, tempfile
    tmp = tempfile.mkdtemp(prefix="og_")
    jobs = []
    for key in keys:
        prof = multisite.load_profile(key)
        sj = prof["site_json"]
        h1 = "Lachgas bestellen in<br>" + sj["area_long"]
        size = 72 if len(sj["area_long"]) <= 20 else 60
        html = os.path.join(tmp, key + ".html")
        pal = sj.get("palette")
        colors = ({"bg": pal["dark"], "glow1": _rgba(pal["brand2"], .62), "glow2": _rgba(pal["brand"], .32), "box": pal["brand"], "word_color": pal["accent"], "pill": pal["pill"]}
                  if pal and "dark" in pal else {"bg": "#1c1917", "glow1": "rgba(226,86,42,.62)", "glow2": "rgba(180,53,15,.32)", "box": "#b4350f", "word_color": "#e2562a", "pill": "#57534e"})
        if pal and pal.get("style") == "cartoon":
            open(html, "w", encoding="utf-8").write(CARTOON.substitute(pal, font=FONT_BALOO, word=sj["word"], h1=h1, domain=sj["host"], h1size=66 if len(sj["area_long"]) <= 20 else 56))
        else:
            open(html, "w", encoding="utf-8").write(HTML % dict(colors, font=FONT, word=sj["word"], h1=h1, domain=sj["host"], h1size=size))
        jobs.append({"html": html, "out": os.path.join(HERE, "og", "og-lachgas-%s.png" % key)})
    os.makedirs(os.path.join(HERE, "og"), exist_ok=True)
    js = os.path.join(tmp, "shot.js")
    open(js, "w").write(NODE)
    subprocess.run(["node", js, json.dumps(jobs)], check=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["drenthe", "flevoland", "friesland", "gelderland", "overijssel", "zeeland", "breda", "enschede", "zwolle", "brussel"])
