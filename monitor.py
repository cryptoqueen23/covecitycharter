"""Capture public source bytes; never treat a changed page as an adopted amendment."""
import hashlib,json,pathlib,urllib.request,datetime
root=pathlib.Path(__file__).resolve().parents[1]; out=root/'captures';out.mkdir(exist_ok=True)
for url in json.loads((root/'data/sources.json').read_text()):
    req=urllib.request.Request(url,headers={'User-Agent':'CoveCityCharterArchive/1.0'})
    with urllib.request.urlopen(req,timeout=40) as r:
        raw=r.read(20_000_001)
        if len(raw)>20_000_000: raise ValueError('Source exceeds size limit')
        final=r.geturl(); mime=r.headers.get('Content-Type','')
    h=hashlib.sha256(raw).hexdigest(); p=out/h
    if not p.exists():
        p.write_bytes(raw); print('New capture',url,h)
    key=hashlib.sha256(url.encode()).hexdigest()[:16]; meta=out/(key+'-'+h+'.json')
    if not meta.exists(): meta.write_text(json.dumps({'url':url,'final_url':final,'content_type':mime,'sha256':h,'captured_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'unreviewed'},indent=2))
