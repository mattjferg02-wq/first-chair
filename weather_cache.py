"""Bounded in-memory cache for successful point forecasts; never serve expired entries."""
from collections import OrderedDict
from datetime import datetime, timezone
from urllib.parse import urlencode, parse_qs
import json, threading, time, math
from urllib.request import Request, urlopen

BASE='https://api.open-meteo.com/v1/forecast'
ALLOWED={'latitude','longitude','daily','hourly','timezone','temperature_unit','wind_speed_unit','precipitation_unit','forecast_days'}

def query_key(q):
    if set(q)-ALLOWED or not {'latitude','longitude'}<=set(q) or any(len(v)!=1 for v in q.values()):
        raise ValueError('Invalid query')
    lat=q['latitude'][0].split(','); lon=q['longitude'][0].split(',')
    if not 1<=len(lat)==len(lon)<=10: raise ValueError('Invalid location count')
    for x,y in zip(lat,lon):
        if not (math.isfinite(float(x)) and math.isfinite(float(y)) and -90<=float(x)<=90 and -180<=float(y)<=180): raise ValueError('Invalid coordinates')
    if not 1<=int(q.get('forecast_days',['7'])[0])<=7: raise ValueError('Forecast must be 1–7 days')
    return urlencode(sorted((k,v[0]) for k,v in q.items()))

def upstream(key):
    req=Request(BASE+'?'+key,headers={'User-Agent':'FirstChair-development/0.13','Accept':'application/json'})
    with urlopen(req,timeout=15) as r: raw=r.read(2_000_001)
    if len(raw)>2_000_000: raise ValueError('Forecast response too large')
    data=json.loads(raw)
    rows=data if isinstance(data,list) else [data]
    if len(rows)!=len(parse_qs(key)['latitude'][0].split(',')) or any(not isinstance(x,dict) or x.get('error') or not any(isinstance(x.get(k),dict) and x[k].get('time') for k in ('daily','hourly')) for x in rows): raise ValueError('Invalid forecast response')
    return raw

class WeatherCache:
    def __init__(self, fetch=upstream, ttl=600, limit=64, clock=time.monotonic):
        self.fetch=fetch; self.ttl=ttl; self.limit=limit; self.clock=clock
        self.cache=OrderedDict(); self.pending=set(); self.cv=threading.Condition(); self.slots=threading.BoundedSemaphore(4)
    def get(self,key):
        with self.cv:
            while True:
                item=self.cache.get(key)
                if item and self.clock()-item[0]<self.ttl:
                    self.cache.move_to_end(key); return item[1],item[2],True
                if key not in self.pending:
                    self.pending.add(key); break
                if not self.cv.wait(timeout=18): raise TimeoutError('Weather request already in progress; retry shortly')
        try:
            with self.slots:
                body=self.fetch(key)
            stamp=datetime.now(timezone.utc).isoformat()
            with self.cv:
                self.cache[key]=(self.clock(),body,stamp); self.cache.move_to_end(key)
                while len(self.cache)>self.limit:self.cache.popitem(last=False)
            return body,stamp,False
        finally:
            with self.cv:
                self.pending.discard(key); self.cv.notify_all()

weather_cache=WeatherCache()
