import ctypes as c, math, sys, os
from pathlib import Path
from functools import lru_cache
from geographiclib.geodesic import Geodesic
root=Path(__file__).resolve().parent
D=c.c_double
class Point(c.Structure):
    _fields_=[('lat',D),('lon',D)]
G=Geodesic.WGS84
inverse=lru_cache(2048)(G.Inverse)
line=lru_cache(512)(G.Line)
@c.CFUNCTYPE(None,c.c_int,D,D,D,D,c.POINTER(D))
def solve(mode,x,y,a,b,out):
    if mode:
        r=line(x,y,a).Position(b)
        out[0],out[1]=r['lat2'],r['lon2']
    else:
        r=inverse(x,y,a,b)
        out[0],out[1],out[2]=r['s12'],r['azi1'],r['azi2']
lib=c.CDLL(str(os.environ.get('FRA_DLL',root/'build/route.dll')))
lib.init(solve)
lib.merc.restype=lib.path.restype=D
lib.merc.argtypes=[D]
lib.path.argtypes=[Point,Point,c.c_int,c.c_int,c.POINTER(Point)]
lib.analyze.argtypes=[c.POINTER(Point),c.c_int,D,D,D,D,D,c.POINTER(D)]
lib.analyze.restype=None
def validate(p):
    if not isinstance(p,list) or len(p)>1000: raise ValueError('每条航线最多 1000 点')
    for name,x,y in p:
        if not isinstance(name,str) or not (-90<=x<=90 and -180<=y<=180):raise ValueError('坐标范围错误')
    return p
@lru_cache(256)
def curve(x,y,a,b,k=0):
    n=max(2,min(480,int(inverse(x,y,a,b)['s12']/60000)+2))
    z=(Point*(n+1))()
    d=lib.path(Point(x,y),Point(a,b),k,n,z)
    return d,[(i.lat,i.lon) for i in z]
@lru_cache(16)
def details(p,f):
    if len(p)<2:return [],0,0,[]
    n=len(p)
    v=(Point*n)(*(Point(x,y) for _,x,y in p))
    o=(D*(6*n))()
    lib.analyze(v,n,*f[:5],o)
    rows=[o[i:i+6] for i in range(0,len(o),6)]
    mins=None if any(r[3]<0 for r in rows) else sum(r[3] for r in rows)+sum(f[5:])
    path=[]
    for x,y in zip(p,p[1:]):path.extend(curve(*x[1:],*y[1:])[1])
    return rows,sum(o[::6]),mins,path
def calc(p,old,f):
    lib.init(solve)
    if len(f)!=8 or not 0<f[0]<=5000 or not all(0<=v<=100000 for v in f):raise ValueError('飞行参数无效')
    f=tuple(f)
    p,old=[tuple(map(tuple,validate(x))) for x in (p,old)]
    r,d,t,s=details(p,f)
    _,od,ot,os=details(old,f)
    if len(p)<2:return dict(paths=[[],[],[],[],os],rows=[],dist=[0,0,0,0,od],times=[0,0,ot])
    _,sd,st,ss=details((p[0],p[-1]),f)
    g,h=[curve(*p[0][1:],*p[-1][1:],k) for k in (1,2)]
    return dict(paths=[ss,g[1],h[1],s,os],rows=r,dist=[sd,g[0],h[0],d,od],times=[st,t,ot])
