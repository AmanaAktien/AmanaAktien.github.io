"""Build a static, searchable channel archive from public YouTube metadata.
Never present an inferred topic or a generic review checklist as a transcript."""
import html
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter
from datetime import datetime
from generate_sitemap import ROOT, BASE, generate
from generate_video_sitemap import generate as generate_video

CATEGORIES = [
    ("News & Markt", r"\b(news|nachrichten|crash|marktupdate|börsencrash|fed|ezb|zinsen|quartalszahlen|earnings|inflation)\b"),
    ("Reminder & Mindset", r"\b(reminder|ermahnung|sabr|geduld|mindset|motivation|disziplin|inspiration|salam aleikum|angst|panik)\b"),
    ("ETFs", r"\b(etfs?|msci|igda|iswd|isus|ucits|sparplan)\b"),
    ("Finanzwissen & Tipps", r"\b(tipps?|anfänger|strategie|portfolio|purification|bereinigung|aaoifi|zakat|sukuk|altersvorsorge\w*|diversifikation|riba|haram|was ist|wie funktioniert)\b"),
    ("Aktienanalysen", r"\b(aktien?|aktienanalyse|dividenden\w*|bewertung|halal-check|unterbewertet\w*|unternehmen|rendite)\b"),
]
CHECKS = {
    "Aktienanalysen": ["Geschäftsmodell und Umsatzquellen anhand des Geschäftsberichts prüfen.", "Bewertung, Verschuldung, Profitabilität und Risiken mit aktuellen Zahlen beurteilen.", "Halal-Screening nach der gewählten Methodik neu durchführen."],
    "ETFs": ["Indexmethodik, Fondsunterlagen, Kosten und Replikationsart prüfen.", "Länder- und Sektorengewichtung sowie Konzentrationsrisiken vergleichen.", "Aktuelle Scharia-Kriterien und gegebenenfalls Bereinigungsvorgaben des Fondsanbieters prüfen."],
    "News & Markt": ["Veröffentlichungsdatum beachten und die ursprüngliche Nachricht im Primärmaterial suchen.", "Prüfen, welche Informationen seit Veröffentlichung hinzugekommen sind.", "Kurzfristige Kursbewegungen nicht mit einer langfristigen Anlageentscheidung gleichsetzen."],
    "Reminder & Mindset": ["Die Aussage im vollständigen Video einordnen.", "Eigene Ziele, Risikotragfähigkeit und Anlagehorizont reflektieren.", "Keine Kaufentscheidung allein aufgrund eines motivierenden Kurzvideos treffen."],
    "Finanzwissen & Tipps": ["Begriffe und Annahmen im vollständigen Video nachvollziehen.", "Die genannten Regeln anhand aktueller Quellen und der eigenen Situation prüfen.", "Finanzielle und religiöse Einzelfragen gegebenenfalls fachkundig klären."],
    "Weitere Videos": ["Das vollständige Video ansehen und die Aussage im Kontext prüfen.", "Bei Finanzinformationen den Datenstand und die Originalquellen beachten."],
}
def e(s): return html.escape(str(s), quote=True)
def cat(v):
    # Title takes precedence over hashtags or boilerplate in descriptions.
    t=re.sub(r"#\S+","",v.get("displayTitle",v["title"])).casefold()
    if re.search(r"\b(reminder|ermahnung|sabr|geduld|mindset|inspiration)\b",t):return "Reminder & Mindset"
    if re.search(r"\b(etfs?|etcs?|ucits|sukuk|igda|mwim|iusd|iusf|xasb)\b",t):return "ETFs"
    if re.search(r"\b(aktien?|aktienanalyse|qualitätsaktie\w*|aktiencheck)\b",t):return "Aktienanalysen"
    if re.search(r"\b(adobe|copart|nike|apple|nvidia|broadcom|dexcom|autodesk|zoetis|resmed|scout24|servicenow|stryker|hermès|rightmove|rollins|monotaro|sap|asml|atoss)\b",t) and not re.search(r"\b(ceo|news|nachrichten)\b",t):return "Aktienanalysen"
    return next((name for name,pattern in CATEGORIES if re.search(pattern,t)), "Weitere Videos")

