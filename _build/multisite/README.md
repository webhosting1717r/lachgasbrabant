# Zustersites van lachgasbrabant.nl

Deze map bouwt twaalf zustersites uit dezelfde generator en dezelfde generieke inhoud als lachgasbrabant.nl,
maar met eigen merknaam, gebied, plaatsen, gemeenten en (voor Brussel) Belgisch recht.

| Site | Sleutel | Gebied | Hulporganisatie | Uitvoer |
|---|---|---|---|---|
| lachgasdrenthe.nl | `drenthe` | provincie Drenthe | VNN | `sites/lachgasdrenthe.nl/` |
| lachgasflevoland.nl | `flevoland` | provincie Flevoland | Tactus | `sites/lachgasflevoland.nl/` |
| lachgas-friesland.nl | `friesland` | provincie Friesland | VNN | `sites/lachgas-friesland.nl/` |
| lachgas-gelderland.nl | `gelderland` | provincie Gelderland | IrisZorg | `sites/lachgas-gelderland.nl/` |
| lachgas-overijssel.nl | `overijssel` | provincie Overijssel | Tactus | `sites/lachgas-overijssel.nl/` |
| lachgaszeeland.nl | `zeeland` | provincie Zeeland | Emergis | `sites/lachgaszeeland.nl/` |
| lachgas-breda.nl | `breda` | Breda en omgeving | Novadic-Kentron | `sites/lachgas-breda.nl/` |
| lachgas-enschede.nl | `enschede` | Enschede en omgeving | Tactus | `sites/lachgas-enschede.nl/` |
| lachgaszwolle.nl | `zwolle` | Zwolle en omgeving | Tactus | `sites/lachgaszwolle.nl/` |
| lachgas-arnhem.nl | `arnhem` | Arnhem en omgeving | IrisZorg | `sites/lachgas-arnhem.nl/` |
| lachgasleeuwarden.nl | `leeuwarden` | Leeuwarden en omgeving | VNN | `sites/lachgasleeuwarden.nl/` |
| lachgasbrussel.be | `brussel` | Brussels Hoofdstedelijk Gewest | De DrugLijn | `sites/lachgasbrussel.be/` |

## Hoe het in elkaar zit

```
_build/multisite/
  multisite.py          generator: sjablonen maken, sites samenstellen, bouwen en controleren
  validate_regio.py     controleert de regio-inhoud van één site vóór het bouwen
  make_og.py            maakt de og-afbeelding (1200x630) per site
  templates/            generieke inhoud van Brabant met [[SLEUVEN]] (gegenereerd, niet met de hand bewerken)
  profiles/<key>.py     per site: domein, merk, gebied, sleufwaarden, verboden termen
  profiles/brussel_overrides.py   Belgische vervangingen voor alle Nederlandse juridische passages
  regio/<key>/          per site geschreven inhoud: core.py (home, bezorggebied, 4 regio's),
                        areas_*.py (plaatspagina's) en _regio.py (artikel regels per gemeente)
  og/                   gegenereerde og-afbeeldingen
sites/<domein>/         complete, zelfstandig te deployen site (eigen _build, assets en gebouwde html)
```

De generieke inhoud (artikelen, services, FAQ, tanks, voorwaarden, privacy) staat één keer in de Brabant-bronnen
`_build/content/*.py`. `multisite.py templates` leidt daar de sjablonen uit af: elke Brabant-specifieke term is een
sleuf zoals `[[BRAND:d]]`. Een siteprofiel vult de sleuven. De regio-inhoud per site is apart geschreven volgens
`BRIEF.md` en wordt gecontroleerd door `validate_regio.py`.

De generator zelf (`_build/common.py`, `pages.py`, `build.py`, `speed/`, `master/`) leest alle site-instellingen uit
`_build/master/site.json`. Voor Brabant verandert er niets: `multisite.py check-brabant` bouwt Brabant via de sjablonen
opnieuw en vergelijkt het resultaat byte voor byte met de huidige site.

## Opnieuw bouwen

```
python3 _build/multisite/multisite.py templates        # na een wijziging in _build/content/ (Brabant-bron)
python3 _build/multisite/validate_regio.py drenthe     # na een wijziging in regio/drenthe/
python3 _build/multisite/multisite.py build drenthe    # één site; zonder sleutel: alle tien
python3 _build/multisite/make_og.py drenthe            # og-afbeelding opnieuw maken (Node + Playwright/Chromium)
MULTISITE_TMP=/tmp/x python3 _build/multisite/multisite.py check-brabant   # regressietest Brabant
```

