"""Generate video sitemap from verified public API watch metadata (legacy fallback)."""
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
    manifest=ROOT/"data/watch-videos.json"
    modern=manifest.is_file()
    data=json.loads((manifest if modern else ROOT/"data/videos.json").read_text(encoding="utf-8"))
    root=ET.Element(f"{{{NS}}}urlset")
    seen=set()
    ids=set()
    for item in data:
        if item.get("verified") is not True:continue
        path=item["page"]
        if not re.fullmatch(r"(?:youtube-[A-Za-z0-9_-]{11}|video-[a-z0-9-]+)\.html",path) or path in seen:raise ValueError(path)
        seen.add(path)
        raw=(ROOT/path).read_text(encoding="utf-8")
        p=Page()
        p.feed(raw)
        if p.canon!=[BASE+path] or {"none","noindex"} & set(p.robots):raise ValueError("Watch page is not indexable: "+path)
        date=datetime.fromisoformat(item["uploadDate"].replace("Z","+00:00"))
        if date.tzinfo is None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}",item["uploadDate"]):raise ValueError("Timestamp needs timezone; date-only is permitted")
        video_id=item["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}",video_id):raise ValueError("Invalid video id")
        if video_id in ids:raise ValueError("Duplicate video ID: "+video_id)
        ids.add(video_id)
        if modern and path!="youtube-"+video_id+".html":raise ValueError("Watch path mismatch")
        player="https://www.youtube-nocookie.com/embed/"+video_id
        thumb=item["thumbnailUrl"]
        if not thumb.startswith("https://"):raise ValueError("Thumbnail must be HTTPS")
        schema=VideoSchema()
        schema.feed(raw)
        expected={"name":item["title"],"description":item["description"],"thumbnailUrl":thumb,"uploadDate":item["uploadDate"],"embedUrl":player}
        if modern:
            if not isinstance(item["seconds"],int) or item["seconds"]<=0:raise ValueError("Invalid duration")
            expected["duration"]=item["duration"]
            if len(item["description"])>2048:raise ValueError("Description exceeds sitemap limit")
            if f\'data-aa-video="{video_id}"\' not in raw or f\'data-embed-url="{player}"\' not in raw:raise ValueError("Missing video player facade: "+path)
        if not any(isinstance(o,dict) and o.get("@type")=="VideoObject" and all(o.get(k)==v for k,v in expected.items()) for o in schema.objects):
            raise ValueError("Missing or mismatched VideoObject: "+path)
        for key in ("title","description"):
            if not item[key].strip():raise ValueError("Empty "+key)
        url=ET.SubElement(root,f"{{{NS}}}url")
        ET.SubElement(url,f"{{{NS}}}loc").text=BASE+path
        video=ET.SubElement(url,f"{{{V}}}video")
        for key,value in (("thumbnail_loc",thumb),("title",item["title"]),("description",item["description"]),("player_loc",player),("publication_date",item["uploadDate"])):
            ET.SubElement(video,f"{{{V}}}{key}").text=value
        if modern and item["seconds"]<=28800:
            ET.SubElement(video,f"{{{V}}}duration").text=str(item["seconds"])
    ET.indent(root,space="  ")
    return len(seen),'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding="unicode")+"\n"

if __name__=="__main__":
    n,xml=generate()
    target=ROOT/"video-sitemap.xml"
    target.write_text(xml,encoding="utf-8")
    print(f"Generated {n} verified video entries.")
