#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Maakt de png-iconen (512, 192 en apple-touch 180) in de merkkleur van een site met thema, uit dezelfde vorm als
favicon.svg. Uitvoer: _build/multisite/brand/<key>/. Gebruik: python3 _build/multisite/make_icons.py breda [...]"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import multisite

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="%s"/><path d="M21 15h8.6v26.4H45V49H21z" fill="#fff"/></svg>'
NODE = """const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const b = await chromium.launch();
  for (const j of jobs) {
    const pg = await b.newPage({ viewport: { width: j.size, height: j.size }, deviceScaleFactor: 1 });
    await pg.setContent('<html><body style="margin:0;background:transparent">' + j.svg.replace('<svg ', '<svg width="' + j.size + '" height="' + j.size + '" ') + '</body></html>');
    await pg.screenshot({ path: j.out, omitBackground: true });
    await pg.close();
  }
  await b.close();
})();"""


def main(keys):
    jobs = []
    for key in keys:
        sj = multisite.load_profile(key)["site_json"]
        out = os.path.join(HERE, "brand", key)
        os.makedirs(out, exist_ok=True)
        svg = sj.get("favicon_svg") or SVG % sj["accent"]
        for name, size in (("icon-512.png", 512), ("icon-192.png", 192), ("apple-touch-icon.png", 180)):
            jobs.append({"svg": svg, "size": size, "out": os.path.join(out, name)})
    js = os.path.join(tempfile.mkdtemp(prefix="icons_"), "icons.js")
    open(js, "w").write(NODE)
    subprocess.run(["node", js, json.dumps(jobs)], check=True)
    for j in jobs:
        print(j["out"])


if __name__ == "__main__":
    main(sys.argv[1:] or ["breda", "overijssel", "gelderland"])
