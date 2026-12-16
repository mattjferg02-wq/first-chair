"""Copper's published report, separate from model forecasts. Fail closed."""
import re, time, threading
from datetime import datetime, timezone
from urllib.request import Request, urlopen
URL='https://api.coppercolorado.com/api/v1/dor/agent-friendly/snow-reports'
_cache=None
_lock=threading.Lock()

def parse_copper(text):
    def field(label):
        m=re.search(r'^\s*'+re.escape(label)+r':\s*(\d+(?:\.\d+)?)(?:\s+inches)?\s*$',text,re.M|re.I)
        return float(m.group(1)) if m else None
    m=re.search(r'^Published Date:\s*(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s*$',text,re.M)
    if not m: raise ValueError('Report publication date missing or changed format')
    datetime.strptime(m.group(1),'%Y-%m-%d %H:%M:%S')
    vals={k:field(label) for k,label in [('overnight','Overnight snow amount'),('base','Base Depth'),('snow24','24 Hour Total'),('snow48','48 Hour Total'),('snow7','7 Day Total')]}
    if all(v is None for v in vals.values()): raise ValueError('No recognized report measurements')
    return dict(vals,published=m.group(1),retrieved=datetime.now(timezone.utc).isoformat(),source=URL)

def copper_report():
    global _cache
    with _lock:
        if _cache and time.monotonic()-_cache[0]<900: return _cache[1]
        req=Request(URL,headers={'User-Agent':'FirstChair-development/0.7','Accept':'text/plain'})
        with urlopen(req,timeout=15) as r:
            raw=r.read(200_001)
        if len(raw)>200_000: raise ValueError('Report too large')
        result=parse_copper(raw.decode('utf-8'))
        _cache=(time.monotonic(),result)
        return result

# v0.11: small, allowlisted HTML adapters for official public report pages.
# No third-party aggregator scraping. Match only explicit labeled measurements.
from html.parser import HTMLParser

REPORT_URLS={
    'monarch':'https://skimonarch.com/conditions/',
    'loveland':'https://skiloveland.com/snow-report/',
    'wolf-creek':'https://wolfcreekski.com/wcs-snow-report/',
}
class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','template','noscript','svg'): self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style','template','noscript','svg'): self.skip=max(0,self.skip-1)
    def handle_data(self,data):
        if not self.skip and data.strip(): self.parts.append(data.strip())

def page_text(html):
    p=VisibleText();p.feed(html)
    return re.sub(r'\s+',' ',' '.join(p.parts)).replace('”','"').replace('″','"').strip()

NUM=r'(\d+(?:\.\d+)?)'
INCH=NUM+r'\s*(?:"|inches\b|in\b)'
DATE=r'([A-Za-z]{3,9}\s+\d{1,2},\s+\d{4})'
def one(pattern,text):
    m=re.search(pattern,text,re.I)
    return float(m.group(1)) if m else None

def pair(pattern,text):
    m=re.search(pattern,text,re.I)
    if not m:return None,None
    a,b=map(int,m.groups())
    return (a,b) if 0<=a<=b and b>0 else (None,None)

def section(text,start,end):
    m=re.search(start+r'(.*?)'+end,text,re.I)
    if not m:raise ValueError('Official report section missing or changed')
    return m.group(1)

def published(date,clock=''):
    for fmt in ('%B %d, %Y','%b %d, %Y'):
        try:d=datetime.strptime(date,fmt);break
        except ValueError:continue
    else:raise ValueError('Unrecognized report date')
    if clock:
        for fmt in ('%I:%M %p','%H:%M'):
            try:t=datetime.strptime(clock.upper(),fmt);d=d.replace(hour=t.hour,minute=t.minute);break
            except ValueError:continue
        else:raise ValueError('Unrecognized report time')
    return d.strftime('%Y-%m-%d %H:%M') if clock else d.strftime('%Y-%m-%d')

