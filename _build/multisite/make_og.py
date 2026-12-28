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
body{font-family:Manrope,system-ui,sans-serif;background:#1c1917;color:#fff;position:relative}
.glow{position:absolute;right:-120px;top:-60px;width:620px;height:620px;border-radius:50%%;background:radial-gradient(circle at center,rgba(226,86,42,.62) 0%%,rgba(180,53,15,.32) 38%%,rgba(28,25,23,0) 68%%)}
.wrap{position:absolute;left:80px;top:88px;right:80px}
.logo{display:flex;align-items:center;gap:18px;font-size:34px;font-weight:800;letter-spacing:-.01em}
.logo b{display:inline-flex;width:74px;height:74px;border-radius:18px;background:#b4350f;align-items:center;justify-content:center;font-size:44px;font-weight:800;color:#fff}
.logo em{font-style:normal;color:#e2562a}
h1{margin:62px 0 0;font-size:%(h1size)dpx;line-height:1.08;font-weight:800;letter-spacing:-.025em;max-width:980px}
p{margin:34px 0 0;font-size:30px;color:#d6d3d1;font-weight:500}
.pills{position:absolute;left:80px;top:518px;display:flex;gap:18px}
.pill{display:inline-flex;align-items:center;height:54px;padding:0 26px;border-radius:999px;font-size:24px;font-weight:700}
.wa{background:#15803d;color:#fff}.dom{border:2px solid #57534e;color:#fff;font-weight:500}
</style></head><body><div class="glow"></div><div class="wrap">
<div class="logo"><b>L</b><span>Lachgas <em>%(word)s</em></span></div>
<h1>%(h1)s</h1><p>24/7 via WhatsApp · verzegeld bezorgd · uitsluitend 18+</p></div>
<div class="pills"><span class="pill wa">WhatsApp ons</span><span class="pill dom">%(domain)s</span></div></body></html>"""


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
        open(html, "w", encoding="utf-8").write(HTML % {"font": FONT, "word": sj["word"], "h1": h1, "domain": sj["host"], "h1size": size})
        jobs.append({"html": html, "out": os.path.join(HERE, "og", "og-lachgas-%s.png" % key)})
    os.makedirs(os.path.join(HERE, "og"), exist_ok=True)
    js = os.path.join(tmp, "shot.js")
    open(js, "w").write(NODE)
    subprocess.run(["node", js, json.dumps(jobs)], check=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["drenthe", "flevoland", "friesland", "gelderland", "overijssel", "zeeland", "breda", "enschede", "zwolle", "brussel"])
