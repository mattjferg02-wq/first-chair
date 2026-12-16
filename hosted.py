"""Invitation-only WSGI preview. Run behind managed HTTPS using one Gunicorn worker.
No live road, resort or routing calls in this hosted release pending provider clearance.
"""
import base64, binascii, hmac, json, mimetypes, os, threading, time, logging, socket, ssl
from urllib.error import HTTPError, URLError

log = logging.getLogger("gunicorn.error")
from collections import deque
from pathlib import Path
from urllib.parse import parse_qs
from weather_cache import WeatherCache, query_key, upstream

ROOT = Path(__file__).resolve().parent
STATIC = {'index.html','polish.css','score.js','passes.js','reports.js','roads.js','drive.js', 'beaver.jpg','breck.jpg','chair.jpg','keystone.jpg','mountain.jpg','skier.jpg','vail.jpg','welcome.jpg','manifest.webmanifest','icon.svg'}
POINTS = {tuple(p) for p in json.loads((ROOT/'resort_points.json').read_text()).values()}
FIELDS = {'daily':'snowfall_sum,temperature_2m_max,temperature_2m_min,wind_speed_10m_max', 'hourly':'temperature_2m,snowfall,wind_speed_10m,wind_gusts_10m,weather_code','temperature_unit':'fahrenheit','wind_speed_unit':'mph','precipitation_unit':'mm','forecast_days':'7'}
class Limit(Exception): pass
class Budget:
    def __init__(self, cap, seconds):
        self.cap=cap; self.seconds=seconds; self.entries=deque(); self.total=0; self.lock=threading.Lock()
    def take(self, cost=1):
        with self.lock:
            now=time.monotonic()
            while self.entries and self.entries[0][0]<=now-self.seconds:
                self.total-=self.entries.popleft()[1]
            if self.total+cost>self.cap: return False
            self.entries.append((now,cost)); self.total+=cost; return True
# Shared, conservative in-process limits; one worker only. Reset on process restart.
requests=Budget(90,60); upstream_minute=Budget(120,60); upstream_day=Budget(1500,86400)
def bounded_fetch(key):
    cost=2*len(parse_qs(key)['latitude'][0].split(','))
    if not upstream_minute.take(cost) or not upstream_day.take(cost): raise Limit('Preview weather request budget reached. Try later.')
    return upstream(key)
cache=WeatherCache(fetch=bounded_fetch)

def validate_weather(query):
    if len(query)>4000: raise ValueError('Query too long')
    q=parse_qs(query,keep_blank_values=True,max_num_fields=12)
    key=query_key(q)
    if set(q)!=set(FIELDS)|{'latitude','longitude','timezone'}: raise ValueError('Unsupported weather parameters')
    if any(q[k]!=[v] for k,v in FIELDS.items()): raise ValueError('Unsupported forecast fields or units')
    points=list(zip(map(float,q['latitude'][0].split(',')),map(float,q['longitude'][0].split(','))))
    if len(points)>5 or any(p not in POINTS for p in points) or len(set(points))!=len(points): raise ValueError('Only catalog resort points are supported')
    if q['timezone']!=[','.join(['America/Denver']*len(points))]: raise ValueError('Unsupported timezone')
    return key