TITLE_OVERRIDES={
    "R7cO4z8X7uM":"Adobe, Globus Medical und Workday: drei Halal-Aktien im Vergleich",
    "cxIMg3CqPiM":"Deckers Brands Aktie: HOKA, UGG und Halal-Check",
    "wexXehFB7ps":"Clicks Group Aktie: Bewertung und Halal-Check",
    "hgTLOXwCDIY":"DexCom Aktie: Geschäftsmodell, Bewertung und Halal-Check",
    "sb04k9fae-U":"ATOSS Software Aktie: Geschäftsmodell und Bewertung",
    "UIkrswpgLLY":"Nike Aktie: Kursrückgang und Halal-Check (Teil 1)",
}
def display_title(v):
    raw=clean(re.sub(r"#\S+","",v["title"]))
    raw=re.sub(r"[\u200b\u200e\u200f\ufe0f]","",raw).strip()
    if v["id"] in TITLE_OVERRIDES:return TITLE_OVERRIDES[v["id"]]
    if re.fullmatch(r"halal\s+etf\s+des\s+tages",raw,re.I):
        candidates=[("Invesco MSCI ACWI Islamic M-Series",r"\b(?:MWIM|Invesco MSCI ACWI Islamic)\b"),("Invesco Dow Jones Islamic Global Developed Markets",r"\b(?:IGDA|Invesco Dow Jones Islamic Global Developed)\b"),("iShares STOXX Europe 600 Health Care",r"iShares STOXX Europe 600 Health Care"),("iShares MSCI World Islamic",r"iShares MSCI World Islamic"),("iShares MSCI USA Islamic",r"iShares MSCI USA Islamic"),("iShares MSCI EM Islamic",r"iShares MSCI EM Islamic")]
        hits=[name for name,pattern in candidates if re.search(pattern,v["description"],re.I)]
        if len(hits)==1:return hits[0]+" ETF: Kurzvorstellung"
    return raw or clean(v["title"])

def clip(text,limit):
    if len(text)<=limit:return text
    head=text[:limit-1]
    sentences=list(re.finditer(r"[.!?](?=\s|$)",head))
    if sentences and sentences[-1].end()>=limit*.65:return head[:sentences[-1].end()]
    return head.rsplit(" ",1)[0].rstrip(" ,;:-")+"…" if " " in head else head+"…"

def updated_links(text):
    return re.sub(r"https?://amanaaktien\.github\.io(?=/|\s|$)",BASE.rstrip("/"),text,flags=re.I)

def exclusion_reasons(v):
    reasons=[]
    if v.get("embeddable") is not True:reasons.append("embedding disabled by YouTube")
    if not v.get("thumbnailUrl"):reasons.append("missing or invalid thumbnail")
    if not v.get("seconds") or v["seconds"]<=0:reasons.append("invalid duration")
    if not clean(v.get("title","")):reasons.append("empty title")
    try:
        if not datetime.fromisoformat(v["publishedAt"].replace("Z","+00:00")).tzinfo:reasons.append("missing timezone")
    except (ValueError,TypeError,KeyError):reasons.append("invalid upload date")
    return reasons
