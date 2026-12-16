import unittest
from datetime import datetime,timedelta,timezone
from unittest.mock import patch
import drive, roads
class DriveTest(unittest.TestCase):
    def setUp(self):
        self.dep=datetime.now(drive.MT).replace(minute=0,second=0,microsecond=0)+timedelta(days=1)
        self.p={'name':'Test','lat':39.7,'lon':-105.7,'minutes':30,'mile':30}
    def forecast(self,points,storm=True):
        t=int(self.dep.timestamp()//3600)*3600; times=list(range(t-12*3600,t+18*3600,3600))
        def val(k,h):
            if k=='temperature_2m':return 23 if storm else 45
            if k=='snowfall':return 3.0 if storm and h<=t+3600 else 0.0
            if k=='precipitation':return 2 if storm and h<=t+3600 else 0
            if k=='wind_gusts_10m':return 15
            if k=='visibility':return 800 if storm else 15000
            return 73 if storm else 0
        return [{'hourly':{'time':times,**{k:[val(k,h) for h in times] for k in drive.VARS}}} for _ in points]
    def test_storm(self):
        x=drive.assess(self.p,self.forecast([self.p])[0],self.dep)
        self.assertEqual(x['level'],2);self.assertTrue(x['complete']);self.assertAlmostEqual(x['recent_in'],18/2.54,places=2)
    def test_missing(self):
        f=self.forecast([self.p],False)[0]; del f['hourly']['visibility']; x=drive.assess(self.p,f,self.dep);self.assertFalse(x['complete']);self.assertIsNone(x['visibility_mi'])
    def test_dry(self):
        x=drive.assess(self.p,self.forecast([self.p],False)[0],self.dep); self.assertEqual(x['level'],0);self.assertTrue(x['complete'])
    def test_geo_and_scheduled(self):
        coords=[(39.74,-105.0),(39.70,-105.7),(39.48,-106.06)]; a=self.dep.astimezone(timezone.utc); b=a+timedelta(hours=2)
        item={'layer':'closures','geo_points':[[39.70,-105.7]],'timing':'scheduled','schedule':[{'start':a.isoformat(),'end':b.isoformat()}],'title':'Test closure'}
        report={'layers':{'closures':{'ok':True,'items':[item,{**item,'geo_points':[[37.0,-108.0]]},{**item,'geo_points':[]}]}}}
        x=drive.road_context(report,coords,self.dep,3600);self.assertEqual(x['match_count'],1);self.assertEqual(x['unlocated'],1);self.assertTrue(x['matches'][0]['overlap'])
        self.assertEqual(drive.road_context(report,coords,self.dep+timedelta(hours=4),3600)['match_count'],0)
    def test_whole_plan(self):
        coords=[(39.7392,-104.9903),(39.7425,-105.5136),(39.7061,-105.6975),(39.678,-105.918),(39.632,-106.074),(39.48,-106.065)]
        r={'duration':7200,'distance':150000,'legs':[]}
        report={'layers':{k:{'ok':True,'items':[]} for k in roads.LAYERS}}
        with patch('drive.fetch_route',return_value=(r,coords)),patch('drive.weather_points',side_effect=self.forecast),patch('drive.road_report',return_value=report):
            result=drive.plan_drive('Denver, CO','Breckenridge',self.dep.date().isoformat(),self.dep.strftime('%H:%M'))
        self.assertEqual(len(result['windows']),4);self.assertEqual(result['duration_min'],120);self.assertEqual(result['windows'][1]['roads']['feeds'],5);self.assertTrue(any(x['name']=='Georgetown' for x in result['windows'][1]['checks']));self.assertTrue(result['windows'][1]['complete'])
    def test_road_geo(self):
        f={'geometry':{'type':'LineString','coordinates':[[-105.7,39.7],[-105.8,39.7]]},'properties':{'route':'I-70'}}
        x=roads.normalize(f,'winter',int(self.dep.timestamp()*1000));self.assertEqual(x['geo_points'],[[39.7,-105.7],[39.7,-105.8]])
if __name__=='__main__':unittest.main()
