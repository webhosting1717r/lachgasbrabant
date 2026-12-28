#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Controleert de regiocontent van één site (_build/multisite/regio/<key>/): schema, slugs, links en verboden termen.
Gebruik: python3 _build/multisite/validate_regio.py <key>"""
import importlib.util, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GENERIC_PATHS = {"/", "/bezorggebied/", "/lachgas-tanks/", "/lachgas-tanks/2kg/", "/lachgas-tanks/4kg/", "/lachgas-tanks/10kg/", "/informatie/", "/service/",
                 "/veelgestelde-vragen/", "/contact/", "/over-ons/", "/algemene-voorwaarden/", "/privacy/", "/sitemap/"}
GENERIC_PATHS |= {"/service/%s/" % s for s in ("spoedbezorging", "nachtbezorging", "weekendbezorging", "feestdagen-en-evenementen", "betalen-bij-levering", "leeftijdscontrole-18-plus",
                                               "bestellen-via-whatsapp", "bezorgtijden-per-regio", "zakelijk-bestellen", "bezorgvoorwaarden", "bestelling-wijzigen-of-annuleren", "veilig-bestellen-oplichting-herkennen")}
GENERIC_PATHS |= {"/veelgestelde-vragen/%s/" % s for s in ("bestellen", "bezorgen", "betalen", "veiligheid", "regels")}
GENERIC_ARTICLES = ["wat-is-lachgas", "lachgas-en-vitamine-b12", "lachgas-bijwerkingen-en-eerste-hulp", "lachgas-en-alcohol", "lachgas-in-het-verkeer", "lachgastank-bewaren-en-vervoeren",
                    "lachgas-bij-kou-en-warmte", "tank-versus-patronen", "lachgas-en-het-milieu", "problematisch-lachgasgebruik-hulp", "geschiedenis-van-lachgas", "eerste-keer-lachgas-bestellen",
                    "lachgas-mythes-en-feiten", "lachgas-voor-ouders", "de-dag-na-lachgas", "lachgas-en-mentale-gezondheid", "lachgas-op-festivals-en-evenementen",
                    "betrouwbare-lachgas-bezorgservice-herkennen", "begrippenlijst-lachgas", "feest-thuis-zonder-overlast", "veiligheid-en-gezondheid", "regels-en-wetgeving"]
EXTERNAL_OK = ("https://www.rijksoverheid.nl", "https://www.drugsinfo.nl", "https://www.trimbos.nl", "https://www.vnn.nl", "https://www.tactus.nl", "https://www.iriszorg.nl", "https://www.emergis.nl", "https://www.novadic-kentron.nl", "https://www.belgium.be", "https://www.druglijn.be", "https://www.vad.be",
               "https://www.health.belgium.be", "https://www.politie.be", "https://www.brussel.be", "https://www.be.brussels")
HTML_OK = re.compile(r"</?(strong|a)(\s+href=\"[^\"]*\")?>")


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def texts(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from texts(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from texts(v)


def validate(key, slots=None, forbidden=()):
    d = os.path.join(HERE, "regio", key)
    sys.path.insert(0, d)
    errs = []
    files = sorted(f for f in os.listdir(d) if f.endswith(".py"))
    need = {"core.py", "_regio.py"}
    if not need <= set(files):
        return ["ontbrekende bestanden: %s" % (need - set(files))]
    core = load(os.path.join(d, "core.py"))
    regio = load(os.path.join(d, "_regio.py"))
    areas = []
    for f in files:
        if f.startswith("areas_"):
            areas += list(load(os.path.join(d, f)).AREAS)
    slots = slots or {}
    slug_regels = slots.get("SLUG_REGELS", "lachgas-regels-per-gemeente-" + key)
    slug_inleveren = slots.get("SLUG_INLEVEREN", "lege-lachgastank-inleveren-" + key)
    slug_legaal = slots.get("SLUG_LEGAAL", "is-lachgas-legaal-in-nederland")
    articles = GENERIC_ARTICLES + [slug_regels, slug_inleveren, slug_legaal]
    services = ["spoedbezorging", "nachtbezorging", "weekendbezorging", "feestdagen-en-evenementen", "betalen-bij-levering", "leeftijdscontrole-18-plus", "bestellen-via-whatsapp",
                "bezorgtijden-per-regio", "zakelijk-bestellen", "bezorgvoorwaarden", "bestelling-wijzigen-of-annuleren", "veilig-bestellen-oplichting-herkennen"]
    hubs = core.HUBS
    ok_paths = set(GENERIC_PATHS) | {"/informatie/%s/" % a for a in articles} | {"/bezorggebied/%s/" % h["slug"] for h in hubs} | {"/lachgas-bezorgen/%s/" % p["slug"] for p in areas}
    # HOME / AREA_INDEX
    for k in ("title", "description", "kicker", "h1", "lead", "checks", "card_title", "card_facts", "usps", "regions_h2", "regions_text", "cities_h2", "cities_text", "city_slugs",
              "tanks_h2", "tanks_text", "steps_h2", "steps_text", "steps", "why_h2", "why_text", "why_cards", "info_h2", "info_text", "info_slugs", "faq_h2", "faq_text", "faq", "svc_text"):
        if k not in core.HOME and not (k == "svc_text" and key == "brabant"): errs.append("HOME mist %s" % k)
    for k in ("title", "description", "h1", "lead", "intro", "faq"):
        if k not in core.AREA_INDEX: errs.append("AREA_INDEX mist %s" % k)
    if len(core.HOME.get("usps", [])) != 4: errs.append("HOME.usps moet 4 items hebben")
    if len(core.HOME.get("steps", [])) != 3: errs.append("HOME.steps moet 3 items hebben")
    if len(core.HOME.get("why_cards", [])) != 3: errs.append("HOME.why_cards moet 3 items hebben")
    if len(core.HOME.get("card_facts", [])) != 4: errs.append("HOME.card_facts moet 4 items hebben")
    if not 4 <= len(core.HOME.get("faq", [])) <= 8: errs.append("HOME.faq: 4 tot 8 vragen")
    for s in core.HOME.get("city_slugs", []):
        if s not in {p["slug"] for p in areas}: errs.append("HOME.city_slugs onbekend: " + s)
    if not 6 <= len(core.HOME.get("city_slugs", [])) <= 12: errs.append("HOME.city_slugs: 6 tot 12 plaatsen")
    for s in core.HOME.get("info_slugs", []):
        if s not in articles: errs.append("HOME.info_slugs onbekend: " + s)
    if len(core.HOME.get("info_slugs", [])) != 6: errs.append("HOME.info_slugs moet 6 slugs hebben")
    for c in core.HOME.get("why_cards", []):
        if len(c) != 4: errs.append("why_card moet 4 velden hebben: %r" % (c[:1],))
        elif c[0] not in ok_paths: errs.append("why_card pad onbekend: " + c[0])
    # HUBS
    if len(hubs) != 4: errs.append("HUBS moet precies 4 regio's bevatten (nu %d)" % len(hubs))
    for h in hubs:
        for k in ("slug", "name", "title", "description", "h1", "lead", "card", "intro", "places", "gemeenten", "faq"):
            if k not in h: errs.append("hub %s mist %s" % (h.get("slug"), k))
        if not re.fullmatch(r"[a-z0-9-]+", h.get("slug", "")): errs.append("hub slug ongeldig: %r" % h.get("slug"))
        if len(h.get("intro", [])) != 3: errs.append("hub %s: intro moet 3 alinea's hebben" % h.get("slug"))
        if not 3 <= len(h.get("faq", [])) <= 6: errs.append("hub %s: 3 tot 6 faq" % h.get("slug"))
        for p in h.get("places", []):
            if p not in {a["slug"] for a in areas}: errs.append("hub %s: plaats onbekend %s" % (h.get("slug"), p))
            elif next(a for a in areas if a["slug"] == p)["region"] != h["slug"]: errs.append("hub %s: plaats %s heeft andere region" % (h.get("slug"), p))
        if not 3 <= len(h.get("places", [])) <= 30: errs.append("hub %s: 3 tot 30 plaatsen" % h.get("slug"))
        for g in h.get("gemeenten", []):
            if len(g) != 3 or g[2] != "meestal binnen 15 tot 25 minuten": errs.append("hub %s: gemeente-rij moet [naam, kernen, 'meestal binnen 15 tot 25 minuten'] zijn: %r" % (h.get("slug"), g[:1]))
        if len(h.get("gemeenten", [])) < 2: errs.append("hub %s: minstens 2 gemeenten/deelgebieden" % h.get("slug"))
        if "gemeenten_kop" in h and (len(h["gemeenten_kop"]) != 3 or not all(isinstance(x, str) for x in h["gemeenten_kop"])): errs.append("hub %s: gemeenten_kop moet 3 teksten hebben" % h.get("slug"))
    # AREAS
    slugs = [a["slug"] for a in areas]
    if len(set(slugs)) != len(slugs): errs.append("dubbele plaats-slugs")
    if not 16 <= len(areas) <= 70: errs.append("16 tot 70 plaatsen verwacht (nu %d)" % len(areas))
    for a in areas:
        for k in ("slug", "name", "kind", "region", "gemeente", "title", "description", "h1", "lead", "intro", "levertijd", "faq", "nearby", "lat", "lon"):
            if k not in a: errs.append("plaats %s mist %s" % (a.get("slug"), k))
        if not ("wijken" in a or "kernen" in a): errs.append("plaats %s mist wijken/kernen" % a.get("slug"))
        if a.get("kind") not in ("stad", "dorp", "wijk"): errs.append("plaats %s: kind moet stad/dorp/wijk zijn" % a.get("slug"))
        if a.get("region") not in {h["slug"] for h in hubs}: errs.append("plaats %s: region onbekend %s" % (a.get("slug"), a.get("region")))
        if a.get("levertijd") != "meestal binnen 15 tot 25 minuten": errs.append("plaats %s: levertijd moet 'meestal binnen 15 tot 25 minuten' zijn" % a.get("slug"))
        if len(a.get("intro", [])) != 3: errs.append("plaats %s: intro moet 3 alinea's hebben" % a.get("slug"))
        w = sum(len(x.split()) for x in a.get("intro", []))
        if w < 150: errs.append("plaats %s: intro te kort (%d woorden, minimaal 150)" % (a.get("slug"), w))
        if len(a.get("faq", [])) != 3: errs.append("plaats %s: precies 3 faq" % a.get("slug"))
        if not 2 <= len(a.get("nearby", [])) <= 4: errs.append("plaats %s: 2 tot 4 nearby" % a.get("slug"))
        for n in a.get("nearby", []):
            if n not in slugs: errs.append("plaats %s: nearby onbekend %s" % (a.get("slug"), n))
            if n == a.get("slug"): errs.append("plaats %s: nearby verwijst naar zichzelf" % a.get("slug"))
        if not (isinstance(a.get("lat"), (int, float)) and isinstance(a.get("lon"), (int, float))): errs.append("plaats %s: lat/lon moeten getallen zijn" % a.get("slug"))
        if not re.fullmatch(r"[a-z0-9-]+", a.get("slug", "")): errs.append("plaats slug ongeldig: %r" % a.get("slug"))
        if len(a.get("title", "")) > 70: errs.append("plaats %s: title langer dan 70 tekens" % a.get("slug"))
        if not 90 <= len(a.get("description", "")) <= 170: errs.append("plaats %s: description 90-170 tekens (nu %d)" % (a.get("slug"), len(a.get("description", ""))))
    for h in hubs:
        in_hub = [a for a in areas if a["region"] == h["slug"]]
        if not in_hub: errs.append("hub %s heeft geen plaatsen" % h["slug"])
    # regio-artikel
    art = regio.ARTICLE_REGELS
    if not isinstance(art, dict): errs.append("ARTICLE_REGELS moet een dict zijn")
    else:
        for k in ("slug", "label", "title", "description", "h1", "lead", "sections", "note", "related"):
            if k not in art: errs.append("ARTICLE_REGELS mist %s" % k)
        if art.get("slug") != slug_regels: errs.append("ARTICLE_REGELS.slug moet %s zijn" % slug_regels)
        if not 4 <= len(art.get("sections", [])) <= 8: errs.append("ARTICLE_REGELS: 4 tot 8 secties")
        for s in art.get("sections", []):
            if "h2" not in s or "paragraphs" not in s: errs.append("ARTICLE_REGELS sectie mist h2/paragraphs")
        for r in art.get("related", []):
            if r not in articles and r not in services: errs.append("ARTICLE_REGELS.related onbekend: " + r)
        w = sum(len(p.split()) for s in art.get("sections", []) for p in s.get("paragraphs", []))
        if w < 550: errs.append("ARTICLE_REGELS te kort (%d woorden, minimaal 550)" % w)
    # teksten: links, html, levertijd, verboden termen
    for src, obj in (("core", {"HOME": core.HOME, "AREA_INDEX": core.AREA_INDEX, "HUBS": core.HUBS}), ("areas", areas), ("regio", art)):
        for t in texts(obj):
            for href in re.findall(r'href="([^"]*)"', t):
                if href.startswith("http"):
                    if not href.startswith(EXTERNAL_OK): errs.append("%s: externe link niet toegestaan: %s" % (src, href))
                elif href not in ok_paths: errs.append("%s: interne link bestaat niet: %s" % (src, href))
            for tag in re.findall(r"<[^>]+>", t):
                if not HTML_OK.fullmatch(tag): errs.append("%s: html niet toegestaan: %s" % (src, tag))
            if re.search(r"\b(binnen|in) (\d+|een) (uur|minuten|minuut)\b", t) and "15 tot 25 minuten" not in t and "15-25" not in t:
                errs.append("%s: afwijkende levertijd in tekst: %r" % (src, t[:80]))
            for f in forbidden:
                if re.search(f, t): errs.append("%s: verboden term %r in %r" % (src, f, t[:80]))
    return sorted(set(errs))


if __name__ == "__main__":
    key = sys.argv[1]
    forb = []
    pf = os.path.join(HERE, "profiles", key + ".py")
    slots = None
    if os.path.exists(pf):
        sys.path.insert(0, HERE)
        import multisite
        prof = multisite.load_profile(key)
        forb = prof["forbidden"]; slots = prof["slots"]
    errs = validate(key, slots, forb)
    print("%s: %d problemen" % (key, len(errs)))
    for e in errs[:80]:
        print(" - " + e)
    sys.exit(1 if errs else 0)
