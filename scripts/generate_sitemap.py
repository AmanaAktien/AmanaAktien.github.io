"""Generate the XML sitemap from canonical, indexable root HTML pages."""
from pathlib import Path
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
import argparse

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://amanaaktien.de/"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
IMG = "http://www.google.com/schemas/sitemap-image/1.1"
ET.register_namespace("", NS)
ET.register_namespace("image", IMG)

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canon = []
        self.robots = []
        self.images = set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canon.append(a.get("href", ""))
        if tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot"):
            self.robots.extend(a.get("content", "").lower().replace(",", " ").split())
        if tag == "img":
            src = a.get("src", "")
            if src.startswith("images/analysen/") or src in ("youssef-chafi.webp", "logo.svg"):
                if (ROOT / src).is_file():
                    self.images.add(BASE + src)

def generate():
    root = ET.Element(f"{{{NS}}}urlset")
    paths = sorted(ROOT.glob("*.html"), key=lambda p: (p.name != "index.html", p.name))
    for p in paths:
        if p.name.startswith("google") or p.name == "404.html":
            continue
        page = Page()
        page.feed(p.read_text(encoding="utf-8"))
        if "noindex" in page.robots or "none" in page.robots:
            continue
        expected = BASE + ("" if p.name == "index.html" else p.name)
        if page.canon != [expected]:
            raise ValueError(f"{p.name}: expected exactly one self-canonical URL: {expected}; got {page.canon}")
        entry = ET.SubElement(root, f"{{{NS}}}url")
        ET.SubElement(entry, f"{{{NS}}}loc").text = expected
        for image in sorted(page.images):
            im = ET.SubElement(entry, f"{{{IMG}}}image")
            ET.SubElement(im, f"{{{IMG}}}loc").text = image
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = generate()
    target = ROOT / "sitemap.xml"
    if args.check:
        if target.read_text(encoding="utf-8") != output:
            raise SystemExit("Sitemap outdated: run python scripts/generate_sitemap.py")
    else:
        target.write_text(output, encoding="utf-8")
    print("Sitemap checked/generated successfully.")
