"""Weekly external source availability report; no credentials or automatic edits."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urldefrag
from urllib.request import Request, urlopen, HTTPRedirectHandler, build_opener
from urllib.error import HTTPError, URLError
from concurrent.futures import ThreadPoolExecutor
import ipaddress, socket, os

ROOT = Path(__file__).resolve().parents[1]
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls=set()
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            href=dict(attrs).get("href") or ""
            if href.startswith(("https://","http://")):
                self.urls.add(urldefrag(href)[0])

def public_url(url):
    p=urlsplit(url)
    if p.scheme not in ("https","http") or not p.hostname or p.username or p.password or p.port not in (None,80,443):
        raise ValueError("Unsupported URL")
    addresses=socket.getaddrinfo(p.hostname,p.port or (443 if p.scheme=="https" else 80))
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError("Non-public address")
    return url

class PublicRedirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        public_url(newurl)
        return super().redirect_request(req,fp,code,msg,headers,newurl)

def check(url):
    try:
        public_url(url)
        opener=build_opener(PublicRedirect())
        headers={"User-Agent":"AmanaAktien-LinkAudit/1.0"}
        for method in ("HEAD","GET"):
            try:
                if method=="GET":
                    headers["Range"]="bytes=0-1023"
                with opener.open(Request(url,headers=headers,method=method),timeout=12) as res:
                    return ("OK",str(res.status))
            except HTTPError as exc:
                if method=="HEAD" and exc.code in (400,403,404,405,406,429,501):
                    continue
                return ("BROKEN" if exc.code in (404,410) else "REVIEW",str(exc.code))
    except (OSError,ValueError,URLError) as exc:
        return ("REVIEW",str(exc)[:180])
    return ("REVIEW","Unknown result")

def main():
    refs={}
    for path in sorted(ROOT.glob("*.html")):
        d=Links()
        d.feed(path.read_text(encoding="utf-8"))
        for url in d.urls:
            if urlsplit(url).hostname not in ("amanaaktien.de","www.amanaaktien.de","amanaaktien.github.io"):
                refs.setdefault(url,set()).add(path.name)
    urls=sorted(refs)
    # A finite limit prevents unexpectedly large weekly crawls.
    selected=urls[:300]
    lines=["# External source audit","",f"Checked {len(selected)} of {len(urls)} unique URLs. HTTP 404/410 are possible broken links; bot blocks, rate limits and connection failures require manual review.",""]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for url,(status,detail) in zip(selected,pool.map(check,selected)):
            lines.append(f"- {status} ({detail}): {url} — {', '.join(sorted(refs[url]))}")
    result="\n".join(lines)+"\n"
    print(result)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f:f.write(result)
if __name__=="__main__":
    main()
