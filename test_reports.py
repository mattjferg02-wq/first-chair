import unittest
from unittest.mock import patch, MagicMock
from resort_reports import page_text, parse_monarch, parse_loveland, parse_wolf, resort_report, parse_copper, _caches

# Synthetic HTML fixtures modeled on visible labels/order of official sites,
# not captured raw upstream HTML or current conditions.
MONARCH='''<html><script>Snow Report 999</script><h3>Snow Report</h3><table><tr><td>0&quot;</td><td>2.5″</td><td>3"</td><td>6"</td><td>25"</td><td>50"</td></tr><tr><td>Overnight</td><td>24 hours</td><td>48 hours</td><td>7 days</td><td>Base</td><td>Season total</td></tr></table><p>Last Updated: December 15, 2026 - 05:36 AM</p><p>Lifts Open: 6 of 9</p><p>Trails Open: 61 of 80</p><a>Sign-up to Receive Powder Alerts via Email</a></html>'''
LOVELAND='''<h1>Snow Report &amp; Weather</h1><h2>6:00 AM REPORT – December 15, 2026</h2><h1>2.5"</h1><h5>24 HOUR</h5><h1>3.5"</h1><h5>48 HOUR</h5><h1>4"</h1><h5>72 HOUR</h5><h1>19"</h1><h5>MID-MTN</h5><h1>5</h1><h5>of 10 LIFTS</h5><h1>13</h1><h5>of 94 TRAILS</h5><h2>Weather Conditions &amp; Forecast</h2>'''
WOLF='''<h1>Wolf Creek snow report</h1><h2>Snow Conditions</h2><h4>Updated: Dec 15, 2026 - 06:12</h4><p>Summit Snow Depth</p><p>48"</p><p>Midway Snow Depth</p><p>41"</p><p>Snowfall YTD</p><p>89"</p><p>24 hours</p><p>0"</p><p>48 hours</p><p>2"</p><p>72 hours</p><p>3"</p><p>7 days</p><p>4"</p><p>Percentage Open</p><p>100%</p><p>Number of Lifts</p><p>10</p><h2>Events &amp; Comments:</h2>'''
class ReportsTest(unittest.TestCase):
 def test_monarch(self):
  d=parse_monarch(page_text(MONARCH));self.assertEqual((d['overnight'],d['snow24'],d['trails_open'],d['trails_total']),(0,2.5,61,80));self.assertEqual(d['published'],'2026-12-15 05:36')
 def test_loveland(self):
  d=parse_loveland(page_text(LOVELAND));self.assertEqual((d['snow24'],d['midway'],d['lifts_open'],d['lifts_total']),(2.5,19,5,10));self.assertNotIn('base',d)
 def test_wolf(self):
  d=parse_wolf(page_text(WOLF));self.assertEqual((d['snow24'],d['terrain_pct'],d['lifts_open'],d['summit']),(0,100,10,48));self.assertNotIn('lifts_total',d)
 def test_missing(self):
  for p in (parse_wolf,parse_monarch,parse_loveland):
   with self.assertRaises(ValueError):p('Service unavailable')
 def test_invalid_count(self):
  self.assertIsNone(parse_monarch(page_text(MONARCH.replace('6 of 9','99 of 9')))['lifts_open'])
 def test_missing_is_not_zero(self):
  self.assertIsNone(parse_wolf(page_text(WOLF.replace('48"','N/A')))['summit'])
 def test_copper_preserved(self):
  d=parse_copper('Published Date: 2026-12-15 06:12:00\n24 Hour Total: 0 inches\nBase Depth: 12 inches');self.assertEqual(d['snow24'],0);self.assertEqual(d['base'],12)
 def test_fetch_cache_and_allowlist(self):
  _caches.clear()
  with patch('resort_reports.urlopen') as fetch:
   r=fetch.return_value.__enter__.return_value;r.read.return_value=MONARCH.encode();r.headers.get_content_charset.return_value='utf-8'
   self.assertEqual(resort_report('monarch')['snow24'],2.5);self.assertEqual(resort_report('monarch')['snow24'],2.5);self.assertEqual(fetch.call_count,1)
   with self.assertRaises(ValueError):resort_report('https://example.org')
  _caches.clear()
if __name__=='__main__':unittest.main()