def clean(s):
    return " ".join(re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", "", str(s)).split())

def eligible(v):
    return not exclusion_reasons(v)

def video_description(v):
    # Keep genuine video text; avoid interpreting the transcript or inventing claims.
    title=v.get("displayTitle",clean(v["title"]))
    text=clean(updated_links(v["description"]))
    return clip(text or title.rstrip(".!?")+" – Video von Amana Aktien, veröffentlicht am "+v["publishedAt"][:10]+".",2048)

def meta_description(v):
    title=v.get("displayTitle",clean(v["title"]))
    return clip(title.rstrip(".!?")+" – Originalvideo vom "+v["publishedAt"][:10]+". "+clean(updated_links(v["description"])),155)

def video_record(v):
    return {"page":v["path"],"id":v["id"],"verified":True,"title":v.get("displayTitle",clean(v["title"])),
            "description":video_description(v),"uploadDate":v["publishedAt"],
            "thumbnailUrl":v["thumbnailUrl"],"duration":v["duration"],"seconds":v["seconds"]}

def video_markup(item):
    return {"@context":"https://schema.org","@type":"VideoObject","@id":BASE+item["page"]+"#video",
            "name":item["title"],"description":item["description"],"thumbnailUrl":item["thumbnailUrl"],
            "uploadDate":item["uploadDate"],"duration":item["duration"],
            "embedUrl":"https://www.youtube-nocookie.com/embed/"+item["id"],
            "url":BASE+item["page"],"inLanguage":"de","publisher":{"@id":BASE+"#organization"}}

def breadcrumbs(v):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Startseite","item":BASE},
        {"@type":"ListItem","position":2,"name":"Videoarchiv","item":BASE+"youtube-archiv.html"},
        {"@type":"ListItem","position":3,"name":clean(v["title"]),"item":BASE+v["path"]}]}
def valid_thumb(s):
    if not isinstance(s,str): return False
    u=urlsplit(s)
    return u.scheme=="https" and u.hostname in {"i.ytimg.com","img.youtube.com"} and not u.username and not u.password
def duration(s):
    m=re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?",s or "")
    if not m:return None
    h,mn,sec=(int(x or 0) for x in m.groups())
    return h*3600+mn*60+sec
def stamp(n):
    if n is None:return "Länge nicht angegeben"
    return f"{n//3600}:{n//60%60:02}:{n%60:02}" if n>=3600 else f"{n//60}:{n%60:02}"
def layout(title,desc,path,body,robots="index, follow"):
    return f'''<!doctype html><html lang="de" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{BASE}{path}"><link rel="icon" href="favicon.svg"><link rel="stylesheet" href="site-light.css"><link rel="stylesheet" href="video-library.css"><link rel="stylesheet" href="youtube-archive.css"><script src="video-consent.js" defer></script></head><body><div id="site-nav"><nav aria-label="Hauptnavigation" class="aa-static-nav"><a href="/">Startseite</a> <a href="video-analysen.html">Videoanalysen</a> <a href="aktien-analysen.html">Aktienanalysen</a> <a href="halal-etf-liste.html">Halal ETFs</a> <a href="blog.html">Finanzwissen</a></nav></div><script src="nav.js"></script><main class="aa-archive">{body}</main><footer class="aa-footer"><div class="aa-footer-inner"><a href="video-analysen.html">Videoanalysen</a> · <a href="methodik.html">Methodik</a> · <a href="impressum.html">Impressum</a> · <a href="datenschutz.html">Datenschutz</a> · <a href="disclaimer.html">Haftungsausschluss</a><p>Amana Aktien · Allgemeine Finanzbildung, keine Anlageberatung.</p></div></footer></body></html>'''
def schema(obj):
    return '<script type="application/ld+json">'+json.dumps(obj,ensure_ascii=False).replace("<",r"\u003c")+'</script>'
def chapters(desc,id):
    items=[]
    for line in desc.splitlines():
        m=re.match(r"^\s*(\d{1,2}:\d{2}(?::\d{2})?)\s*[-–—]?\s+(.+)$",line)
        if m:
            t,label=m.groups()
            parts=list(map(int,t.split(":")))
            if any(x>=60 for x in parts[1:]):continue
            n=0
            for x in parts:n=n*60+x
            items.append(f'<li><a href="https://www.youtube.com/watch?v={id}&amp;t={n}s">{e(t)} – {e(label)}</a></li>')
    return '<h2>Kapitel aus der Originalbeschreibung</h2><ol>'+''.join(items)+'</ol>' if items else ''



def verified_financials(name):
    record=json.loads((ROOT/"data/financial-research.json").read_text(encoding="utf-8")).get(name)
    if not record:return ""
    return f'<section class="aa-equity-overview"><h2>{e(name)}: recherchierte Geschäftszahlen</h2><table><caption>{e(record["period"])} – getrennt vom historischen Videostand</caption><tbody>'+''.join(f'<tr><th scope="row">{e(label)}</th><td>{e(value)}</td></tr>' for label,value in record["rows"])+f'</tbody></table><p>{e(record["comment"])}</p><p><a href="{e(record["url"])}" rel="noopener noreferrer">Originalquelle: Unternehmensmeldung / Geschäftsbericht</a></p><p>Kein Live-Kurs; keine aktuelle Halal-Freigabe. Nicht sämtliche neueren Berichte geprüft.</p></section>'

