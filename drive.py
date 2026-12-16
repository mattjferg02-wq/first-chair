"""Personal-use route weather pilot. Not a road surface or safety prediction."""
import json, math, time, threading
from pathlib import Path
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from roads import road_report
MT=ZoneInfo('America/Denver')
RESORTS=json.loads(Path(__file__).with_name('resort_points.json').read_text())
CITIES={'denver':(39.7392,-104.9903),'golden':(39.7555,-105.2211),'boulder':(40.015,-105.2705),'colorado springs':(38.8339,-104.8214),'fort collins':(40.5853,-105.0844)}
LANDMARKS={'Idaho Springs':(39.7425,-105.5136),'Georgetown':(39.7061,-105.6975),'Eisenhower–Johnson Tunnel':(39.678,-105.918),'Silverthorne':(39.632,-106.074),'Vail Pass':(39.530,-106.217),'Berthoud Pass':(39.798,-105.777),'Loveland Pass':(39.663,-105.878),'Rabbit Ears Pass':(40.384,-106.612),'Hoosier Pass':(39.360,-106.062),'Monarch Pass':(38.496,-106.325),'Wolf Creek Pass':(37.485,-106.801),'Fremont Pass':(39.364,-106.193),'Kenosha Pass':(39.413,-105.756),'Poncha Pass':(38.429,-106.079),'Red Mountain Pass':(37.898,-107.710),'Coal Bank Pass':(37.700,-107.774),'Molas Pass':(37.744,-107.689),'McClure Pass':(39.129,-107.284),'Cameron Pass':(40.522,-105.892)}
_lock=threading.Lock(); _last_route=0

def get_json(url,timeout=15):
    req=Request(url,headers={'User-Agent':'FirstChair-personal-development/0.9','Accept':'application/json'})
    with urlopen(req,timeout=timeout) as r:
        return json.loads(r.read(5_000_000))

