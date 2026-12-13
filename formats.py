import tempfile,os,unittest
from pathlib import Path
tmp=tempfile.TemporaryDirectory()
os.environ['FRA_HOME']=tmp.name
from data import *
class Routes(unittest.TestCase):
    def test_roundtrip(self):
        p=resolve('SIN DCT 18.25,110 NNG')
        for ext in ('json','csv','gpx','kml','txt'):
            with self.subTest(ext=ext):
                f=Path(tmp.name)/('file.'+ext)
                save(f,p,p[:2])
                a,b=load(f)
                self.assertEqual([r[1:] for r in p],[r[1:] for r in a])
                if ext=='json':self.assertEqual(b,p[:2])
    def test_nav(self):
        self.assertEqual(search('Papa Uniform')[0][0],'PU')
        self.assertEqual(search('南宁')[0][0],'ZGNN')
        self.assertRaises(ValueError,resolve,'XINVALID')
        self.assertRaises(ValueError,resolve,'94,15')
    def test_db(self):
        f=Path(tmp.name)/'navaids.csv'
        f.write_text('ident,name,latitude_deg,longitude_deg\nPU,Papa Uniform,1.42333,103.932999')
        self.assertEqual(request(['db'],f),1)
    def test_added(self):
        self.assertEqual(len(json.loads((root/'airports.json').read_text(encoding='utf-8-sig'))),123)
        self.assertEqual(resolve('SIN PVG JFK')[-1][0],'KJFK')
        self.assertEqual(search('浦东')[0][0],'ZSPD')
    def test_refresh(self):
        from unittest.mock import patch
        data='ident,type,iata_code,name,latitude_deg,longitude_deg\n'+('WSSS,large_airport,SIN,Changi,1.35019,103.994003\n'*1000)
        with patch('urllib.request.urlopen',return_value=io.BytesIO(data.encode())):
            sync_airports()
            self.assertIn('新增',state['message'])
        before=request(['status'])['count']
        with patch('urllib.request.urlopen',side_effect=OSError('offline')):
            sync_airports()
            self.assertIn('失败',state['message'])
            self.assertEqual(request(['status'])['count'],before)
            self.assertEqual(resolve('WSSS')[0][0],'WSSS')
    def test_key(self):
        self.assertEqual(request(['key','test-value']),'test-value')
        self.assertNotIn(b'test-value',key.read_bytes())
        self.assertEqual(request(['key','']),'')
if __name__=='__main__':
    suite=unittest.main(verbosity=2,exit=False)
    db.close();tmp.cleanup()
    sys.exit(not suite.result.wasSuccessful())
