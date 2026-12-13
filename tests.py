import os,sys,unittest
if len(sys.argv)>1:os.environ['FRA_DLL']=sys.argv.pop()
from engine import *
f=[450,0,0,0,0,0,0,0]
class Navigation(unittest.TestCase):
    def test_published(self):
        from geographiclib.test.test_geodesic import GeodesicTest
        for x,y,a,u,v,b,d,*_ in GeodesicTest.testcases:
            r=calc([['A',x,(y+180)%360-180],['B',u,(v+180)%360-180]],[],f)['rows'][1]
            self.assertAlmostEqual(r[0],d,4)
            self.assertAlmostEqual(r[1],a,8)
            self.assertAlmostEqual(r[2],b,8)
    def test_analytic(self):
        self.assertAlmostEqual(curve(0,-20,0,85)[0],6378137*math.radians(105),6)
    def test_equator(self):self.assertAlmostEqual(curve(0,0,0,1)[0],111319.490793,3)
    def test_date(self):self.assertAlmostEqual(curve(0,179,0,-179)[0],222638.981586,3)
    def test_high(self):self.assertAlmostEqual(curve(80,0,80,90)[0],1575399.990904,3)
    def test_pole(self):self.assertAlmostEqual(curve(89,0,89,180)[0],223387.729828,3)
    def test_zero(self):self.assertEqual(curve(2,2,2,2)[0],0)
    def test_opposite(self):self.assertAlmostEqual(curve(0,0,.001,179.999)[0],20003820.792197,3)
    def test_sum(self):
        p=[['',0,i] for i in range(3)]
        self.assertAlmostEqual(calc(p,p,f)['dist'][3],222638.981586,3)
    def test_edit(self):
        p=[['',0,0],['',0,2]]
        r=calc([p[0],['',1,1],p[1]],p,f)
        self.assertGreater(r['dist'][3],r['dist'][4])
        self.assertAlmostEqual(r['rows'][1][5],110574.389,2)
        self.assertAlmostEqual(r['rows'][1][4],r['dist'][3]-r['dist'][4])
    def test_clip(self):
        for a,b in [(90,0),(-90,1),(0,.5)]:self.assertAlmostEqual(lib.merc(a),b)
    def test_models(self):
        self.assertAlmostEqual(curve(0,0,0,1,1)[0],111195.080234,3)
        self.assertGreater(curve(0,0,0,1)[0],curve(0,0,0,1,1)[0])
    def test_cached(self):
        p=[['',0,0],['',2,1],['',1,2],['',0,4]]
        start=calc(p,[],f)['rows'][1][5]
        p[2][1]=3
        self.assertEqual(calc(p,[],f)['rows'][1][5],start)
        p[3][1]=4
        self.assertNotEqual(calc(p,[],f)['rows'][1][5],start)
    def test_wind(self):
        p=[['',0,0],['',0,1]]
        self.assertAlmostEqual(calc(p,[],[450,0,50,90,0,0,0,0])['times'][1],111319.490793/1852/400*60)
if __name__=='__main__':unittest.main(verbosity=2)

