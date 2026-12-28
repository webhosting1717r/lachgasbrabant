# -*- coding: utf-8 -*-
"""Gedeelde basis voor siteprofielen: leidt site.json en de standaardsleuven af uit een handvol gegevens."""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import multisite
from themes import theme_json

WA = "31684029780"
WA_DISPLAY = "+31 6 84029780"
TODAY = "2026-12-28"
MONTH_NL = "december 2026"
CARE = {
    "vnn": ("VNN", "https://www.vnn.nl", "vnn.nl", "de instelling voor verslavingszorg in Groningen, Friesland en Drenthe", "de verslavingszorg in Noord-Nederland"),
    "tactus": ("Tactus", "https://www.tactus.nl", "tactus.nl", "de instelling voor verslavingszorg in Overijssel, Gelderland en Flevoland", "de verslavingszorg in Oost-Nederland en Flevoland"),
    "iriszorg": ("IrisZorg", "https://www.iriszorg.nl", "iriszorg.nl", "de instelling voor verslavingszorg in Gelderland", "de verslavingszorg in Gelderland"),
    "emergis": ("Emergis", "https://www.emergis.nl", "emergis.nl", "de Zeeuwse instelling voor geestelijke gezondheidszorg en verslavingszorg", "de verslavingszorg in Zeeland"),
    "novadic": ("Novadic-Kentron", "https://www.novadic-kentron.nl", "novadic-kentron.nl", "de regionale instelling voor verslavingszorg", "de verslavingszorg in de provincie"),
    "druglijn": ("De DrugLijn", "https://www.druglijn.be", "druglijn.be", "de anonieme informatie- en advieslijn van het Vlaams expertisecentrum Alcohol en andere Drugs (VAD)", "de hulpverlening in Brussel"),
}


def make(key, domain, word, area, adj, region, geo_region, place, care, slots, *, brand=None, city=None, country="NL", geo=None, area_long=None,
         coverage_label=None, all_places_label=None, menu_note=None, pay="Contant, Tikkie", pay_short="Contant of Tikkie bij levering",
         legal_slug="is-lachgas-legaal-in-nederland", legal_anchor="is lachgas legaal in Nederland", lang=("nl", "nl", "nl-NL", "nl_NL"),
         care_spread=None, overrides=None, forbidden=None, de_prov="de provincie", de_hele_prov="de hele provincie", og_alt=None, home_title=None, extra_json=None):
    brand = brand or "Lachgas " + word
    area_long = area_long or "heel " + area
    cname, curl, chost, cdesc1, cdesc2 = CARE[care]
    S = dict(multisite.brabant_slots())  # Brabant-waarden als vangnet; alles hieronder overschrijft
    S.update({
        "BRAND": brand, "HOST": domain, "AREA": area, "ADJ": adj, "WORD": word, "DE_PROV": de_prov, "DE_HELE_PROV": de_hele_prov,
        "SLUG_REGELS": "lachgas-regels-per-gemeente-" + key, "SLUG_INLEVEREN": "lege-lachgastank-inleveren-" + key,
        "SLUG_LEGAAL": legal_slug, "LEGAAL_ANCHOR": legal_anchor,
        "CARE_URL": curl, "CARE_HOST": chost, "CARE_NAME": cname, "CARE_DESC1": cdesc1, "CARE_DESC2": cdesc2,
        "CARE_SPREAD": care_spread or cdesc1,
    })
    S.update(slots)
    missing = [k for k in multisite.brabant_slots() if S[k] == multisite.brabant_slots()[k] and k not in ("SLUG_LEGAAL", "LEGAAL_ANCHOR", "DE_PROV", "DE_HELE_PROV", "KOSTUUM", "FEST_DESC_Q", "FEST_CROWD", "FEST_LIST", "BUSY1", "BUSY2", "CARNAVAL_ENFORCE", "CARNAVAL_FAQ_Q", "CARNAVAL_FAQ_A", "KONINGSDAG_P", "BORDER_DESC")]
    if missing and key not in ("brabant", "breda"):  # Breda ligt in Brabant: adjectief en verslavingszorg mogen gelijk zijn
        raise SystemExit("profiel %s: sleuven nog op Brabant-waarde: %s" % (key, missing))
    site_json = {
        "key": key, "brand": brand, "host": domain, "site": "https://" + domain, "word": word, "wa": WA, "wa_display": WA_DISPLAY, "mail": "info@" + domain,
        "keyword": "lachgas " + word.lower(), "alt_names": [domain], "home_title": home_title or "%s | Lachgas bestellen, bezorgd via WhatsApp" % brand,
        "html_lang": lang[0], "hl": lang[1], "lang": lang[2], "locale": lang[3], "country": country, "payment": pay, "pay_short": pay_short,
        "same_as": [], "extra_service": [], "family": "prov", "domain": "https://" + domain, "area_dirs": ["lachgas-bezorgen"],
        "city": city, "region": region, "region_long": area_long, "area": area, "area_long": area_long, "geo_region": geo_region, "place": place, "geo": geo,
        "theme": "#1c1917", "accent": "#b4350f", "og": "/assets/og-lachgas-%s.png" % key, "logo": "/assets/icon-512.png", "apple": "/assets/apple-touch-icon.png",
        "og_alt": og_alt or "%s: lachgas bestellen in %s, bezorgd via WhatsApp" % (brand, area_long),
        "today": TODAY, "month_nl": MONTH_NL, "indexnow": hashlib.sha256(("indexnow-" + domain).encode()).hexdigest()[:32],
        "menu_note": menu_note or "In de grote %s steden meestal binnen 15 tot 25 minuten" % adj, "legal_slug": legal_slug,
        "all_places_label": all_places_label or "Alle plaatsen in " + area, "coverage_label": coverage_label or "Heel " + area,
    }
    site_json.update(extra_json or {})  # bijv. een kleurthema uit themes.py
    forb = [r"\[\[", r"Lachgas Brabant\b", r"lachgasbrabant", r"Oeteldonk|Kruikenstad|Lampegat", r"Baarle-Nassau", r"og-lachgas-brabant"]
    if care != "novadic":  # Breda gebruikt bewust Novadic-Kentron
        forb.append(r"Novadic")
    if key not in ("breda",):
        # "Noord-Brabant" als buurprovincie (Zeeland, Gelderland) mag; elke andere Brabant-verwijzing niet
        forb += [r"(?<!Noord-)Brabant", r"heel Noord-Brabant", r"provincie Noord-Brabant", r"Kielegat", r"Tilburg", r"Eindhoven", r"Hertogenbosch", r"Den Bosch", r"\bBoxmeer\b", r"Werkendam", r"\bBudel\b", r"Kempen", r"Langstraat", r"Land van Cuijk"]
    return {"key": key, "domain": domain, "site_json": site_json, "slots": S, "overrides": list(overrides or []), "forbidden": forb + list(forbidden or [])}