`build` schrijft `sites/<domein>/` volledig opnieuw, draait daarin `_build/build.py` (inclusief snelheids- en
SEO-pass) en controleert daarna: geen ongevulde sleuven, geen verboden termen (Brabant-namen, en voor Brussel ook
Opiumwet, Tikkie, APV, milieustraat enzovoort), geen kapotte interne links, alle verwezen assets aanwezig.

## Deployen

Elke map `sites/<domein>/` is een zelfstandige statische site, net als de hoofdmap van deze repository voor
lachgasbrabant.nl: html, `assets/`, `sitemap.xml`, `robots.txt`, `sw.js`, `CNAME`, een IndexNow-sleutelbestand en
de eigen `_build/` om ter plekke opnieuw te bouwen met `python3 _build/build.py`.

- Vercel/Netlify: maak per domein een project en zet de *root directory* op `sites/<domein>`; geen build-stap nodig.
- Eigen repository per domein: kopieer de map (of gebruik `git subtree split --prefix=sites/<domein>`); de map
  bevat alles wat de bouw nodig heeft, behalve de multisite-bronnen. Wijzigingen aan de generieke inhoud doe je in
  deze repository en rol je uit met `multisite.py build`.
- GitHub Pages: `CNAME` staat al klaar per domein.

## Aannames die je moet nakijken

- **WhatsApp-nummer**: alle sites gebruiken het nummer van lachgasbrabant.nl (31684029780). Een ander nummer per
  site zet je in `profiles/_base.py` (`WA`) of per profiel via `site_json["wa"]` en `wa_display`.
- **E-mail**: `info@<domein>`.
- **Datum**: de sites zijn gedateerd op 28 december 2026 (`TODAY`/`MONTH_NL` in `profiles/_base.py`).
- **Brussel**: het juridische kader (verkoopverbod aan minderjarigen sinds het KB van 11 februari 2021, opname in de
  drugswetgeving voor oneigenlijk gebruik sinds april 2024, verbod in de openbare ruimte via het algemeen
  politiereglement van de 19 gemeenten) is samengevat zonder artikelnummers of boetebedragen. Laat een jurist de
  teksten in `regio/brussel/_regio.py` en `profiles/brussel_overrides.py` nalezen vóór publicatie.
- **Hulporganisaties**: de websites van VNN, Tactus, IrisZorg, Emergis en De DrugLijn worden gelinkt; telefoonnummers
  zijn bewust weggelaten.
- **IndexNow**: elke site heeft een eigen sleutel (`sha256("indexnow-" + domein)[:32]`), het sleutelbestand staat in
  de sitemap-root.

## Cartoonstijl

Drie sites hebben een eigen, cartoonachtige stijl, zodat ze niet als kopie van lachgasbrabant.nl ogen: lachgas-breda.nl
(hemelsblauw met geel en koraal), lachgas-overijssel.nl (mandarijn met druif en citroen) en lachgas-gelderland.nl (framboos met
turkoois en geel). De stijl bestaat uit dikke omlijningen, harde slagschaduwen, ronde vormen, stickerachtige labels en de
lettertypen Baloo 2 (koppen, knoppen) en Nunito (lopende tekst), beide zelf gehost. Eigen vormtaal die de opbouw van lachgasbrabant.nl loslaat: een zwevende
capsule-navigatie, wolkranden tussen secties, een tekstballon als infokaart, zonnestralen achter de call-to-action, krabbels onder
koppen, sterretjes in de hero, stickerbadges op de stappen en afwisselend gekleurde tegels en chips. De wolkranden, ster en krabbel
zijn svg-data-uri's die `themes.py` per palet aanmaakt en als css-variabelen meegeeft. Het thema wordt via
`extra_json=theme_json("<key>")` aan het profiel gehangen (`themes.py`). Bij het samenstellen van zo'n site:

- vervangt `multisite.py` de stylesheet door `styles/cartoon.css` en de fontdefinities door `styles/cartoon_fonts.css`, en zet het
  palet van de site als extra `:root`-regels achter de stylesheet;
- kopieert het `fonts/baloo2.woff2` en `fonts/nunito.woff2` naar de snelheidslaag, die ze net als Manrope lokaal serveert en preloadt;
- komen `theme-color`, de manifestkleuren, `favicon.svg` en de png-iconen (`make_icons.py`, uitvoer in `brand/<key>/`) en de
  og-afbeelding (`make_og.py`, cartoonsjabloon) uit hetzelfde palet.

HTML, teksten, koppen, interne links, canonicals, sitemap en JSON-LD zijn identiek aan de andere sites; alleen het stijlblok, de
theme-color en de font-preloads in de `<head>` verschillen. De regressietest voor Brabant blijft slagen. Een nieuwe site in deze
stijl: palet toevoegen in `themes.py`, `extra_json=theme_json("<key>")` in het profiel, `make_icons.py <key>` en `make_og.py <key>`
draaien, site bouwen.