def equity_overview(name):
    facts=json.loads((ROOT/"data/equity-facts.json").read_text(encoding="utf-8")).get(name,{})
    fields=[("date","Datenstand"),("shares","Ausstehende Aktien"),("price","Aktienkurs"),("cap","Marktkapitalisierung"),("cash","Nettofinanzposition"),("ev","Unternehmenswert (EV)"),("pe","KGV / Forward-KGV"),("yield","Dividendenrendite"),("isin","ISIN"),("margin","Profitabilität"),("equity","Eigenkapitalquote"),("fcf","Free Cashflow")]
    caption=facts.get("source","Keine verifizierten Finanzkennzahlen verfügbar. Offene Datenfelder sind keine Nullwerte.")
    body=f'<section class="aa-equity-overview"><h2>Übersicht zur {e(name)} Aktie</h2><table><caption>{e(caption)}</caption><tbody>'
    for key,label in fields:
        body+=f'<tr><th scope="row">{e(label)}</th><td>{e(facts.get(key,"Nicht belegt"))}</td></tr>'
    body+='<tr><th scope="row">Aktueller Halal-Status</th><td>Nicht unabhängig bestätigt</td></tr></tbody></table>'
    if facts.get("note"):body+=f'<p>{e(facts["note"])}</p>'
    return body+'<p>Historische Angaben und Schätzungen sind keine aktuellen Börsenkurse oder Kaufempfehlungen.</p></section>'

def editorial_context(v):
    """Company-specific qualitative research, separate from video claims.
    Match explicit names in titles only; avoid guessing ambiguous teaser videos."""
    catalog=json.loads((ROOT/"data/company-research.json").read_text(encoding="utf-8"))
    title=re.sub(r"#\S+", "", v["title"]).casefold()
    matches=[r for r in catalog if re.search(r["pattern"],title,re.I)]
    # Competitor mentions in teasers cannot establish which company is analyzed.
    if re.search(r"\b(besser als|billiger als|schlägt|besiegt|vergiss)\b",title) and len(matches)<=1:
        matches=[]
    if len(matches)==1:
        r=matches[0]
        body=f'<section class="aa-research-context"><h2>{e(r["name"])}: fundamentale Einordnung</h2><p>Eigenständiger qualitativer Research-Kontext, keine Zusammenfassung des gesprochenen Videos. Die Zuordnung beruht auf dem ausdrücklich genannten Namen. Aktuelle Unternehmensberichte und Kurse wurden nicht geprüft.</p>'
        for heading,key in [("Geschäftsmodell","business"),("Burggraben und Grenzen","moat"),("Wettbewerbsumfeld","peers"),("Wachstumschancen","opportunity"),("Schwächen und Risiken","risk"),("Operative Kennzahlen und Kapitalallokation","watch")]:
            body+=f'<h3>{heading}</h3><p>{e(r[key])}</p>'
        body+='<h3>Bewertung und Kaufwürdigkeit</h3><p>Ein Kaufurteil setzt einen aktuellen Kurs, normalisierte Gewinne oder Free Cashflows je Aktie, realistische Wachstumsannahmen und eine angemessene Sicherheitsmarge voraus. Ohne diese Daten ist die Aktie derzeit nicht ausreichend bewertbar. Ein Kursrückgang allein ist kein Kaufsignal.</p><h3>Halal-Check</h3><p>Geschäftsfelder, nicht zulässige Nebenerträge, verzinsliche Schulden und Anlagen müssen nach dem gewählten Standard anhand aktueller Berichte geprüft werden. Keine bestätigte aktuelle Freigabe.</p>'
        if r["related"] and (ROOT/r["related"]).is_file():
            body+=f'<p><a href="{e(r["related"])}">Vertiefende Analyse zu {e(r["name"])} lesen →</a></p>'
        return equity_overview(r["name"])+verified_financials(r["name"])+body+'</section>'
    if v["category"]=="ETFs":
        return '<section class="aa-research-context"><h2>Fondsanalyse: Entscheidungskriterien</h2><h3>Index und Anlageuniversum</h3><p>Vor der Auswahl ist die konkrete Anteilsklasse über ISIN und Factsheet zu identifizieren. Der Index bestimmt Länder, Branchen und Ausschlüsse; ein islamischer Name allein belegt keine bestimmte Screening-Methodik.</p><h3>Kosten und Risiken</h3><p>TER, Tracking-Differenz, Handelskosten, Fondsgröße, Währung und Konzentration getrennt beurteilen. Historische Renditen sind keine Prognose.</p><h3>Purification und Eignung</h3><p>Prüfen, ob der Fonds selbst bereinigt und welche Dokumentation der Anbieter liefert. Ohne aktuelle Unterlagen ist keine abschließende Eignungsaussage möglich.</p><p><a href="halal-etfs.html">ETF-Grundlagen</a> · <a href="purification-erklaert.html">Purification</a></p></section>'
    return '<section class="aa-research-context"><h2>Redaktionelle Einordnung und Prüfstatus</h2><p>Der Titel und die öffentliche Beschreibung allein erlauben keine verlässliche vollständige Wiedergabe der Videoaussagen. Konkrete Unternehmen, Zahlen, Nachrichtenereignisse und religiöse Urteile werden erst nach eindeutiger Identifikation und Prüfung ergänzt. Die folgenden Fragen dienen der eigenen Recherche.</p></section>'

