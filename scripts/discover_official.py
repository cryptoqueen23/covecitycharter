"""Discover public municipal legislative PDFs; candidates only."""
import hashlib,json,pathlib,re,time,urllib.request,urllib.parse,urllib.error
from html.parser import HTMLParser
from datetime import datetime,timezone
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'archive'/'official'
HOSTS={'www.copperascovetx.gov','copperascovetx.gov'}
SEEDS=["https://www.copperascovetx.gov/DocumentCenter/View/822/2023-34-Canvassing-the-Returns-and-Declaring-the-Results-of-the-Special-Election-Held-on-November-7-2023-PDF",'https://www.copperascovetx.gov/DocumentCenter/View/677/2015-01-Amending-Chapter-20-Zoning-Ordinance-PDF','https://www.copperascovetx.gov/DocumentCenter','https://www.copperascovetx.gov/DocumentCenter/View/317/2023-33-Ordering-a-Special-Election-for-November-7-2023-PDF']
def allowed(url):
    p=urllib.parse.urlsplit(url)
    return p.scheme=='https' and p.hostname in HOSTS and not p.username and not p.password and p.port in (None,443)
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not allowed(newurl): raise ValueError('Redirect outside approved hosts')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(url):
    if not allowed(url): raise ValueError('Unapproved URL')
    opener=urllib.request.build_opener(Redirect())
    for attempt in range(3):
        try:
            with opener.open(urllib.request.Request(url,headers={'User-Agent':'CoveCityCharterArchive/1.0'}),timeout=15) as r:
                raw=r.read(10_000_001)
                if len(raw)>10_000_000: raise ValueError('File exceeds size limit')
                return raw,r.geturl(),r.headers.get_content_type()
        except (urllib.error.URLError,TimeoutError) as e:
            if attempt==2 or isinstance(e,urllib.error.HTTPError) and e.code not in (429,500,502,503,504): raise
            time.sleep(2**(attempt+1))
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            href=dict(attrs).get('href')
            if href: self.links.append(href)
def number_candidates(url):
    return sorted(set(re.findall(r'(?<!\d)(?:19|20)\d{2}-\d{1,4}(?!\d)',urllib.parse.unquote(url))))
def save(state):
    p=OUT/'index.json'; tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(state,indent=2,sort_keys=True)+'\n');tmp.replace(p)
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    p=OUT/'index.json'
    state=json.loads(p.read_text()) if p.exists() else {'pending':SEEDS.copy(),'visited':[],'documents':{}}
    state['errors']=[]; started=time.monotonic()
    for url in SEEDS:
        if url not in state['visited'] and url not in state['pending']: state['pending'].append(url)
    # Revisit discovery pages on each run; retain downloaded PDFs by hash.
    for url in list(state['visited']):
        if url not in state['documents'] and url not in state['pending']: state['pending'].append(url)
    state['visited']=[u for u in state['visited'] if u in state['documents']]
    for _ in range(30):
        if not state['pending'] or time.monotonic()-started>600: break
        url=state['pending'].pop(0)
        try:
            raw,final,mime=fetch(url)
            if raw.startswith(b'%PDF-'):
                sha=hashlib.sha256(raw).hexdigest()
                # Keep raw candidates in workflow artifacts, not the public site.
                path=OUT/(sha+'.pdf')
                if not path.exists():
                    if sum(p.stat().st_size for p in OUT.glob('*.pdf'))+len(raw)>100_000_000: raise ValueError('Archive storage cap reached; review required')
                    path.write_bytes(raw)
                state['documents'][url]={'source_url':url,'final_url':final,'sha256':sha,'size_bytes':len(raw),'retrieved_at':datetime.now(timezone.utc).isoformat(),'path':str(path.relative_to(ROOT)),'number_candidates':number_candidates(url+' '+final),'verification_status':'official_source_unreviewed'}
            elif mime=='text/html':
                parser=Links();parser.feed(raw.decode('utf-8',errors='replace'))
                for link in parser.links:
                    u=urllib.parse.urldefrag(urllib.parse.urljoin(final,link))[0]
                    if allowed(u) and '/documentcenter' in u.lower() and u not in state['visited'] and u not in state['pending'] and u!=url and len(state['pending'])<5000: state['pending'].append(u)
            else: raise ValueError('Unexpected response type')
            if url not in state['visited']: state['visited'].append(url)
        except Exception as e:
            state['errors'].append({'url':url,'error':str(e)})
            state['pending'].append(url)
        save(state);time.sleep(2)
    state['last_attempt']=datetime.now(timezone.utc).isoformat()
    save(state)
    print('Candidates:',len(state['documents']),'Pending:',len(state['pending']),'Errors:',len(state['errors']))
    if state['errors']: raise SystemExit(1)
if __name__=='__main__': main()
