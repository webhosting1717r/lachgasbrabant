# -*- coding: utf-8 -*-
"""Kleurthema's voor zustersites met een eigen uitstraling. Een thema verandert alleen CSS-variabelen, de kleur-metadata
(theme-color, manifest, favicon, iconen) en de og-afbeelding; HTML, inhoud, schema en laadgedrag blijven gelijk aan de
andere sites. Sites zonder thema houden de Brabant-stijl."""

PALETTES = {
    # teal met amber: fris en warm
    "breda": dict(bg="#f3faf8", line="#d5e9e5", brand="#0f766e", brand2="#14b8a6", soft="#d7f1ec", dark="#0c3d3a", dark2="#115e59",
                  ink="#102a28", ink2="#2f4f4c", muted="#5f7f7b", hdr="rgba(243,250,248,.92)", hero_to="#e3f4f0",
                  glow="rgba(245,158,11,.45)", accent="#f59e0b", notice="#a7dcd3", shadow="rgba(12,61,58,.12)", pill="#2f6f6a"),
    # indigo met zonnig geel: helder en rustig
    "overijssel": dict(bg="#f6f7fd", line="#dde1f3", brand="#4338ca", brand2="#6366f1", soft="#e4e6fb", dark="#1e1b4b", dark2="#312e81",
                       ink="#17163a", ink2="#3b3a63", muted="#6b6a8f", hdr="rgba(246,247,253,.92)", hero_to="#e9ebfa",
                       glow="rgba(250,204,21,.42)", accent="#facc15", notice="#c3c7f0", shadow="rgba(30,27,75,.12)", pill="#4b478a"),
    # pruim met goud: warm en herkenbaar
    "gelderland": dict(bg="#fcf8fb", line="#ecdde8", brand="#7e22ce", brand2="#a855f7", soft="#f1e6fa", dark="#3b0764", dark2="#581c87",
                       ink="#2a1238", ink2="#4a3657", muted="#7a6a85", hdr="rgba(252,248,251,.92)", hero_to="#f4eaf9",
                       glow="rgba(251,191,36,.42)", accent="#fbbf24", notice="#d9bfea", shadow="rgba(59,7,100,.12)", pill="#6b3f8f"),
}

CSS = (
    ":root{--bg:%(bg)s;--line:%(line)s;--brand:%(brand)s;--brand-2:%(brand2)s;--brand-soft:%(soft)s;--dark:%(dark)s;--ink:%(ink)s;--ink-2:%(ink2)s;--muted:%(muted)s}"
    ".hdr{background:%(hdr)s;border-top:3px solid transparent;border-image:linear-gradient(90deg,var(--brand),var(--brand-2),%(accent)s) 1}"
    ".hero{background:linear-gradient(180deg,#fff 0%%,%(hero_to)s 100%%)}"
    ".hero-card{background:linear-gradient(160deg,var(--dark) 0%%,%(dark2)s 100%%)}"
    ".phead{background:linear-gradient(135deg,var(--dark) 0%%,%(dark2)s 100%%)}"
    ".hero-card::after,.phead::before{background:radial-gradient(circle,%(glow)s,transparent 70%%)}"
    ".checks li::before,.tag{background:var(--brand)}"
    ".notice{border-color:%(notice)s}"
    "a.card:hover{box-shadow:0 14px 34px %(shadow)s}"
    ".sec-head .tag{background:linear-gradient(90deg,var(--brand),var(--brand-2))}"
    ".usp>div{border-top:3px solid var(--brand-2)}"
    ".usp .ico{border:0;padding:0;width:44px;height:44px;border-radius:12px;background:var(--brand-soft);color:var(--brand);display:grid;place-items:center}"
)


def theme_json(key):
    """Extra sleutels voor site.json van een site met thema."""
    p = PALETTES[key]
    return {"theme": p["dark"], "accent": p["brand"], "bg": p["bg"], "extra_css": CSS % p, "palette": p}
