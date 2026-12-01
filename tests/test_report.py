import json
import tempfile
import unittest
from unittest.mock import patch, Mock
from pathlib import Path
import requests
from crypto_report import build_report, fixture, fetch_latest, save_report, main


def asset(i,p,r,v=80_000_000,rank=None):
    return {'id':i,'cmc_rank':rank or i,'name':str(i),'symbol':str(i),'quote':{'USD':{'price':p,'percent_change_24h':r,'volume_24h':v}}}

class ReportTests(unittest.TestCase):
    def test_return(self):
        r=build_report([asset(1,200,100),asset(2,100,0)])
        self.assertAlmostEqual(r['basket']['return_24h_pct'],50)
        self.assertEqual(r['basket']['actual_count'],2)
    def test_loss(self):
        self.assertAlmostEqual(build_report([asset(1,50,-50)])['basket']['return_24h_pct'],-50)
    def test_rank(self):
        r=build_report([asset(1,1,1,rank=2),asset(2,100,1,rank=1)],top_n=1)
        self.assertEqual(r['basket']['current_value_usd'],100)
    def test_signs(self):
        r=build_report([asset(1,1,1),asset(2,1,-1),asset(3,1,-3),asset(4,1,0)])
        self.assertEqual([x['id'] for x in r['top_losers']],[3,2]); self.assertEqual(len(r['top_gainers']),1)
    def test_fixture(self):
        r=build_report(fixture());self.assertEqual(r['valid_count'],100);self.assertEqual(r['highest_volume']['id'],100)
        self.assertEqual(r['basket']['current_value_usd'],410);self.assertEqual(len(r['top_losers']),10)
    def test_invalid(self):
        r=build_report([asset(1,1,0),asset(2,0,1),asset(3,1,0,None),{},asset(4,1,-100),asset(5,float('nan'),0),asset(1,2,0)])
        self.assertEqual(r['skipped_count'],6)
    def test_empty(self):
        with self.assertRaises(ValueError):build_report([])
    def test_threshold(self):
        r=build_report([asset(1,5,0,76_000_000),asset(2,7,0,76_000_001)])
        self.assertEqual(r['high_volume']['one_unit_each_cost_usd'],7)
    def test_save(self):
        with tempfile.TemporaryDirectory() as d:
            r=build_report(fixture()); a=save_report(r,d);b=save_report(r,d)
            self.assertNotEqual(a,b);self.assertEqual(json.loads(a.read_text()),r)
    @patch('crypto_report.requests.get')
    def test_api(self,get):
        get.return_value=Mock();get.return_value.json.return_value={'data':fixture(),'status':{'error_code':0}}
        self.assertEqual(len(fetch_latest('fake')),100);self.assertEqual(get.call_args.kwargs['timeout'],(5,30))
        self.assertEqual(get.call_args.kwargs['headers']['X-CMC_PRO_API_KEY'],'fake')
        fetch_latest('fake',keyless=True);self.assertNotIn('X-CMC_PRO_API_KEY',get.call_args.kwargs['headers'])
    @patch('crypto_report.requests.get')
    def test_v3_keyless_response(self,get):
        rows=fixture()
        for row in rows:
            row['quote']=[{'symbol':'EUR','price':0.01},{'symbol':'USD','id':2781,**row['quote']['USD']}]
        get.return_value=Mock()
        get.return_value.json.return_value={'data':rows,'status':{'error_code':'0'}}
        result=build_report(fetch_latest(keyless=True))
        self.assertEqual(result['valid_count'],100)
        self.assertEqual(result['basket']['current_value_usd'],410)
        self.assertAlmostEqual(result['basket']['return_24h_pct'],build_report(fixture())['basket']['return_24h_pct'])
    @patch('crypto_report.requests.get')
    def test_v3_error_status(self,get):
        get.return_value=Mock()
        for code in ('1002','1008',1002,True,'invalid'):
            get.return_value.json.return_value={'data':fixture(),'status':{'error_code':code}}
            with self.assertRaises(ValueError):fetch_latest(keyless=True)
    def test_v3_missing_or_duplicate_usd(self):
        a,b,c=asset(1,1,0),asset(2,2,0),asset(3,3,0)
        a['quote']=[{'symbol':'EUR','price':1}]
        b['quote']=[{'symbol':'USD',**b['quote']['USD']}]*2
        result=build_report([a,b,c])
        self.assertEqual(result['skipped_count'],2)
        self.assertEqual(result['valid_count'],1)
    @patch('crypto_report.requests.get')
    def test_http_diagnostic(self,get):
        response=requests.Response();response.status_code=429
        get.return_value=response
        with self.assertLogs(level='ERROR') as logs:
            self.assertEqual(main(['--mode','keyless']),1)
        self.assertIn('429',logs.output[0])
    @patch('crypto_report.requests.get')
    def test_bad_api(self,get):
        get.return_value=Mock();get.return_value.json.return_value={'data':None}
        with self.assertRaises(ValueError):fetch_latest('fake')
        get.return_value.raise_for_status.side_effect=requests.HTTPError('429')
        with self.assertRaises(requests.HTTPError):fetch_latest('fake')
    @patch('crypto_report.requests.get')
    def test_demo_offline(self,get):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(main(['--output',d]),0);self.assertEqual(len(list(Path(d).glob('*.json'))),1)
        get.assert_not_called()

if __name__=='__main__': unittest.main()
