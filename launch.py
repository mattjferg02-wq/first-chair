"""First Chair local-only development launcher. Python 3 standard library."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from urllib.error import HTTPError
import functools, json, threading, webbrowser
from resort_reports import resort_report, REPORT_IDS
from roads import road_report
from drive import plan_drive
from weather_cache import query_key, weather_cache

ROOT = Path(__file__).resolve().parent
STATIC = {'/icon.svg', '/manifest.webmanifest', '/', '/index.html', '/polish.css', '/score.js', '/passes.js', '/reports.js', '/roads.js', '/drive.js', '/beaver.jpg', '/breck.jpg', '/chair.jpg', '/keystone.jpg', '/mountain.jpg', '/skier.jpg', '/vail.jpg', '/welcome.jpg'}
class Handler(SimpleHTTPRequestHandler):
    def do_HEAD(self):
        if self.headers.get('Host') not in ('127.0.0.1:8765','localhost:8765') or urlsplit(self.path).path not in STATIC:
            self.send_error(404); return
        if urlsplit(self.path).path=='/': self.path='/index.html'
        return super().do_HEAD()
    def do_GET(self):
        parts = urlsplit(self.path)
        if self.headers.get('Host') not in ('127.0.0.1:8765','localhost:8765'):
            self.send_error(403, 'Local requests only'); return
        if parts.path not in ('/api/weather','/api/resort-report','/api/roads','/api/drive','/api/health'):
            if parts.path not in STATIC: self.send_error(404); return
            if parts.path == '/': self.path='/index.html'
            return super().do_GET()
        def respond(status, data, headers=None):
            self.send_response(status)
            self.send_header('Content-Type','application/json')
            self.send_header('Cache-Control','no-store')
            for key,value in (headers or {}).items(): self.send_header(key,value)
            self.end_headers()
            self.wfile.write(data)
        if parts.path == '/api/health':
            return respond(200,b'{"version":"0.14","server":"ok","provider_status":"not tested by this endpoint"}')
        if parts.path == '/api/drive':
            q=parse_qs(parts.query)
            if set(q)!={'origin','destination','date','departure'} or any(len(v)!=1 for v in q.values()) or len(parts.query)>1000:
                return respond(400,b'{"error":true,"reason":"Invalid trip query"}')
            try:
                data=plan_drive(**{k:v[0] for k,v in q.items()})
                return respond(200,json.dumps(data).encode())
            except ValueError as e:
                return respond(400,json.dumps({'error':True,'reason':str(e)}).encode())
            except Exception as e:
                return respond(502,json.dumps({'error':True,'reason':str(e)[:300]}).encode())
        if parts.path == '/api/roads':
            if parts.query: return respond(400,b'{"error":true,"reason":"Unexpected query"}')
            return respond(200,json.dumps(road_report()).encode())
        if parts.path == '/api/resort-report':
            q=parse_qs(parts.query)
            if set(q)!={'resort'} or len(q['resort'])!=1 or q['resort'][0] not in REPORT_IDS:
                return respond(400,b'{"error":true,"reason":"Unsupported resort"}')
            try:
                return respond(200,json.dumps(resort_report(q['resort'][0])).encode())
            except Exception as e:
                return respond(502,json.dumps({'error':True,'reason':str(e)}).encode())
        try:
            if len(parts.query)>4000: raise ValueError('Query too long')
            key=query_key(parse_qs(parts.query,keep_blank_values=True))
        except ValueError as e:
            return respond(400,json.dumps({'error':True,'reason':str(e)}).encode())
        try:
            data,stamp,hit=weather_cache.get(key)
            return respond(200,data,{'X-FC-Retrieved-At':stamp,'X-FC-Cache':'hit' if hit else 'miss'})
        except HTTPError as e:
            return respond(e.code,e.read(65536))
        except Exception as e:
            return respond(502,json.dumps({'error':True,'reason':str(e)}).encode())
if __name__=='__main__':
    try:
        server=ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Handler,directory=str(ROOT)))
    except OSError as e:
        print('Cannot start First Chair on port 8765:',e,flush=True)
        raise SystemExit(1)
    url='http://127.0.0.1:8765/'
    print('First Chair:',url,'\nKeep Terminal open while using the app. Press Control+C to stop.',flush=True)
    threading.Timer(0.5,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
