"""Offline test of watch pages, exclusions and matching sitemap/schema."""
import json, tempfile, os
os.environ.pop("GITHUB_STEP_SUMMARY",None)
from pathlib import Path
import xml.etree.ElementTree as ET
import build_youtube_archive as a
import generate_video_sitemap as vs
import generate_sitemap as sm

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    a.ROOT=vs.ROOT=sm.ROOT=root
    (root/"data").mkdir()
    (root/"youtube-inventory").mkdir()
    for name,value in [("videos.json",[]),("company-research.json",[]),("equity-facts.json",{}),("financial-research.json",{})]:
        (root/"data"/name).write_text(json.dumps(value),encoding="utf-8")
    def record(id,embeddable=True,duration="PT1M2S",thumb=True):
        return dict(id=id,title="Test & Video "+id,description="Originalbeschreibung <Test>",publishedAt="2026-01-01T10:00:00Z",duration=duration,thumbnailUrl="https://i.ytimg.com/vi/"+id+"/hqdefault.jpg" if thumb else None,thumbnailWidth=480,thumbnailHeight=360,embeddable=embeddable)
    videos=[record("Abcdef12345"),record("Abcdef12346",False),record("Abcdef12347",duration="PT0S"),record("Abcdef12348",thumb=False)]
    (root/"youtube-inventory/inventory.json").write_text(json.dumps({"videos":videos}),encoding="utf-8")
    assert a.cat({"title":"Adobe Aktie – KI-Angst"})=="Aktienanalysen"
    assert a.cat({"title":"Boston Scientific Aktie: Crash"})=="Aktienanalysen"
    assert a.updated_links("https://amanaaktien.github.io/watchlist.html")=="https://amanaaktien.de/watchlist.html"
    assert a.exclusion_reasons({"embeddable":False,"thumbnailUrl":"x","seconds":82,"title":"Nike","publishedAt":"2026-01-01T10:00:00Z"})==["embedding disabled by YouTube"]
    a.main()
    n,xml=vs.generate()
    assert n==1
    assert (root/"video-sitemap.xml").read_text()==xml
    assert ET.fromstring(xml).find(".//{"+vs.V+"}duration").text=="62"
    for i,v in enumerate(videos):
        raw=(root/("youtube-"+v["id"]+".html")).read_text()
        assert ('"@type": "VideoObject"' in raw)==(i==0)
        assert ('content="noindex, follow"' in raw)==(i!=0)
        assert "<Test>" not in raw
    assert len(json.loads((root/"data/watch-videos.json").read_text()))==1
    before=xml
    a.main()
    assert vs.generate()[1]==before
print("Video SEO offline integration test passed.")
