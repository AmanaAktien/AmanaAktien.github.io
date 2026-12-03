"""Static SEO checks; no network or third-party dependencies."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote, urljoin
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from generate_sitemap import BASE, NS, ROOT, generate

class Document(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titles = []
        self.h1 = 0
        self.main_count = 0
        self.lang = ''
        self.viewport = False
        self.duplicate_ids = set()
        self.labels = set()
        self.controls = []
        self.meta = {}
        self.canon = []
        self.links = []
        self.ids = set()
        self.missing_alt = 0
        self.jsonld = []
        self.capture = None
        self.buffer = []
    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if a.get("id"):
            if a["id"] in self.ids:
                self.duplicate_ids.add(a["id"])
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a.get("lang","")
        if tag == "main":
            self.main_count += 1
        if tag == "meta" and a.get("name","").lower() == "viewport":
            self.viewport = bool(a.get("content"))
        if tag == "label" and a.get("for"):
            self.labels.add(a["for"])
        if tag in ("input","select","textarea") and a.get("type","") not in ("hidden","submit","button","reset"):
            self.controls.append((a.get("id",""),bool(a.get("aria-label") or a.get("aria-labelledby") or a.get("title"))))
        if tag == "h1":
            self.h1 += 1
        if tag == "title" or (tag == "script" and a.get("type","").lower() == "application/ld+json"):
            self.capture = tag
            self.buffer = []
        if tag == "meta":
            self.meta.setdefault(a.get("name","").lower(), []).append(a.get("content",""))
        if tag == "link" and "canonical" in a.get("rel","").lower().split():
            self.canon.append(a.get("href",""))
        if tag == "img" and "alt" not in a:
            self.missing_alt += 1
        if tag in ("a","link","script","img","source","iframe"):
            key = "href" if tag in ("a","link") else "src"
            if a.get(key):
                self.links.append((tag,a[key]))
    def handle_data(self, data):
        if self.capture:
            self.buffer.append(data)
    def handle_endtag(self, tag):
        if tag == self.capture:
            value = "".join(self.buffer).strip()
            (self.titles if tag == "title" else self.jsonld).append(value)
            self.capture = None

def main():
    issues = []
    def report(level, path, message):
        issues.append((level, str(path), message))
    docs = {}
    for p in sorted(ROOT.glob("*.html")):
        if p.name.startswith("google") or p.name == "404.html":
            continue
        d = Document()
        d.feed(p.read_text(encoding="utf-8"))
        d.close()
        docs[p.name] = d
    expected_urls = set()
    seen_titles = {}
    seen_desc = {}
    for name,d in docs.items():
        url = BASE + ("" if name == "index.html" else name)
        robots = " ".join(d.meta.get("robots",[])+d.meta.get("googlebot",[])).lower().replace(","," ").split()
        indexable = not ({"noindex","none"} & set(robots))
        if indexable:
            expected_urls.add(url)
            if d.canon != [url]:
                report("error",name,"Expected exactly one self-canonical URL: "+url)
            if len(d.titles)!=1 or not d.titles[0]:
                report("error",name,"Missing or multiple title elements")
            else:
                title = " ".join(d.titles[0].split())
                if len(title)>70:
                    report("warning",name,f"Title too long ({len(title)} characters)")
                if title.casefold() in seen_titles:
                    report("warning",name,"Duplicate title: "+seen_titles[title.casefold()])
                seen_titles[title.casefold()] = name
            descriptions = d.meta.get("description",[])
            if len(descriptions)!=1 or not descriptions[0].strip():
                report("warning",name,"Missing or multiple meta descriptions")
            else:
                desc = " ".join(descriptions[0].split()).casefold()
                if desc in seen_desc:
                    report("warning",name,"Duplicate description: "+seen_desc[desc])
                seen_desc[desc] = name
            if d.h1 != 1:
                report("warning",name,f"Expected one H1, found {d.h1}")
            if not d.jsonld:
                report("warning",name,"No JSON-LD found")
        if not d.lang:
            report("warning",name,"Missing document language")
        if not d.viewport:
            report("warning",name,"Missing viewport")
        if d.main_count != 1:
            report("warning",name,f"Expected one main landmark, found {d.main_count}")
        for duplicate in sorted(d.duplicate_ids):
            report("warning",name,"Duplicate HTML id: "+duplicate)
        for control, labelled in d.controls:
            if not labelled and control not in d.labels:
                report("warning",name,"Form control without explicit label (check implicit labels): "+(control or "(no id)"))
        if d.missing_alt:
            report("warning",name,f"{d.missing_alt} images without alt attribute")
        for raw in d.jsonld:
            try:
                obj = json.loads(raw)
                if not isinstance(obj,(dict,list)):
                    raise ValueError("JSON-LD must be object or array")
            except ValueError as exc:
                report("error",name,"Invalid JSON-LD: "+str(exc))
        for tag,raw in set(d.links):
            try:
                target = urlsplit(urljoin(url,raw))
            except ValueError:
                report("warning",name,"Malformed URL: "+raw)
                continue
            if target.scheme not in ("http","https") or target.hostname not in ("amanaaktien.de","www.amanaaktien.de"):
                continue
            path = unquote(target.path).lstrip("/")
            path = path + "index.html" if not path or path.endswith("/") else path
            local = ROOT / path
            if not local.is_file():
                report("error",name,f"Missing local {tag} target: {raw}")
            elif tag=="a" and target.fragment and path in docs and unquote(target.fragment) not in docs[path].ids:
                report("warning",name,"Fragment not found in static HTML (may be generated by JS): "+raw)
            if tag=="a" and (target.hostname=="www.amanaaktien.de" or target.scheme=="http" or target.path=="/index.html"):
                report("warning",name,"Noncanonical internal link: "+raw)
    try:
        tree = ET.parse(ROOT/"sitemap.xml")
        urls = [e.text for e in tree.findall(f"{{{NS}}}url/{{{NS}}}loc")]
        for url in sorted(expected_urls-set(urls)):
            report("warning","sitemap.xml","Missing indexable URL: "+url)
        for url in sorted(set(urls)-expected_urls):
            report("error","sitemap.xml","Unexpected URL: "+str(url))
        if len(urls)!=len(set(urls)):
            report("error","sitemap.xml","Duplicate URL")
        if (ROOT/"sitemap.xml").read_text(encoding="utf-8") != generate():
            report("warning","sitemap.xml","Differs from generator output; sitemap workflow may still be pending")
    except (OSError,ValueError,ET.ParseError) as exc:
        report("error","sitemap.xml",str(exc))
    robots = (ROOT/"robots.txt").read_text(encoding="utf-8")
    if "Sitemap: "+BASE+"sitemap.xml" not in robots.splitlines():
        report("error","robots.txt","Missing canonical sitemap declaration")
    video_ns = "http://www.google.com/schemas/sitemap-video/1.1"
    try:
        video_tree = ET.parse(ROOT / "video-sitemap.xml")
        seen = set()
        for entry in video_tree.findall(f"{{{NS}}}url"):
            url = entry.findtext(f"{{{NS}}}loc") or ""
            if url in seen or url not in expected_urls:
                report("error", "video-sitemap.xml", "Duplicate or non-indexable video URL: " + url)
            seen.add(url)
            for video in entry.findall(f"{{{video_ns}}}video"):
                for field, limit in (("title", 100), ("description", 2048)):
                    value = video.findtext(f"{{{video_ns}}}{field}") or ""
                    if not value.strip() or len(value) > limit:
                        report("error", "video-sitemap.xml", f"Invalid {field} length: {url}")
                for field in ("thumbnail_loc", "player_loc"):
                    value = video.findtext(f"{{{video_ns}}}{field}") or ""
                    if not value.startswith("https://"):
                        report("error", "video-sitemap.xml", f"Missing HTTPS {field}: {url}")
    except (OSError, ET.ParseError) as exc:
        report("error", "video-sitemap.xml", str(exc))
    counts = Counter(level for level,_,_ in issues)
    lines = [f"# SEO Audit", "", f"{len(docs)} HTML pages checked; {len(expected_urls)} indexable.", "", f"Errors: {counts['error']} | Warnings: {counts['warning']}", ""]
    for level,path,message in sorted(set(issues)):
        print(f"{level.upper()} {path}: {message}")
        lines.append(f"- **{level.upper()}** `{path}`: {message}")
    summary = "\n".join(lines)+"\n"
    print(summary)
    import os
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f:
            f.write(summary)
    return int(counts["error"]>0)

if __name__ == "__main__":
    sys.exit(main())