def number(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def distance(a,b):
    lat=(a[0]+b[0])/2*math.pi/180
    return 69.0*math.hypot(a[0]-b[0],(a[1]-b[1])*math.cos(lat))

def origin_point(origin):
    city=origin.split(',')[0].strip().lower()
    if city in CITIES: return origin,CITIES[city]
    raw=get_json('https://geocoding-api.open-meteo.com/v1/search?'+urlencode({'name':origin.split(',')[0].strip(),'count':20,'countryCode':'US','language':'en'}))
    matches=[x for x in raw.get('results',[]) if x.get('admin1')=='Colorado' and x.get('name','').lower()==city]
    if len(matches)!=1: raise ValueError('Starting city not uniquely recognized in Colorado. Try an exact city name such as Denver, CO.')
    x=matches[0]; return x['name']+', CO',(x['latitude'],x['longitude'])

@lru_cache(maxsize=32)
def fetch_route(start,end):
    global _last_route
    coord=';'.join(f'{p[1]:.5f},{p[0]:.5f}' for p in (start,end))
    url='https://routing.openstreetmap.de/routed-car/route/v1/driving/'+coord+'?overview=full&geometries=geojson&steps=false&annotations=duration,distance'
    with _lock:
        delay=1.1-(time.monotonic()-_last_route)
        if delay>0: time.sleep(delay)
        try: data=get_json(url,20)
        finally: _last_route=time.monotonic()
    if data.get('code')!='Ok' or not data.get('routes'): raise ValueError('Routing service did not return a driveable route.')
    r=data['routes'][0]
    coords=[(float(y),float(x)) for x,y in r['geometry']['coordinates']]
    if len(coords)<2 or not number(r['duration']) or r['duration']<=0: raise ValueError('Invalid route geometry or duration.')
    if distance(start,coords[0])>3 or distance(end,coords[-1])>3: raise ValueError('Route endpoint is too far from the selected city or approximate resort point.')
    return r,coords

def checkpoints(r,coords,origin,dest):
    cum=[0.0]
    for a,b in zip(coords,coords[1:]): cum.append(cum[-1]+distance(a,b))
    if cum[-1]<=0: raise ValueError('Route is too short to sample.')
    durations=[v for leg in r.get('legs',[]) for v in leg.get('annotation',{}).get('duration',[])]
    seconds=[0.0]
    if len(durations)==len(coords)-1 and all(number(v) and v>=0 for v in durations) and sum(durations)>0:
        for v in durations: seconds.append(seconds[-1]+v)
        seconds=[v*r['duration']/seconds[-1] for v in seconds]
    else: seconds=[v/cum[-1]*r['duration'] for v in cum]
    import bisect
    n=min(23,max(2,math.ceil(cum[-1]/13)))
    indices={min(len(coords)-1,bisect.bisect_left(cum,cum[-1]*i/n)):None for i in range(n+1)}
    for label,p in LANDMARKS.items():
        j=min(range(len(coords)),key=lambda i:distance(coords[i],p))
        if distance(coords[j],p)<=1.3: indices[j]=label
    indices[0]=origin; indices[len(coords)-1]=dest+' vicinity'
    return [{'name':indices[i] or f'Mile {round(cum[i]/cum[-1]*r["distance"]/1609.344)} along route','lat':round(coords[i][0],5),'lon':round(coords[i][1],5),'minutes':round(seconds[i]/60),'mile':round(cum[i]/cum[-1]*r['distance']/1609.344,1)} for i in sorted(indices)]

VARS=['temperature_2m','snowfall','precipitation','wind_gusts_10m','visibility','weather_code']
def weather_points(points):
    p={'latitude':','.join(str(x['lat']) for x in points),'longitude':','.join(str(x['lon']) for x in points),'hourly':','.join(VARS),'timezone':'GMT','timeformat':'unixtime','temperature_unit':'fahrenheit','wind_speed_unit':'mph','precipitation_unit':'mm','forecast_days':7,'past_days':1}
    data=get_json('https://api.open-meteo.com/v1/forecast?'+urlencode(p),22)
    data=data if isinstance(data,list) else [data]
    if len(data)!=len(points): raise ValueError('Weather response did not match route checkpoints.')
    for f in data:
        if not isinstance(f.get('hourly'),dict) or not isinstance(f['hourly'].get('time'),list): raise ValueError('Weather response is incomplete.')
    return data

def assess(p,f,departure):
    # Use the arrival-hour and next-hour forecasts; snowfall/precipitation are preceding-hour sums.
    arrival=departure+timedelta(minutes=p['minutes']); hour=int(arrival.timestamp()//3600)*3600
    h=f['hourly']; lookup={v:i for i,v in enumerate(h['time'])}
    def values(k,times):
        arr=h.get(k,[]); out=[]
        for t in times:
            i=lookup.get(t,-1); v=arr[i] if 0<=i<len(arr) else None
            out.append(v if number(v) else None)
        return out
    cur={k:values(k,[hour,hour+3600]) for k in VARS}
    prior=values('snowfall',[hour-i*3600 for i in range(6)])
    complete=all(v is not None for vs in cur.values() for v in vs) and all(v is not None for v in prior)
    def reduce(k,fn):
        v=cur[k]; return fn(v) if all(x is not None for x in v) else None
    temp=reduce('temperature_2m',min); snow=reduce('snowfall',max); precip=reduce('precipitation',max); gust=reduce('wind_gusts_10m',max); vis=reduce('visibility',min)
    recent=sum(prior) if all(x is not None for x in prior) else None
    flags=[]; level=0
    def flag(n,text):
        nonlocal level
        level=max(level,n);flags.append(text)
    if snow is not None and snow>=2.54: flag(2,'Snowfall ≥1 in/hr')
    elif snow is not None and snow>=0.1: flag(1,'Snowfall forecast')
    if recent is not None and recent>=7.62: flag(2,'≥3 in modeled snow in preceding 6h')
    elif recent is not None and recent>=0.5: flag(1,'Recent modeled snowfall')
    if temp is not None and temp<=32: flag(1,'Air temperature at/below freezing')
    if temp is not None and temp<=32 and precip is not None and precip>=0.1: flag(2,'Precipitation with freezing air')
    if any(x in (56,57,66,67) for x in cur['weather_code']): flag(2,'Freezing drizzle/rain forecast')
    if vis is not None and vis<=400: flag(2,'Visibility ≤¼ mile')
    elif vis is not None and vis<=1609: flag(1,'Visibility ≤1 mile')
    if gust is not None and gust>=45: flag(2,'Wind gusts ≥45 mph')
    elif gust is not None and gust>=30: flag(1,'Wind gusts ≥30 mph')
    return {**p,'arrival':arrival.astimezone(MT).isoformat(),'temp':temp,'snow_in':round(snow/2.54,2) if snow is not None else None,'recent_in':round(recent/2.54,2) if recent is not None else None,'gust':gust,'visibility_mi':round(vis/1609.344,2) if vis is not None else None,'level':level,'complete':complete,'flags':flags}

def near_route(p,coords):
    # Conservative proximity screen, not a road/direction match.
    if not coords: return False
    lat=p[0]; factor=math.cos(math.radians(lat)); px,py=p[1]*69*factor,p[0]*69
    for a,b in zip(coords,coords[1:]):
        ax,ay=a[1]*69*factor,a[0]*69; bx,by=b[1]*69*factor,b[0]*69; dx,dy=bx-ax,by-ay
        if abs(px-ax)>abs(dx)+2 or abs(py-ay)>abs(dy)+2: continue
        t=max(0,min(1,((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy))) if dx or dy else 0
        if math.hypot(px-ax-t*dx,py-ay-t*dy)<=2:return True
    return False

def road_context(report,coords,departure,duration):
    rows=[]; good=0; unlocated=0; end=departure+timedelta(seconds=duration)
    for layer,info in report.get('layers',{}).items():
        if not info.get('ok'): continue
        good+=1
        for item in info.get('items',[]):
            ps=item.get('geo_points',[])
            if not ps: unlocated+=1;continue
            if not any(near_route(p,coords) for p in ps):continue
            overlaps=False
            for w in item.get('schedule',[]):
                try:
                    a=datetime.fromisoformat(w['start']) if w.get('start') else None;b=datetime.fromisoformat(w['end']) if w.get('end') else None
                    if (a is None or a<=end) and (b is None or b>=departure): overlaps=True
                except (ValueError,TypeError): pass
            if item.get('timing')=='scheduled' and not overlaps: continue
            rows.append({k:item.get(k) for k in ('route','title','detail','direction','timing','source','updated','layer','schedule')}|{'overlap':overlaps})
    rows.sort(key=lambda x:(x['layer']!='closures',x['layer']!='restrictions',not x['overlap']))
    return {'feeds':good,'unlocated':unlocated,'matches':rows[:30],'match_count':len(rows),'retrieved_at':report.get('retrieved_at')}

def plan_drive(origin,destination,date,departure):
    if destination not in RESORTS: raise ValueError('Unknown ski area.')
    if not 1<=len(origin)<=80: raise ValueError('Enter a Colorado starting city.')
    try: dt=datetime.fromisoformat(date+'T'+departure).replace(tzinfo=MT)
    except ValueError: raise ValueError('Enter a valid date and time.')
    now=datetime.now(MT)
    if dt<now-timedelta(minutes=10) or dt.date()>now.date()+timedelta(days=6): raise ValueError('Choose an upcoming departure within the next seven forecast days.')
    label,start=origin_point(origin); r,coords=fetch_route(tuple(start),tuple(RESORTS[destination])); pts=checkpoints(r,coords,label,destination)
    with ThreadPoolExecutor(max_workers=2) as pool:
        wf=pool.submit(weather_points,pts); rf=pool.submit(road_report)
        forecasts=wf.result()
        try: roads=rf.result()
        except Exception: roads={}
    windows=[]
    for shift in [-2,0,2,4]:
        dep=dt+timedelta(hours=shift)
        if shift!=0 and dep<now:continue
        checks=[assess(p,f,dep) for p,f in zip(pts,forecasts)]
        road=road_context(roads,coords,dep,r['duration'])
        windows.append({'departure':dep.isoformat(),'shift':shift,'checks':checks,'level':max(x['level'] for x in checks),'complete':all(x['complete'] for x in checks),'flagged':sum(bool(x['flags']) for x in checks),'roads':road,'arrival':(dep+timedelta(seconds=r['duration'])).isoformat()})
    step=max(1,math.ceil(len(coords)/180));line=coords[::step]
    if line[-1]!=coords[-1]:line.append(coords[-1])
    return {'origin':label,'destination':destination,'distance_mi':round(r['distance']/1609.344,1),'duration_min':round(r['duration']/60),'windows':windows,'line':line,'retrieved_at':datetime.now(timezone.utc).isoformat(),'sources':['OSRM / OpenStreetMap (demo routing)','Open-Meteo model forecasts','COtrip public map feeds (experimental)']}
