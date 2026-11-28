"""Recover candidate historical captures, not authenticated Charter editions."""
import json, pathlib, urllib.request, urllib.parse, hashlib, time, datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'archive'/'wayback'; OUT.mkdir(parents=True,exist_ok=True)
TARGETS=['library.municode.com/tx/copperas_cove/codes/code_of_ordinances','library.municode.com/tx/copperas_cove/*','www.copperascovetx.gov/*','copperascovetx.gov/*']
INDEX=OUT/'index.json'
state=json.loads(INDEX.read_text()) if INDEX.exists() else {'captures':{},'errors':[]}
state['errors']=[]
def fetch(url,limit=20000000):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'CoveCityCharterArchive/1.0'}),timeout=60) as r:
        b=r.read(limit+1)
        if len(b)>limit: raise ValueError('Response too large')
        return b,r.geturl(),r.headers.get('Content-Type','')
def save():
    INDEX.write_text(json.dumps(state,indent=2,sort_keys=True)+'\n')
candidates={}
for target in TARGETS:
    try:
        params=[('url',target),('output','json'),('from','1996'),('filter','statuscode:200'),('fl','timestamp,original,digest,mimetype'),('collapse','urlkey'),('limit','10000')]
        if '*' not in target: params=[p for p in params if p[0]!='collapse']
        rows=json.loads(fetch('https://web.archive.org/cdx/search/cdx?'+urllib.parse.urlencode(params))[0])
        for ts,url,digest,mime in rows[1:]:
            if 'charter' in url.lower() or 'nodeid=ch' in url.lower() or 'code_of_ordinances' in url.lower():
                candidates[url]=True
    except Exception as e: state['errors'].append({'target':target,'error':str(e)})
queue=[]
for url in sorted(candidates)[:100]:
    try:
        params=[('url',url),('matchType','exact'),('output','json'),('filter','statuscode:200'),('fl','timestamp,original,digest,mimetype'),('collapse','digest')]
        rows=json.loads(fetch('https://web.archive.org/cdx/search/cdx?'+urllib.parse.urlencode(params))[0])
        for ts,original,digest,mime in rows[1:]:
            key=ts+'-'+hashlib.sha256(original.encode()).hexdigest()[:16]
            if key not in state['captures']: queue.append((key,ts,original,mime))
        time.sleep(1)
    except Exception as e: state['errors'].append({'target':url,'error':str(e)})
for key,ts,url,mime in sorted(queue)[:25]:
    try:
        replay='https://web.archive.org/web/'+ts+'id_/'+url
        raw,final,ctype=fetch(replay)
        if urllib.parse.urlparse(final).hostname!='web.archive.org': raise ValueError('Unexpected replay host')
        sha=hashlib.sha256(raw).hexdigest()
        suffix='.pdf' if raw.startswith(b'%PDF-') else '.bin'
        path=OUT/(sha+suffix)
        if not path.exists(): path.write_bytes(raw)
        state['captures'][key]={'timestamp':ts,'original':url,'replay':replay,'sha256':sha,'path':str(path.relative_to(ROOT)),'content_type':ctype,'status':'unreviewed candidate'}
        save()
        time.sleep(2)
    except Exception as e: state['errors'].append({'target':url,'timestamp':ts,'error':str(e)})
state['last_attempt']=datetime.datetime.now(datetime.timezone.utc).isoformat()
state['candidate_urls']=len(candidates)
state['pending_candidates']=max(0,len(queue)-25)
save()
print('Captures:',len(state['captures']),'Errors:',len(state['errors']))
if state['errors']: raise SystemExit(1)
