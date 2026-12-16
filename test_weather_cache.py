import unittest, threading, time
from concurrent.futures import ThreadPoolExecutor
from weather_cache import WeatherCache, query_key
class WeatherTests(unittest.TestCase):
    def test_key(self):
        self.assertEqual(query_key({'latitude':['39'],'longitude':['-106']}),query_key({'longitude':['-106'],'latitude':['39']}))
    def test_invalid(self):
        for q in [{'latitude':['NaN'],'longitude':['-106']},{'latitude':['39,40'],'longitude':['-106']},{'latitude':['39'],'longitude':['-106'],'forecast_days':['8']},{'latitude':['39'],'longitude':['-106'],'apikey':['secret']}]:
            with self.assertRaises(ValueError):query_key(q)
    def test_cache_and_expiry(self):
        t=[0]; calls=[]; c=WeatherCache(lambda k:calls.append(k) or b'{}',ttl=10,clock=lambda:t[0]); first=c.get('a'); second=c.get('a'); self.assertFalse(first[2]);self.assertTrue(second[2]);self.assertEqual(first[1],second[1]);t[0]=10;self.assertFalse(c.get('a')[2]);self.assertEqual(calls,['a','a'])
    def test_failure_not_cached(self):
        calls=[]
        def bad(k):calls.append(k);raise OSError('offline')
        c=WeatherCache(bad)
        for _ in range(2):
            with self.assertRaises(OSError):c.get('a')
        self.assertEqual(len(calls),2)
    def test_eviction(self):
        c=WeatherCache(lambda k:k.encode(),limit=2)
        for k in 'abc':c.get(k)
        self.assertFalse(c.get('a')[2]);self.assertEqual(len(c.cache),2)
    def test_concurrent(self):
        calls=[]
        def fetch(k):calls.append(k);time.sleep(.05);return b'{}'
        c=WeatherCache(fetch)
        with ThreadPoolExecutor(max_workers=5) as p: results=list(p.map(c.get,['a']*5))
        self.assertEqual(calls,['a']);self.assertEqual(sum(not x[2] for x in results),1)
if __name__=='__main__':unittest.main()