def application(env,start):
    method=env.get('REQUEST_METHOD','GET'); path=env.get('PATH_INFO','/'); query=env.get('QUERY_STRING','')
    def respond(status,data,ctype='application/json; charset=utf-8',extra=()):
        if not isinstance(data,bytes): data=json.dumps(data).encode()
        headers=[('Content-Type',ctype),('Content-Length',str(len(data))),('Cache-Control','no-store'),('X-Content-Type-Options','nosniff'),('X-Frame-Options','DENY'),('Referrer-Policy','no-referrer'),('X-Robots-Tag','noindex, nofollow'),('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")]
        start(status,headers+list(extra)); return [b'' if method=='HEAD' else data]
    def error(status,reason,extra=()): return respond(status,{'error':True,'reason':reason},extra=extra)
    if method not in ('GET','HEAD'): return error('405 Method Not Allowed','Read-only preview',(('Allow','GET, HEAD'),))
    if path=='/api/health': return respond('200 OK',{'version':'0.14.1','server':'ok','provider_status':'not tested'})
    secret=os.environ.get('BETA_PASSWORD','')
    hosts={h.strip().lower() for h in (os.environ.get('RENDER_EXTERNAL_HOSTNAME','')+','+os.environ.get('ALLOWED_HOSTS','')).split(',') if h.strip()}
    if len(secret)<16 or not hosts: return error('503 Service Unavailable','Preview access is not configured.')
    if env.get('HTTP_HOST','').lower() not in hosts: return error('403 Forbidden','Unrecognized host.')
    auth=env.get('HTTP_AUTHORIZATION','')
    try:
        valid=auth.startswith('Basic ') and len(auth)<4096 and hmac.compare_digest(base64.b64decode(auth[6:],validate=True),('firstchair:'+secret).encode())
    except (ValueError,binascii.Error): valid=False
    if not valid: return error('401 Unauthorized','Invitation password required.',(('WWW-Authenticate','Basic realm="First Chair preview", charset="UTF-8"'),))
    if path.startswith('/api/'):
        if not requests.take(): return error('429 Too Many Requests','Preview busy. Retry in one minute.',(('Retry-After','60'),))
        if path in ('/api/roads','/api/drive','/api/resort-report'):
            return error('503 Service Unavailable','Automated feed paused in the hosted preview pending data-provider approval. Use official report links.')
        if path!='/api/weather': return error('404 Not Found','Not found')
        if method=='HEAD': return error('405 Method Not Allowed','Use GET.',(('Allow','GET'),))
        try: key=validate_weather(query)
        except (ValueError,TypeError,OverflowError): return error('400 Bad Request','Invalid or unsupported weather query.')
        try:
            body,stamp,hit=cache.get(key)
            return respond('200 OK',body,extra=(('X-FC-Retrieved-At',stamp),('X-FC-Cache','hit' if hit else 'miss')))
        except Limit as e: return error('429 Too Many Requests',str(e), (('Retry-After','60'),))
        except HTTPError as e:
            log.warning('First Chair weather upstream HTTP %s', e.code)
            if e.code == 429:
                return error('503 Service Unavailable','Open-Meteo HTTP 429: provider rate limit. Retry later.',(('Retry-After','60'),))
            return error('502 Bad Gateway',f'Open-Meteo returned HTTP {e.code}.')
        except URLError as e:
            reason = e.reason
            kind = ('TLS certificate verification failed' if isinstance(reason, ssl.SSLCertVerificationError) else
                    'DNS lookup failed' if isinstance(reason, socket.gaierror) else
                    'connection timed out' if isinstance(reason, TimeoutError) else type(reason).__name__)
            log.warning('First Chair weather connection failure: %s',kind)
            return error('502 Bad Gateway',f'Open-Meteo connection failed: {kind}.')
        except TimeoutError:
            log.warning('First Chair weather request timed out')
            return error('504 Gateway Timeout','Weather request timed out. Retry later.')
        except ssl.SSLError:
            log.warning('First Chair weather TLS error')
            return error('502 Bad Gateway','Open-Meteo TLS connection failed.')
        except ValueError:
            log.warning('First Chair weather response was invalid')
            return error('502 Bad Gateway','Open-Meteo returned invalid forecast data.')
        except Exception as e:
            log.error('First Chair weather unexpected exception: %s',type(e).__name__)
            return error('502 Bad Gateway',f'Weather proxy error: {type(e).__name__}.')
    name='index.html' if path=='/' else path.lstrip('/')
    if name not in STATIC or path not in ('/','/'+name): return error('404 Not Found','Not found')
    data=(ROOT/name).read_bytes()
    if name=='index.html': data=data.replace(b'<head>',b'<head><script>window.FC_HOSTED=true;</script>',1)
    typ='application/manifest+json' if name.endswith('.webmanifest') else mimetypes.guess_type(name)[0] or 'application/octet-stream'
    return respond('200 OK',data,typ)