def main():
    inv=json.loads((ROOT/"youtube-inventory/inventory.json").read_text(encoding="utf-8"))
    data=json.loads((ROOT/"data/videos.json").read_text(encoding="utf-8"))
    editorial={v["id"]:v["page"] for v in data if v.get("id") and (ROOT/v["page"]).is_file()}
    videos=inv["videos"]
    if not videos:raise ValueError("Empty inventory; refusing archive update")
    valid=[]
    seen=set()
    for v in videos:
        id=v["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}",id) or id in seen:raise ValueError("Invalid or duplicate video ID")
        seen.add(id)
        v["displayTitle"]=display_title(v)
        v["category"]=cat(v)
        v["seconds"]=duration(v.get("duration"))
        v["path"]="youtube-"+id+".html"
        if not valid_thumb(v.get("thumbnailUrl")):v["thumbnailUrl"]=None
        valid.append(v)
    # Dedicated watch page per video; authored articles remain separate.
    expected=set()
    records=[]
    titles=Counter(clip(v["displayTitle"],54).casefold() for v in valid)
    descriptions=Counter(meta_description(v) for v in valid)
    for v in valid:
        id,title,desc,c,path=v["id"],v["displayTitle"],v["description"],v["category"],v["path"]
        expected.add(path)
        watch=f"https://www.youtube.com/watch?v={id}"
        thumb=v["thumbnailUrl"]
        img=f'<img src="{e(thumb)}" alt="{e(title)}" width="{int(v.get("thumbnailWidth") or 480)}" height="{int(v.get("thumbnailHeight") or 360)}" decoding="async" fetchpriority="high" referrerpolicy="no-referrer">' if thumb else ''
        if v["embeddable"]:
            player=f'<div class="aa-video-consent" id="video" data-embed-url="https://www.youtube-nocookie.com/embed/{id}"><button type="button" class="aa-original-video" data-aa-video="{id}" aria-label="YouTube-Video laden">{img}<span class="aa-video-play-icon" aria-hidden="true">▶</span><span class="aa-video-play-label">Video laden</span></button><p class="aa-video-privacy">Beim Laden des Players können Daten an Google übertragen werden. <a href="datenschutz.html">Datenschutz</a></p></div>'
        else:
            player=f'<a href="{watch}">{img}Auf YouTube ansehen</a><p>Die Einbettung ist laut YouTube nicht verfügbar. Das Originalvideo kann direkt auf YouTube angesehen werden.</p>'
        related=[x for x in valid if x["category"]==c and x["id"]!=id][:4]
        body=f'<p><a href="youtube-archiv.html">← Alle Videos</a></p><p class="aa-archive-tag">{e(c)} · automatisch thematisch zugeordnet</p><h1>{e(title)}</h1><p>Veröffentlicht: <time datetime="{e(v["publishedAt"])}">{e(v["publishedAt"][:10])}</time> · {stamp(v["seconds"])}</p>{player}<p><a href="{watch}">Originalvideo auf YouTube ansehen →</a></p><p class="aa-video-notice">Automatisch erstellter Videosteckbrief aus öffentlichen YouTube-Daten. Keine vollständige Transkriptanalyse, keine aktuelle Nachrichtenmeldung oder Halal-Freigabe.</p><h2>Originalbeschreibung des Videos</h2>'
        body+=f'<div class="aa-original-description">{e(updated_links(desc))}</div>' if desc.strip() else '<p>Für dieses Video ist keine Beschreibung hinterlegt. Die Aussagen sind nur im Originalvideo verfügbar.</p>'
        body+=chapters(desc,id)
        if title!=clean(v["title"]):
            body+=f'<p>Originaltitel auf YouTube: {e(v["title"])}</p>'
        if id in editorial:
            body+=f'<p><a href="{e(editorial[id])}">Redaktionellen Begleitartikel lesen →</a></p>'
        body+=editorial_context(v) if v["seconds"] is not None and v["seconds"]>180 else '<p>Für die vertiefende Recherche: <a href="aktien-analysen.html">Schriftliche Aktienanalysen</a> · <a href="video-analysen.html">Ausführliche Videoanalysen</a>.</p>'
        body+='<h2>Prüffragen und weiterführende Tipps</h2><p>Allgemeine redaktionelle Prüfhilfe, keine Wiedergabe konkreter Videoaussagen.</p><ul>'+''.join(f'<li>{e(x)}</li>' for x in CHECKS[c])+'</ul>'
        body+='<h2>Weitere Videos zum Thema</h2><ul>'+''.join(f'<li><a href="{e(x["path"])}">{e(x["title"])}</a></li>' for x in related)+'</ul><p><a href="methodik.html">Analysemethodik</a> · <a href="aaoifi-standard-erklaert.html">AAOIFI</a> · <a href="purification-erklaert.html">Purification</a></p>'
        # Watch pages can be useful without full transcripts; exclude unplayable or incomplete videos.
        can_index=eligible(v)
        suffix=" | Amana Aktien"
        short=clip(title,54)
        if titles[short.casefold()]>1:
            short=clip(short,40)+" · "+id
        meta=meta_description(v)
        if descriptions[meta]>1:
            meta=clip(meta,140)+" · "+id
        page=layout(short+suffix,meta,path,body,"index, follow, max-image-preview:large" if can_index else "noindex, follow")
        markup=schema(breadcrumbs(v))
        if can_index:
            item=video_record(v)
            records.append(item)
            markup+=schema(video_markup(item))
            markup+=f'<meta property="og:type" content="video.other"><meta property="og:title" content="{e(item["title"])}"><meta property="og:description" content="{e(meta)}"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{e(thumb)}"><meta property="og:video" content="https://www.youtube-nocookie.com/embed/{id}"><meta property="og:video:type" content="text/html"><meta name="twitter:card" content="summary_large_image">'
        page=page.replace("</head>",markup+"</head>")
        (ROOT/path).write_text(page,encoding="utf-8")
    # Delete only generated metadata pages, never hand-written analyses.
    for p in ROOT.glob("youtube-*.html"):
        if re.fullmatch(r"youtube-[A-Za-z0-9_-]{11}\.html",p.name) and p.name not in expected:
            if "Automatisch erstellter Videosteckbrief" in p.read_text(encoding="utf-8"):
                p.unlink()
    counts=Counter(v["category"] for v in valid)
    options='<option value="">Alle Themen</option>'+''.join(f'<option value="{e(c)}">{e(c)} ({n})</option>' for c,n in sorted(counts.items()))
    cards=[]
    for v in valid:
        img=f'<img src="{e(v["thumbnailUrl"])}" alt="{e(v["title"])}" loading="lazy" decoding="async" referrerpolicy="no-referrer">' if v["thumbnailUrl"] else '<span>Video</span>'
        reviewed="Video mit Begleitartikel öffnen" if v["id"] in editorial else "Video ansehen"
        cards.append(f'<article class="aa-archive-card" data-category="{e(v["category"])}" data-seconds="{v["seconds"] if v["seconds"] is not None else -1}"><a class="aa-archive-thumb" href="{e(v["path"])}">{img}</a><div><p class="aa-archive-tag">{e(v["category"])} · {e(v["publishedAt"][:10])} · {stamp(v["seconds"])}</p><h2><a href="{e(v["path"])}">{e(v["displayTitle"])}</a></h2><p>{e(clip(clean(updated_links(v["description"])),220))}</p><a href="{e(v["path"])}">{reviewed} →</a></div></article>')
    body=f'<p><a href="video-analysen.html">← Redaktionelle Videoanalysen</a></p><h1>Alle Amana Aktien Videos</h1><p>{len(valid)} öffentliche Videos zu Halal-Aktien, ETFs, Finanzwissen, Tipps, historischen News und Remindern. Automatischer Import vom YouTube-Kanal; Themen werden anhand der Titel und eindeutig identifizierter Videoinhalte zugeordnet.</p><p>News sind ein Archiv früherer Beiträge, kein Live-Nachrichtendienst. Kurzvideos werden nach Laufzeit gefiltert, nicht als offiziell bestätigte YouTube Shorts bezeichnet.</p><div class="aa-archive-filters"><label for="archive-query">Videos suchen</label><input id="archive-query" type="search" placeholder="Unternehmen, Thema, ETF …"><label for="archive-category">Thema</label><select id="archive-category">{options}</select><label for="archive-length">Länge</label><select id="archive-length"><option value="">Alle Längen</option><option value="short">Bis 3 Minuten</option><option value="long">Über 3 Minuten</option></select></div><p id="archive-count" role="status">{len(valid)} Videos</p><div class="aa-archive-grid">{"".join(cards)}</div><p>Quelle: <a href="https://www.youtube.com/@AmanaAktien/videos">Amana Aktien auf YouTube</a>.</p><script src="youtube-archive.js" defer></script>'
    archive=layout("Alle Videos: Halal Aktien, ETFs und Finanzwissen | Amana Aktien","Das vollständige Videoarchiv von Amana Aktien mit Aktienanalysen, ETFs, Tipps, News und Remindern.","youtube-archiv.html",body)
    archive=archive.replace("</head>",schema({"@context":"https://schema.org","@type":"CollectionPage","name":"Amana Aktien Videoarchiv","url":BASE+"youtube-archiv.html","inLanguage":"de"})+"</head>")
    (ROOT/"youtube-archiv.html").write_text(archive,encoding="utf-8")
    # Persist only public sitemap metadata for deterministic offline validation.
    (ROOT/"data/watch-videos.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    n,xml=generate_video()
    if n!=len(records):raise ValueError("Video sitemap coverage mismatch")
    (ROOT/"video-sitemap.xml").write_text(xml,encoding="utf-8")
    (ROOT/"sitemap.xml").write_text(generate(),encoding="utf-8")
    summary=f"Public videos: {len(valid)}; dedicated pages: {len(expected)}; video sitemap: {n}; excluded: {len(valid)-n}; editorial articles preserved: {len(editorial)}."
    print(summary)
    for v in valid:
        if not eligible(v):print("Excluded from video sitemap:",v["id"],"; ".join(exclusion_reasons(v)))
    import os
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as out:
            out.write("\n## Video SEO coverage\n\n"+summary+"\n\nPlayer remains consent-gated; Google video indexing is not guaranteed.\n")
    for c,n in sorted(counts.items()):print(f"{c}: {n}")
if __name__=="__main__":main()
