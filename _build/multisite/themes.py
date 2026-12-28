# -*- coding: utf-8 -*-
"""Cartoonstijl voor zustersites met een eigen uitstraling. Een site met thema krijgt een andere stylesheet (styles/cartoon.css),
andere lettertypen (Baloo 2 en Nunito, zelf gehost) en een eigen palet; favicon, iconen, manifest en og-afbeelding volgen dat
palet. HTML, inhoud, interne links, schema en laadgedrag blijven gelijk aan de andere sites. Sites zonder thema houden de
Brabant-stijl."""

PALETTES = {
    # hemelsblauw met zonnig geel en koraal
    "breda": dict(paper="#eaf5ff", dot="#c9e0f6", ink="#1c2b4b", ink2="#334468", muted="#5d6d8c", brand="#2f80ed", brand_text="#1a5fc4",
                  brand2="#ff6b57", pop="#ffd23f", soft="#d9eaff", pop_soft="#fff4c7"),
    # mandarijn met druif en citroen
    "overijssel": dict(paper="#fff6ec", dot="#ffdcc0", ink="#2b1d3a", ink2="#44365a", muted="#6e6280", brand="#ff8c42", brand_text="#c2561a",
                       brand2="#7c4dff", pop="#ffe066", soft="#ffe6d1", pop_soft="#fff6c9"),
    # framboos met turkoois en geel
    "gelderland": dict(paper="#fff0f5", dot="#ffd0e0", ink="#2a1a2f", ink2="#46344b", muted="#6f5f74", brand="#e63f7e", brand_text="#b8215f",
                       brand2="#26b2bf", pop="#ffd93d", soft="#ffe0ec", pop_soft="#fff5c8"),
}

ROOT_CSS = (":root{--paper:%(paper)s;--dot:%(dot)s;--ink:%(ink)s;--ink-2:%(ink2)s;--muted:%(muted)s;--line:%(ink)s;--brand:%(brand)s;"
            "--brand-text:%(brand_text)s;--brand-2:%(brand2)s;--pop:%(pop)s;--soft:%(soft)s;--pop-soft:%(pop_soft)s;"
            "--sc-soft:%(sc_soft)s;--sc-paper:%(sc_paper)s;--sc-white:%(sc_white)s;--sc-brand2:%(sc_brand2)s;--sc-ink:%(sc_ink)s;"
            "--star:%(star)s;--squiggle:%(squiggle)s}")


def _uri(svg):
    """Een svg als data-uri voor in css."""
    return 'url("data:image/svg+xml,%s")' % svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E").replace(" ", "%20")


def scallop(fill, stroke):
    """Tegel van 48x28 met een halve cirkel: naast elkaar herhaald geeft dat een wolkrand (bobbels omhoog)."""
    return _uri("<svg xmlns='http://www.w3.org/2000/svg' width='48' height='28' viewBox='0 0 48 28'>"
                "<path d='M0 26a24 24 0 0 1 48 0v2H0z' fill='%s'/><path d='M0 26a24 24 0 0 1 48 0' fill='none' stroke='%s' stroke-width='3'/></svg>" % (fill, stroke))


def star(fill, stroke):
    return _uri("<svg xmlns='http://www.w3.org/2000/svg' viewBox='-2 -2 28 28'>"
                "<path d='M12 0l2.6 9.4L24 12l-9.4 2.6L12 24l-2.6-9.4L0 12l9.4-2.6z' fill='%s' stroke='%s' stroke-width='2' stroke-linejoin='round'/></svg>" % (fill, stroke))


def squiggle(stroke):
    return _uri("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 120 12'>"
                "<path d='M2 8c10-8 20-8 30 0s20 8 30 0 20-8 30 0 20 8 26 0' fill='none' stroke='%s' stroke-width='4' stroke-linecap='round'/></svg>" % stroke)


def decorations(p):
    return dict(sc_soft=scallop(p["soft"], p["ink"]), sc_paper=scallop(p["paper"], p["ink"]), sc_white=scallop("#fff", p["ink"]),
                sc_brand2=scallop(p["brand2"], p["ink"]), sc_ink=scallop(p["ink"], p["pop"]), star=star(p["pop"], p["ink"]), squiggle=squiggle(p["brand2"]))

FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect x="3" y="3" width="58" height="58" rx="16" fill="%(brand)s" stroke="%(ink)s" stroke-width="4"/>'
           '<path d="M21 15h8.6v26.4H45V49H21z" fill="#fff" stroke="%(ink)s" stroke-width="3" stroke-linejoin="round"/>'
           '<circle cx="50" cy="14" r="7" fill="%(pop)s" stroke="%(ink)s" stroke-width="3"/></svg>')


def theme_json(key):
    """Extra sleutels voor site.json van een site met cartoonstijl."""
    p = dict(PALETTES[key], style="cartoon")
    return {"style": "cartoon", "theme": p["brand"], "accent": p["brand"], "bg": p["paper"], "extra_css": ROOT_CSS % dict(p, **decorations(p)),
            "favicon_svg": FAVICON % p, "palette": p}
