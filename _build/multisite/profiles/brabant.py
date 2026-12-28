# -*- coding: utf-8 -*-
"""Brabant-profiel: alleen voor de regressietest (multisite.py check-brabant). De echte site staat in de repo-root."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import multisite

PROFILE = {
    "key": "brabant",
    "domain": "lachgasbrabant.nl",
    "site_json": json.load(open(os.path.join(multisite.BUILD, "master", "site.json"), encoding="utf-8")),
    "slots": multisite.brabant_slots(),
    "overrides": [],
    "forbidden": [],
}
