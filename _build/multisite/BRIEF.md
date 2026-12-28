# Brief: regiocontent voor een zustersite van lachgasbrabant.nl

Je schrijft de **regiospecifieke content** voor één site. Alle generieke pagina's (artikelen, service, FAQ, tanks,
voorwaarden) komen uit sjablonen en hoef je NIET te schrijven. Jij levert alleen de bestanden in
`_build/multisite/regio/<key>/`:

| bestand | inhoud |
|---|---|
| `core.py` | `HOME`, `AREA_INDEX`, `HUBS` (precies 4 regio's) |
| `areas_<regio>.py` (4 stuks, één per regio-slug) | `AREAS = [...]`, de plaatspagina's van die regio |
| `_regio.py` | `ARTICLE_REGELS = {...}`: het artikel "Lachgasregels per gemeente in <gebied>" |

**Voorbeeld = de Brabant-versie**: `_build/multisite/regio/brabant/core.py`, `areas_west.py` en `_regio.py`.
Houd je exact aan de sleutels en datatypes van die bestanden (de validator controleert dat). Lees ze eerst volledig.

## Controle
```
python3 _build/multisite/validate_regio.py <key>
```
Moet eindigen op `<key>: 0 problemen`. Herhaal tot dat zo is. Daarna: `python3 _build/multisite/multisite.py build <key>`
moet zonder fouten bouwen (regel "… html-bestanden, 0 problemen"); los eventuele meldingen op.

## Schema in het kort

### HOME (dict) – zelfde sleutels als Brabant
`title` (max 60 tekens, eindigt op "| 24/7 bezorgd via WhatsApp" of vergelijkbaar), `description` (120-160 tekens),
`kicker`, `h1`, `lead`, `checks` (3), `card_title`, `card_facts` (4 × [label, waarde]; waarde 1 = bezorggebied, 2 = "Meestal 15 tot 25 minuten, vooraf bevestigd"),
`usps` (4 × [icoon, kop, tekst]; iconen exact: "clock", "pin", "tank", "shield"), `regions_h2`, `regions_text`, `cities_h2`, `cities_text`,
`city_slugs` (6-12 bestaande plaats-slugs, grootste eerst), `tanks_h2`, `tanks_text`, `steps_h2`, `steps_text`, `steps` (3 × [kop, tekst]),
`why_h2` ("Waarom <merk>"), `why_text`, `why_cards` (3 × [pad, kop, tekst, linktekst]; paden: "/service/bezorgtijden-per-regio/", "/service/leeftijdscontrole-18-plus/", "/informatie/<SLUG_LEGAAL>/"),
`info_h2`, `info_text`, `info_slugs` (precies 6: "wat-is-lachgas", "<SLUG_LEGAAL>", "<SLUG_REGELS>", "lachgastank-bewaren-en-vervoeren", "<SLUG_INLEVEREN>", "lachgas-bijwerkingen-en-eerste-hulp"),
`faq_h2`, `faq_text`, `faq` (6 × [vraag, antwoord]; antwoorden 2-4 zinnen, mogen <a href> naar interne pagina's bevatten),
`svc_text` (1 zin voor het service-blok, bijv. "Voor horeca, verenigingen en organisaties van Assen tot Emmen: zakelijk bestellen, onze bezorgvoorwaarden en hoe je een bestelling aanpast of annuleert.").

### AREA_INDEX (dict)
`title`, `description`, `h1` ("Bezorggebied: heel <gebied>"), `lead`, `intro` (3 alinea's: geografie en indeling in 4 regio's met namen; levertijd overal "meestal binnen 15 tot 25 minuten"; hoe bestellen), `faq` (5 × [vraag, antwoord]).

### HUBS (lijst van 4 dicts)
`slug` (kleine letters, koppeltekens), `name`, `title` (max 65 tekens), `description` (120-160), `h1` ("Lachgas bezorgen in <regio>"), `lead`, `card` (1 zin voor de kaart op de homepage),
`intro` (3 alinea's van 90-140 woorden: 1 geografie/plaatsen met 1-2 <a href="/lachgas-bezorgen/<slug>/">-links naar eigen plaatsen; 2 levertijd en wegen; 3 bestellen/betalen/18+),
`places` (slugs van de plaatsen in deze regio, grootste eerst), `gemeenten` (rijen [naam, "kern, kern, kern", "meestal binnen 15 tot 25 minuten"]; alle gemeenten of deelgebieden van de regio),
optioneel `gemeenten_kop` ([koptekst, kolom 1, kolom 2], bijv. ["Wijken in Enschede-Zuid", "Wijk", "Buurten waar wij bezorgen"] voor stadsdelen), `faq` (4-5 × [vraag, antwoord]).

### AREAS (lijst van dicts, per plaats)
`slug`, `name`, `kind` ("stad" | "dorp" | "wijk"), `region` (hub-slug), `gemeente`, `title` ("Lachgas bestellen <Plaats> | Snel bezorgd via WhatsApp", max 70 tekens),
`description` (120-160 tekens, bevat "meestal binnen 15 tot 25 minuten" en "18+"), `h1` ("Lachgas bezorgen in <Plaats>"), `lead` (1-2 zinnen),
`intro` (3 alinea's, samen 220-320 woorden: 1 = de plaats en haar wijken/kernen, echte straat-/wijknamen; 2 = hoe de koerier er komt (echte wegen/N-wegen/snelwegen) en de levertijd "meestal binnen 15 tot 25 minuten"; 3 = passende tank kiezen met <a href="/lachgas-tanks/">…</a>, betalen bij levering, 18+ en één lokale link),
`wijken` (stad/wijk) of `kernen` (dorp): kommagescheiden string met 5-10 echte namen, `levertijd`: exact "meestal binnen 15 tot 25 minuten",
`faq` (precies 3 × [vraag, antwoord], lokaal gekleurd: evenement, studentenhuis, buitengebied, centrum/parkeren, grens, eiland, water …),
`nearby` (2-4 slugs van andere eigen plaatsen), `lat`, `lon` (getallen, 3 decimalen, correct voor de plaats).

### ARTICLE_REGELS (dict) – zie `_regio.py` van Brabant
`slug` = SLUG_REGELS van de site, `label`: "Regels", `title` (≤ 65 tekens), `description`, `h1`, `lead`, `sections` (5-7 × {"h2", "paragraphs": [..]}), `note`, `related` (3 slugs uit: "<SLUG_LEGAAL>", "lachgas-in-het-verkeer", "feestdagen-en-evenementen", "lachgas-op-festivals-en-evenementen", "feest-thuis-zonder-overlast").
Minimaal 600 woorden. Inhoud: landelijke wet versus lokale regels, wat een APV (of in België: het gemeentelijk politiereglement) is, welke typen bepalingen voorkomen, de steden/dorpen/evenementen van dit gebied, hoe je de regels van je gemeente vindt, en de waarschuwing dat jullie bewust geen regels van afzonderlijke gemeenten noemen. Verzin geen concrete lokale verboden.

## Stijl en harde regels
- Nederlands, nuchter en concreet, zoals de Brabant-teksten. Geen superlatieven, geen uitroeptekens, geen emoji.
- Levertijd altijd letterlijk **"meestal binnen 15 tot 25 minuten"** (of "meestal 15 tot 25 minuten"); nooit andere minuten of "binnen een uur".
- Betalen: "contant of via Tikkie bij levering" (België: "contant of via Payconiq bij levering"). Nooit vooruitbetaling. Altijd 18+, legitimatie bij twijfel, verzegelde tank.
- Alleen tanks 2KG, 4KG, 10KG; geen patronen/crackers, geen prijzen noemen ("prijs vooraf bevestigd via WhatsApp").
- Toegestane HTML in teksten: `<strong>` en `<a href="...">`. Interne links alleen naar bestaande paden (zie validator). Externe links alleen rijksoverheid.nl, drugsinfo.nl, trimbos.nl (België: belgium.be, druglijn.be, vad.be).
- Geen Brabant, Brabantse plaatsen, Novadic-Kentron, carnavalsnamen enz. in jouw site (behalve waar het gebied dat echt heeft).
- Gebruik echte geografie: juiste gemeenten, kernen, wijken, wegen (A-/N-wegen, ringwegen), rivieren, stations, campussen, evenementen. Twijfel je over een feit, laat het weg.
- Python-syntaxis: UTF-8, `# -*- coding: utf-8 -*-` bovenaan, geldige strings (gebruik ’ voor apostrofs in tekst, of escape netjes). Controleer met de validator.
- Schrijf NIET in andere mappen dan `_build/multisite/regio/<key>/`. Pas geen generator- of sjabloonbestanden aan.


## Optioneel: `in_name` (voorzetselvorm)

De generator schrijft zinnen als "Zo bestel je in <naam>", "Lachgas bezorgen in <naam>" en "Plaatsen in <naam>".
Klinkt "in" fout, geef dan in de HUB of de plaats de sleutel `"in_name"` met de volledige voorzetselvorm, bijvoorbeeld
`"in_name": "op de Veluwe"`, `"in_name": "op Urk"` of `"in_name": "rondom Breda"`. Zonder `in_name` wordt "in " + naam gebruikt.
