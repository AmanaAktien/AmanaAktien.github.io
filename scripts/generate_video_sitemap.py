"""Generate a video sitemap only for manually verified, indexable watch pages."""
import json, re
from datetime import datetime
from pathlib import Path
from html.parser import HTMLParser
import xml.etree.ElementTree as ET
from generate_sitemap import BASE, NS, ROOT, Page

V="http://www.google.com/schemas/sitemap-video/1.1"
ET.register_namespace("",NS)
ET.register_namespace("video",V)

class VideoSchema(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active=False
        self.buf=[]
        self.objects=[]
    def handle_starttag(self,tag,attrs):
        if tag=="script" and dict(attrs).get("type")=="application/ld+json":
            self.active=True
            self.buf=[]
    def handle_data(self,data):
        if self.active:self.buf.append(data)
    def handle_endtag(self,tag):
        if tag=="script" and self.active:
            self.active=False
            self.objects.append(json.loads("".join(self.buf)))

def generate():
    data=json.loads((ROOT/"data/videos.json").read_text(encoding="utf-8"))
    root=ET.Element(f"{{{NS}}}urlset")
    seen=set()
    for item in data:
        if item.get("verified") is not True:continue
        path=item["page"]
        if not re.fullmatch(r"video-[a-z0-9-]+\.html",path) or path in seen:raise ValueError(path)
        seen.add(path)
        raw=(ROOT/path).read_text(encoding="utf-8")
        p=Page()
        p.feed(raw)
        if p.canon!=[BASE+path] or {"none","noindex"} & set(p.robots):raise ValueError("Watch page is not indexable: "+path)
        date=datetime.fromisoformat(item["uploadDate"].replace("Z","+00:00"))
        if date.tzinfo is None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}",item["uploadDate"]):raise ValueError("Timestamp needs timezone; date-only is permitted")
        video_id=item["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}",video_id):raise ValueError("Invalid video id")
        player="https://www.youtube-nocookie.com/embed/"+video_id
        thumb=item["thumbnailUrl"]
        if not thumb.startswith("https://"):raise ValueError("Thumbnail must be HTTPS")
        schema=VideoSchema()
        schema.feed(raw)
        expected={"name":item["title"],"description":item["description"],"thumbnailUrl":thumb,"uploadDate":item["uploadDate"],"embedUrl":player}
        if not any(isinstance(o,dict) and o.get("@type")=="VideoObject" and all(o.get(k)==v for k,v in expected.items()) for o in schema.objects):
            raise ValueError("Missing or mismatched VideoObject: "+path)
        for key in ("title","description"):
            if not item[key].strip():raise ValueError("Empty "+key)
        url=ET.SubElement(root,f"{{{NS}}}url")
        ET.SubElement(url,f"{{{NS}}}loc").text=BASE+path
        video=ET.SubElement(url,f"{{{V}}}video")
        for key,value in (("thumbnail_loc",thumb),("title",item["title"]),("description",item["description"]),("player_loc",player),("publication_date",item["uploadDate"])):
            ET.SubElement(video,f"{{{V}}}{key}").text=value
    ET.indent(root,space="  ")
    return len(seen),'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding="unicode")+"\n"

if __name__=="__main__":
    n,xml=generate()
    target=ROOT/"video-sitemap.xml"
    if n:
        target.write_text(xml,encoding="utf-8")
        print(f"Generated {n} verified video entries.")
    else:
        if target.exists():target.unlink()
        print("No verified watch pages. No video sitemap published.")
