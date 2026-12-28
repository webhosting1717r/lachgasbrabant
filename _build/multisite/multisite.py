#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Multisite: bouwt uit de Brabant-generator en -content zelfstandige regiosites.

Werkwijze
  1. make_templates()  : leest de generieke contentmodules van Brabant (_build/content/*.py, behalve core.py en
                         areas_*.py) en vervangt alle regiospecifieke zinsdelen door sleuven [[NAAM:q]].
                         Het regio-artikel "lachgas-regels-per-gemeente-brabant" wordt uit articles_a.py gelicht en
                         als ARTICLE_REGELS uit _regio.py geladen (per site eigen tekst).
  2. render_site(key)  : vult de sjablonen met de sleufwaarden uit profiles/<key>.py, past de letterlijke
                         vervangingen ("overrides") toe en zet een complete sitemap neer in sites/<domein>/:
                         eigen _build/ (generator + master/site.json + content), assets, en de gebouwde site.
  3. check_site(key)   : controleert op onvervulde sleuven, verboden (Brabant-)termen en kapotte interne links.

Gebruik (vanuit de repo-root):
  python3 _build/multisite/multisite.py templates            # sjablonen (opnieuw) maken uit de Brabant-content
  python3 _build/multisite/multisite.py build drenthe ...    # sites bouwen (zonder argument: alle profielen)
  python3 _build/multisite/multisite.py check-brabant        # regressietest: Brabant via de sjablonen = huidige site
"""
import importlib.util, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.dirname(HERE)                 # _build/
ROOT = os.path.dirname(BUILD)                 # repo-root (Brabant)
CONTENT = os.path.join(BUILD, "content")
TPL = os.path.join(HERE, "templates")
PROFILES = os.path.join(HERE, "profiles")
REGIO = os.path.join(HERE, "regio")           # per site: core.py, areas_*.py, _regio.py
SITES = os.path.join(ROOT, "sites")

GENERIC = ["articles_a.py", "articles_b.py", "articles_kennis.py", "services.py", "services_extra.py", "faq_pages.py", "tanks_legal.py"]
REGELS_SLUG = "lachgas-regels-per-gemeente-brabant"


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


def line_value(fname, marker, offset=0):
    """Inhoud van de Python-string op de regel (plus offset) die marker bevat: tekst tussen eerste en laatste aanhalingsteken."""
    lines = read(os.path.join(CONTENT, fname)).split("\n")
    for i, l in enumerate(lines):
        if marker in l:
            l = lines[i + offset].strip()
            q = l[min(x for x in (l.find("'"), l.find('"')) if x >= 0)]
            a = l.find(q); b = l.rfind(q)
            return unescape(l[a + 1:b], q)
    raise KeyError((fname, marker))


def escape(v, q):
    if q == "t":
        return v
    return v.replace("\\", "\\\\").replace(q, "\\" + q)


def unescape(v, q):
    return v.replace("\\" + q, q).replace("\\\\", "\\")


def quote_style(line):
    s = line.strip()
    if '"""' in s:
        return "t"
    if s.startswith("#") or not s:
        return "t"
    a, b = s.find("'"), s.find('"')
    if a < 0 and b < 0:
        return "t"
    if a < 0:
        return '"'
    if b < 0:
        return "'"
    return "'" if a < b else '"'


# --- sleuven: naam -> Brabant-waarde (onontsnapte tekst) -----------------------------------------------------
def brabant_slots():
    S = {}
    # merk en gebied
    S["BRAND"] = "Lachgas Brabant"
    S["HOST"] = "lachgasbrabant.nl"
    S["AREA"] = "Noord-Brabant"
    S["ADJ"] = "Brabantse"
    S["WORD"] = "Brabant"
    S["DE_HELE_PROV"] = "de hele provincie"
    S["DE_PROV"] = "de provincie"
    # slugs en ankers
    S["SLUG_REGELS"] = REGELS_SLUG
    S["SLUG_INLEVEREN"] = "lege-lachgastank-inleveren-brabant"
    S["SLUG_LEGAAL"] = "is-lachgas-legaal-in-nederland"
    S["LEGAAL_ANCHOR"] = "is lachgas legaal in Nederland"
    # verslavingszorg
    S["CARE_URL"] = "https://www.novadic-kentron.nl"
    S["CARE_HOST"] = "novadic-kentron.nl"
    S["CARE_NAME"] = "Novadic-Kentron"
    S["CARE_SPREAD"] = "de regionale instelling, met vestigingen verspreid over de provincie"
    S["CARE_DESC1"] = "de regionale instelling voor verslavingszorg"
    S["CARE_DESC2"] = "de verslavingszorg in de provincie"
    # plaatsen en wegen
    S["EXTREMES_LONG"] = "van Bergen op Zoom tot Boxmeer en van Werkendam tot Budel"
    S["EXTREMES"] = "van Bergen op Zoom tot Boxmeer"
    S["TOWNS_AROUND"] = "Oss of Helmond"
    S["MIX3"] = "Budel, Werkendam of Breda"
    S["SMALL2_OF"] = "Baarle-Nassau of Grave"
    S["BIG2_OF"] = "Eindhoven of Breda"
    S["BIG4_VAN"] = "Eindhoven, Tilburg, Breda en 's-Hertogenbosch"
    S["BIG4_OF"] = "Breda, Tilburg, ’s-Hertogenbosch of Eindhoven"
    S["PLACE3_OF"] = "Eindhoven, Tilburg of Breda"
    S["FROM_TO"] = "van Breda tot Eindhoven"
    S["LEAD_MIX"] = "Breda, Boxmeer of een kerkdorp in de Kempen"
    S["BIG_SMALL"] = "Dat geldt voor de binnenstad van Eindhoven en de wijken van Tilburg, maar net zo goed voor Steenbergen, Hilvarenbeek, Grave of Budel."
    S["ROADS4"] = "de A2, A16, A58 of A59"
    S["ROADS2"] = "de A2 of de A58"
    S["DISRUPTIONS"] = "Een sneeuwbui op de A58, een afgesloten binnenstad tijdens een optocht in Den Bosch, een ongeluk op de A2 bij Eindhoven"
    S["ZAKELIJK_EXAMPLES"] = "een horecazaak in het centrum van Eindhoven of Tilburg, een evenementenbureau dat een besloten feest in Breda organiseert, een studentenvereniging in ’s-Hertogenbosch of een feestcommissie van een sportclub in Helmond"
    S["INLEVEREN_EXAMPLES"] = "Inwoners van Rosmalen gaan bijvoorbeeld naar een milieustraat van de gemeente ’s-Hertogenbosch, en inwoners van Halsteren naar die van Bergen op Zoom. Bij fusiegemeenten zoals Land van Cuijk, Meierijstad of Altena kunnen er meerdere locaties zijn."
    S["CLIMATE_LOCAL"] = "Voor Noord-Brabant is dat beeld herkenbaar. De provincie heeft veel intensieve veehouderij, en mest is daarmee ook hier een belangrijke bron."
    for n in range(4):
        S["REGION_BULLET_%d" % (n + 1)] = line_value("services.py", 'bezorggebied/west-brabant/\\">West-Brabant</a>:', n)
    S["ABOUT_REGIONS_1"] = line_value("faq_pages.py", "We bezorgen in heel Noord-Brabant en hebben de provincie verdeeld")
    S["ABOUT_REGIONS_2"] = line_value("faq_pages.py", "We bezorgen in heel Noord-Brabant en hebben de provincie verdeeld", 1)
    # grens en buiten het gebied
    S["FAQ_OUTSIDE_A"] = line_value("faq_pages.py", "ons werkgebied stopt bij de provinciegrens")
    S["FAQ_BORDER_Q"] = line_value("faq_pages.py", "Gelden in Baarle-Nassau")
    S["FAQ_BORDER_A"] = line_value("faq_pages.py", "Gelden in Baarle-Nassau", 1)
    S["BORDER_DESC"] = "hoe het zit bij de Belgische grens"
    # evenementen
    S["FEEST_DESC"] = "Carnaval, Oud en Nieuw en Koningsdag zijn drukke dagen in Brabant."
    S["CARNAVAL_H2"] = "Carnaval in Brabant"
    S["CARNAVAL_P1"] = line_value("services.py", "van Kielegat tot Oeteldonk")
    S["CARNAVAL_ENFORCE"] = "tijdens carnaval wordt daar actiever op gehandhaafd"
    S["KONINGSDAG_P"] = line_value("services.py", "Op 27 april vieren")
    S["CARNAVAL_FAQ_Q"] = "Bezorgen jullie tijdens de carnavalsoptocht in de binnenstad?"
    S["CARNAVAL_FAQ_A"] = "Tijdens een optocht zijn centra meestal afgesloten voor verkeer. We bezorgen dan op een woonadres buiten het afgesloten gebied en stemmen dat vooraf met je af in de chat."
    S["KOSTUUM"] = "in carnavalskostuum"
    S["FEST_DESC_Q"] = "een festival, de kermis of carnaval"
    S["FEST_LEAD"] = "Festivals, kermissen en carnaval horen bij Brabant."
    S["FEST_EXAMPLES"] = "carnaval in de Brabantse binnensteden of de kermis in Tilburg"
    S["FEST_CROWD"] = "de drukte van carnaval"
    S["FEST_LIST"] = "festivals, kermissen en carnaval"
    S["BUSY2"] = "carnaval, Koningsdag, Oud en Nieuw of een groot evenement"
    S["BUSY1"] = "carnaval, Koningsdag en de jaarwisseling"
    return S


def ordered(slots):
    return sorted(slots.items(), key=lambda kv: -len(kv[1]))


def extract_regels(src):
    """Haalt het dict van het regio-artikel uit articles_a.py; geeft (rest, dict_tekst)."""
    lines = src.split("\n")
    idx = next(i for i, l in enumerate(lines) if '"slug": "%s"' % REGELS_SLUG in l)
    start = idx
    while lines[start].strip() != "{":
        start -= 1
    end = idx
    while lines[end] != "    },":
        end += 1
    block = "\n".join(lines[start:end + 1])
    rest = lines[:start] + ["    ARTICLE_REGELS,"] + lines[end + 1:]
    out = "\n".join(rest)
    out = out.replace("\nARTICLES = [", "\nfrom _regio import ARTICLE_REGELS  # regio-artikel per site\n\nARTICLES = [", 1)
    return out, block


def make_templates():
    S = brabant_slots()
    os.makedirs(TPL, exist_ok=True)
    regels = None
    for fname in GENERIC:
        src = read(os.path.join(CONTENT, fname))
        if fname == "articles_a.py":
            src, regels = extract_regels(src)
        out = []
        for line in src.split("\n"):
            q = quote_style(line)
            for name, val in ordered(S):
                e = escape(val, q)
                if e in line:
                    line = line.replace(e, "[[%s:%s]]" % (name, {"'": "s", '"': "d", "t": "t"}[q]))
            out.append(line)
        write(os.path.join(TPL, fname), "\n".join(out))
    # Brabant-regiocontent voor de regressietest
    bdir = os.path.join(REGIO, "brabant")
    os.makedirs(bdir, exist_ok=True)
    for f in os.listdir(CONTENT):
        if f == "core.py" or f.startswith("areas_"):
            shutil.copyfile(os.path.join(CONTENT, f), os.path.join(bdir, f))
    write(os.path.join(bdir, "_regio.py"), "# -*- coding: utf-8 -*-\n# Regio-artikel (uit articles_a.py gelicht door multisite.make_templates)\n\nARTICLE_REGELS = (\n%s\n)\n" % regels.rstrip().rstrip(",").replace("\n    ", "\n"))
    print("sjablonen: %d bestanden, %d sleuven" % (len(GENERIC), len(S)))


def load_profile(key):
    if PROFILES not in sys.path:
        sys.path.insert(0, PROFILES)
    p = os.path.join(PROFILES, key + ".py")
    spec = importlib.util.spec_from_file_location("profile_" + key, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    prof = dict(m.PROFILE)
    prof.setdefault("overrides", []); prof.setdefault("forbidden", [])
    return prof


def fill(text, slots, overrides, used=None):
    def sub(m):
        name, q = m.group(1), m.group(2)
        if name not in slots:
            raise KeyError("sleuf zonder waarde: " + name)
        return escape(slots[name], {"s": "'", "d": '"', "t": "t"}[q])
    text = re.sub(r"\[\[([A-Z0-9_]+):([sdt])\]\]", sub, text)
    for i, ov in enumerate(overrides):
        if len(ov) == 3:
            # (begin, einde, nieuw): vervangt het hele stuk van begin t/m einde, als begin in deze tekst voorkomt
            start, end, new = ov
            a = text.find(start)
            if a < 0:
                continue
            b = text.index(end, a) + len(end)
            text = text[:a] + new + text[b:]
            if used is not None:
                used.add(i)
            continue
        old, new = ov
        for o, n in ((old, new), (old.replace('"', '\\"'), new.replace('"', '\\"'))):
            if o in text:
                text = text.replace(o, n)
                if used is not None:
                    used.add(i)
                break
    return text


def render_content(key, dest):
    """Schrijft de complete contentmap voor een site naar dest."""
    prof = load_profile(key)
    slots = prof["slots"]
    if os.path.exists(dest):
        shutil.rmtree(dest)
    os.makedirs(dest)
    used = set()
    for fname in GENERIC:
        write(os.path.join(dest, fname), fill(read(os.path.join(TPL, fname)), slots, prof["overrides"], used))
    for i, ov in enumerate(prof["overrides"]):
        if i not in used:
            print("  let op: override zonder treffer: %r" % (ov[0][:70],))
    rdir = os.path.join(REGIO, key)
    for f in sorted(os.listdir(rdir)):
        if f.endswith(".py"):
            shutil.copyfile(os.path.join(rdir, f), os.path.join(dest, f))
    return prof


def assemble_site(key):
    """Zet sites/<domein>/ neer: eigen _build (generator, master/site.json, content), assets en statische bestanden; bouwt de site."""
    prof = load_profile(key)
    site = os.path.join(SITES, prof["domain"])
    if os.path.exists(site):
        shutil.rmtree(site)
    os.makedirs(site)
    # generator
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc", "content", "multisite", "basis_fix", "levertijd_img")
    shutil.copytree(BUILD, os.path.join(site, "_build"), ignore=ignore)
    for f in os.listdir(os.path.join(BUILD, "speed")):
        if f.startswith("site-") and f.endswith(".js") and f != "site-brabant.js":
            os.remove(os.path.join(site, "_build", "speed", f))
    write(os.path.join(site, "_build", "master", "site.json"), json.dumps(prof["site_json"], ensure_ascii=False, indent=1) + "\n")
    if prof["site_json"].get("style") == "cartoon":  # eigen stylesheet en lettertypen (themes.py, styles/, fonts/)
        shutil.copyfile(os.path.join(HERE, "styles", "cartoon.css"), os.path.join(site, "_build", "site.css"))
        shutil.copyfile(os.path.join(HERE, "styles", "cartoon_fonts.css"), os.path.join(site, "_build", "fonts.css"))
        for f in os.listdir(os.path.join(HERE, "fonts")):
            shutil.copyfile(os.path.join(HERE, "fonts", f), os.path.join(site, "_build", "speed", "fonts", f))
    render_content(key, os.path.join(site, "_build", "content"))
    # statische bestanden
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(site, "assets"), ignore=shutil.ignore_patterns("og-lachgas-*.png"))
    brand_dir = os.path.join(HERE, "brand", key)  # iconen in de themakleur (make_icons.py); anders de Brabant-iconen
    if os.path.isdir(brand_dir):
        for f in os.listdir(brand_dir):
            shutil.copyfile(os.path.join(brand_dir, f), os.path.join(site, "assets", f))
    og = os.path.join(HERE, "og", "og-lachgas-%s.png" % key)
    if os.path.exists(og):
        shutil.copyfile(og, os.path.join(site, prof["site_json"]["og"].lstrip("/")))
    for f in ("favicon.ico", ".gitignore"):
        if os.path.exists(os.path.join(ROOT, f)):
            shutil.copyfile(os.path.join(ROOT, f), os.path.join(site, f))
    # bouwen
    r = subprocess.run([sys.executable, os.path.join(site, "_build", "build.py")], cwd=site, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("bouw mislukt voor " + key)
    print(r.stdout.strip().split("\n")[-1])
    return site, prof


def check_site(site, prof):
    """Controles: onvervulde sleuven, verboden termen, interne links."""
    problems = []
    pages = {}
    for root, dirs, files in os.walk(site):
        dirs[:] = [d for d in dirs if d not in ("_build", ".git")]
        for f in files:
            p = os.path.join(root, f)
            if f.endswith((".html", ".txt", ".xml", ".json", ".webmanifest")):
                d = read(p)
                rel = os.path.relpath(p, site)
                if "[[" in d and f.endswith(".html"):
                    problems.append("onvervulde sleuf in " + rel)
                for t in prof["forbidden"]:
                    if re.search(t, d):
                        problems.append("verboden term %r in %s" % (t, rel))
                if f.endswith(".html"):
                    pages[rel] = d
    paths = set()
    for rel in pages:
        paths.add("/" + rel.replace("index.html", "").replace("\\", "/"))
        paths.add("/" + rel.replace("\\", "/"))
    for rel, d in pages.items():
        for href in re.findall(r'href="(/[^"#?]*)', d):
            if href.startswith("/assets/") or href.startswith("/js/"):
                if not os.path.exists(os.path.join(site, href.lstrip("/"))):
                    problems.append("ontbrekend bestand %s in %s" % (href, rel))
                continue
            if href in paths or os.path.exists(os.path.join(site, href.lstrip("/"))):
                continue
            problems.append("kapotte link %s in %s" % (href, rel))
    return problems


def build(keys):
    for key in keys:
        site, prof = assemble_site(key)
        probs = check_site(site, prof)
        n = sum(1 for r, d, fs in os.walk(site) if "_build" not in r for f in fs if f.endswith(".html"))
        print("%s: %d html-bestanden, %d problemen" % (prof["domain"], n, len(probs)))
        for p in sorted(set(probs))[:40]:
            print("   - " + p)


def check_brabant():
    """Regressietest: Brabant via sjablonen + regio/brabant bouwen en vergelijken met de huidige repo-uitvoer."""
    tmp = os.path.join(os.environ.get("MULTISITE_TMP", "/tmp"), "brabant_regressie")
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    shutil.copytree(BUILD, os.path.join(tmp, "_build"), ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "content", "multisite"))
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(tmp, "assets"))
    shutil.copyfile(os.path.join(ROOT, "favicon.ico"), os.path.join(tmp, "favicon.ico"))
    render_content("brabant", os.path.join(tmp, "_build", "content"))
    r = subprocess.run([sys.executable, os.path.join(tmp, "_build", "build.py")], cwd=tmp, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr); raise SystemExit("bouw mislukt")
    diffs = []
    tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    for rel in tracked:
        if rel.startswith(("_build/", "sites/")) or rel in (".vercelignore",):
            continue
        a = os.path.join(ROOT, rel); b = os.path.join(tmp, rel)
        if not os.path.exists(b):
            diffs.append("ontbreekt: " + rel)
        elif open(a, "rb").read() != open(b, "rb").read():
            diffs.append("verschilt: " + rel)
    print("regressie Brabant: %d verschillen" % len(diffs))
    for d in diffs[:30]:
        print("   - " + d)
    return diffs


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "templates":
        make_templates()
    elif cmd == "check-brabant":
        check_brabant()
    elif cmd == "build":
        keys = sys.argv[2:] or sorted(f[:-3] for f in os.listdir(PROFILES) if f.endswith(".py") and f != "brabant.py" and not f.startswith("_") and not f.endswith("_overrides.py"))
        build(keys)
    else:
        raise SystemExit(__doc__)
