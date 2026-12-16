"""Experimental COtrip public map feed adapter; no credentials or safety inference."""
import json, re, html, time, threading
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from urllib.parse import quote
BASE='https://api-511x-co.carsprogram.org/events/map-features?eventClassifications='
LAYERS={'closures':'roadClosures','restrictions':'chainLaws','winter':'winterDriving','incidents':'roadReports','work':'roadWork'}
_lock=threading.Lock()
_cache=None
_cached_at=0

def plain(x):
    return html.unescape(re.sub(r'<[^>]*>',' ',str(x or ''))).strip()
def epoch(x):
    v=x.get('time') if isinstance(x,dict) else x
    return v if isinstance(v,(int,float)) and not isinstance(v,bool) and 0<v<4e12 else None
def iso(v):
    return datetime.fromtimestamp(v/1000,timezone.utc).isoformat() if v else None
def normalize(feature, layer, now):
    p=feature.get('properties') or {}; e=p.get('eventReport') or {}; l=e.get('location') or {}; d=e.get('eventDescription') or {}
    route=plain(p.get('route') or l.get('route')) or 'Route unspecified'
    desc=plain(d.get('descriptionFull') or p.get('description'))
    title=plain(p.get('title') or d.get('descriptionHeader')) or 'Road report'
    windows=[]
    for w in e.get('scheduleOccurrences') or []:
        start,end=epoch(w.get('startTime')),epoch(w.get('endTime'))
        if start or end: windows.append((start,end))
    if not windows:
        start,end=epoch(e.get('beginTime')),epoch(e.get('endTime'))
        if start or end: windows.append((start,end))
    states=['ended' if b and b<now else 'scheduled' if a and a>now else 'current' if a and a<=now else 'timing unknown' for a,b in windows]
    timing=next((x for x in ['current','scheduled','timing unknown','ended'] if x in states),'timing unknown')
    if timing=='ended': return None
    bearing=l.get('routePositiveBearing'); link=l.get('linkDirection'); opposite={'E':'W','W':'E','N':'S','S':'N'}
    direction='Both directions' if link=='BOTH_DIRECTIONS' else {'E':'Eastbound','W':'Westbound','N':'Northbound','S':'Southbound'}.get(bearing if link=='POSITIVE_DIRECTION' else opposite.get(bearing) if link=='NEGATIVE_DIRECTION' else None,'Direction unspecified')
    mp=[(l.get(k) or {}).get('linearReference') for k in ('primaryPoint','secondaryPoint')]; mp=[round(v,2) for v in mp if isinstance(v,(int,float)) and not isinstance(v,bool)]
    def collect(obj):
        if not isinstance(obj,(list,tuple)): return []
        if len(obj)>=2 and all(isinstance(v,(int,float)) and not isinstance(v,bool) for v in obj[:2]):
            x,y=obj[:2];return [[y,x]] if -110<=x<=-101 and 36<=y<=42 else []
        return [p for part in obj for p in collect(part)]
    geo=collect((feature.get('geometry') or {}).get('coordinates',[]))
    if len(geo)>300: geo=geo[::(len(geo)//300+1)]+geo[-1:]
    ident=str(p.get('id') or '')
    return {'geo_points':geo,'route':route,'title':title,'detail':desc,'direction':direction,'milepoints':mp,'timing':timing,'updated':iso(epoch(p.get('updated'))),'schedule':[{'start':iso(a),'end':iso(b)} for a,b in windows if not b or b>=now],'source':'Waze via COtrip (unverified)' if ident.lower().startswith('waze') else 'COtrip','id':ident,'layer':layer}

def fetch_layer(layer, now):
    url=BASE+quote(LAYERS[layer]); req=Request(url,headers={'User-Agent':'FirstChair-development/0.8','Accept':'application/json','content-language':'en'})
    try:
        with urlopen(req,timeout=12) as r: raw=json.loads(r.read(10_000_001))
        if not isinstance(raw,dict) or not isinstance(raw.get('features'),list): raise ValueError('Unexpected map feed format')
        items=[]
        for f in raw['features']:
            item=normalize(f,layer,now)
            if item: items.append(item)
        return {'ok':True,'items':items,'retrieved_at':datetime.now(timezone.utc).isoformat()}
    except Exception as e:
        return {'ok':False,'items':[],'error':str(e)[:250]}

def road_report():
    global _cache,_cached_at
    with _lock:
        if _cache and time.monotonic()-_cached_at<300: return _cache
        now=int(time.time()*1000)
        with ThreadPoolExecutor(max_workers=5) as pool:
            results=dict(zip(LAYERS,pool.map(lambda k:fetch_layer(k,now),LAYERS)))
        _cache={'source':'COtrip public map feed (experimental)','retrieved_at':datetime.now(timezone.utc).isoformat(),'layers':results}
        _cached_at=time.monotonic() if any(v['ok'] for v in results.values()) else time.monotonic()-270
        return _cache
