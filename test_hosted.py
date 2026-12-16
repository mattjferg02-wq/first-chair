import base64, os, unittest
from unittest.mock import patch
from urllib.parse import urlencode
from wsgiref.util import setup_testing_defaults
import hosted

class HostedTests(unittest.TestCase):
    def setUp(self):
        self.env=patch.dict(os.environ,{'BETA_PASSWORD':'test-only-password-long','RENDER_EXTERNAL_HOSTNAME':'example.onrender.com','ALLOWED_HOSTS':''});self.env.start();self.addCleanup(self.env.stop)
        self.auth='Basic '+base64.b64encode(b'firstchair:test-only-password-long').decode()
        self.query=urlencode({**hosted.FIELDS,'latitude':'39.48','longitude':'-106.065','timezone':'America/Denver'})
    def call(self,path='/',query='',auth=True,host='example.onrender.com',method='GET'):
        env={};setup_testing_defaults(env);env.update(PATH_INFO=path,QUERY_STRING=query,HTTP_HOST=host,REQUEST_METHOD=method)
        if auth:env['HTTP_AUTHORIZATION']=self.auth
        out=[];body=b''.join(hosted.application(env,lambda status,headers:out.extend([status,dict(headers)])))
        return out[0],out[1],body
    def test_health_public(self): self.assertEqual(self.call('/api/health',auth=False)[0],'200 OK')
    def test_auth(self):
        status,headers,_=self.call(auth=False);self.assertEqual(status,'401 Unauthorized');self.assertIn('WWW-Authenticate',headers)
        self.auth='Basic bad!';self.assertEqual(self.call()[0],'401 Unauthorized')
    def test_host(self): self.assertEqual(self.call(host='other.example')[0],'403 Forbidden')
    def test_fail_closed(self):
        with patch.dict(os.environ,{'BETA_PASSWORD':''}):self.assertEqual(self.call()[0],'503 Service Unavailable')
    def test_assets(self):
        status,headers,body=self.call();self.assertEqual(status,'200 OK');self.assertIn(b'window.FC_HOSTED=true',body);self.assertIn('noindex',headers['X-Robots-Tag']);self.assertEqual(self.call('/hosted.py')[0],'404 Not Found');self.assertEqual(self.call('/manifest.webmanifest')[0],'200 OK')
    def test_provider_gates(self):
        for route in ('/api/drive','/api/roads','/api/resort-report'):self.assertEqual(self.call(route)[0],'503 Service Unavailable')
    def test_weather(self):
        with patch.object(hosted.cache,'get',return_value=(b'{"daily":{}}','2026-12-15T00:00:00Z',True)) as get:
            status,h,b=self.call('/api/weather',self.query);self.assertEqual(status,'200 OK');self.assertEqual(h['X-FC-Cache'],'hit');get.assert_called_once()
    def test_reject_arbitrary_weather(self):
        for q in (self.query.replace('39.48','40.00'),self.query+'&apikey=secret',self.query.replace('forecast_days=7','forecast_days=14')):self.assertEqual(self.call('/api/weather',q)[0],'400 Bad Request')
    def test_budget(self):
        b=hosted.Budget(2,60);self.assertTrue(b.take(2));self.assertFalse(b.take())
    def test_method(self): self.assertEqual(self.call(method='POST')[0],'405 Method Not Allowed')
if __name__=='__main__':unittest.main()