def parse_monarch(t):
    s=section(t,r'\bSnow Report\b',r'Sign.up to Receive Powder Alerts|Photo/Video of the Day')
    # Six values precede six headers on the official report table.
    m=re.search((INCH+r'\s+')*6+r'Overnight\s+24 hours\s+48 hours\s+7 days\s+Base\s+Season total',s,re.I)
    d=re.search(r'Last Updated:\s*'+DATE+r'\s*[-–]\s*(\d{1,2}:\d{2}\s*[AP]M)',s,re.I)
    if not m or not d:raise ValueError('Monarch snow report table or timestamp missing')
    vals=dict(zip(('overnight','snow24','snow48','snow7','base','season'),map(float,m.groups())))
    vals['lifts_open'],vals['lifts_total']=pair(r'Lifts Open:\s*(\d+)\s+of\s+(\d+)',s)
    vals['trails_open'],vals['trails_total']=pair(r'Trails Open:\s*(\d+)\s+of\s+(\d+)',s)
    return dict(vals,published=published(d[1],d[2]))

def parse_loveland(t):
    m=re.search(r'(\d{1,2}:\d{2}\s*[AP]M)\s+REPORT\s*[-–—]\s*'+DATE,t,re.I)
    if not m:raise ValueError('Loveland report timestamp missing')
    s=t[m.end():];s=re.split(r'Weather Conditions\s*&\s*Forecast',s,flags=re.I)[0]
    vals={k:one(INCH+r'\s*'+label,s) for k,label in [('snow24','24 HOUR'),('snow48','48 HOUR'),('snow72','72 HOUR'),('midway','MID-MTN')]}
    vals['lifts_open'],vals['lifts_total']=pair(r'(\d+)\s+of\s+(\d+)\s+LIFTS',s)
    vals['trails_open'],vals['trails_total']=pair(r'(\d+)\s+of\s+(\d+)\s+TRAILS',s)
    if vals['snow24'] is None or vals['lifts_open'] is None:raise ValueError('Loveland report measurements missing')
    return dict(vals,published=published(m[2],m[1]))

def parse_wolf(t):
    s=section(t,r'Wolf Creek snow report\s+Snow Conditions',r'Events\s*&\s*Comments:')
    d=re.search(r'Updated:\s*'+DATE+r'\s*[-–]\s*(\d{1,2}:\d{2})',s,re.I)
    if not d:raise ValueError('Wolf Creek report timestamp missing')
    vals={k:one(label+r'\s*'+INCH,s) for k,label in [('summit','Summit Snow Depth'),('midway','Midway Snow Depth'),('snow24','24 hours'),('snow48','48 hours'),('snow72','72 hours'),('snow7','7 days'),('season','Snowfall YTD')]}
    vals['terrain_pct']=one(r'Percentage Open\s*'+NUM+r'\s*%',s)
    if vals['terrain_pct'] is not None and not 0<=vals['terrain_pct']<=100: vals['terrain_pct']=None
    vals['lifts_open']=one(r'Number of Lifts\s*'+NUM,s)
    if vals['snow24'] is None or vals['terrain_pct'] is None:raise ValueError('Wolf Creek report measurements missing')
    return dict(vals,published=published(d[1],d[2]))

PARSERS={'monarch':parse_monarch,'loveland':parse_loveland,'wolf-creek':parse_wolf}
REPORT_IDS=frozenset(['copper',*PARSERS])
_caches={}
_report_locks={k:threading.Lock() for k in PARSERS}

def resort_report(key):
    if key=='copper':return copper_report()
    if key not in PARSERS:raise ValueError('Unsupported resort')
    with _report_locks[key]:
        cached=_caches.get(key)
        if cached and time.monotonic()-cached[0]<900:return cached[1]
        url=REPORT_URLS[key]
        req=Request(url,headers={'User-Agent':'FirstChair-personal-development/0.11','Accept':'text/html'})
        with urlopen(req,timeout=15) as r:
            raw=r.read(3_000_001)
            charset=r.headers.get_content_charset() or 'utf-8'
        if len(raw)>3_000_000:raise ValueError('Report too large')
        result=PARSERS[key](page_text(raw.decode(charset,errors='replace')))
        result.update(source=url,retrieved=datetime.now(timezone.utc).isoformat(),published_zone='Source clock; timezone not specified')
        _caches[key]=(time.monotonic(),result)
        return result
