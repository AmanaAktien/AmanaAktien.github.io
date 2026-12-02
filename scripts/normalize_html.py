"""Normalize authored internal homepage links and repair known accessibility landmarks."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
for p in ROOT.glob("*.html"):
    if p.name.startswith("youtube-"):continue
    old=p.read_text(encoding="utf-8")
    s=re.sub(r'''href=(["'])index\.html(?=[#?"'])''',r"href=\1/",old)
    if p.name=="beratung.html":
        s=s.replace('name="botcheck" class="hp"','name="botcheck" aria-label="Spam-Schutz – leer lassen" class="hp"')
    if p.name=="rechner.html":
        s=s.replace('<label><input id="haul"','<label for="haul"><input id="haul"')
    if p.name=="watchlist.html":
        s=s.replace('<label><input id="aa-favorites-only"','<label for="aa-favorites-only"><input id="aa-favorites-only"')
        for id,label in {"countryFilter":"Land","sectorFilter":"Sektor","dividendFilter":"Dividende","sparplanFilter":"Sparplan"}.items():
            s=s.replace(f'<select id="{id}">',f'<select id="{id}" aria-label="{label}">')
    if p.name in ("watchlist.html","ferrari-aktie-halal-oder-haram.html") and not re.search(r"<main\b",s):
        assert '<script src="nav.js"></script>' in s and '<footer class="aa-footer">' in s
        s=s.replace('<script src="nav.js"></script>','<script src="nav.js"></script><main>',1).replace('<footer class="aa-footer">','</main><footer class="aa-footer">',1)
    if old!=s:
        p.write_text(s,encoding="utf-8")
        print("Normalized",p.name)
