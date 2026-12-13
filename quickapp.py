import os,sys,json,math,time
from pathlib import Path
os.environ['QSG_RENDER_LOOP']='basic'
os.environ['QT_QUICK_CONTROLS_STYLE']='Basic'
test='--smoke' in sys.argv
soft='--software' in sys.argv
if soft:os.environ['QT_QUICK_BACKEND']='software'
if test:
    import tempfile
    scratch=tempfile.TemporaryDirectory()
    os.environ['FRA_HOME']=scratch.name
    sys.stdout=sys.stderr=open('soft.log' if soft else 'quick.log','w',encoding='utf8',buffering=1)
from PyQt6.QtCore import *
from PyQt6.QtGui import QFont,QColor,QDesktopServices,QIcon
from PyQt6.QtWidgets import QApplication,QFileDialog
from PyQt6.QtQuick import QQuickView,QQuickWindow,QSGRendererInterface
from PyQt6.QtQml import qmlRegisterType
from quickmap import QuickMap
from data import request,root,home,validate,calc
def duration(m):
    if m is None or m<0:return '不可达'
    h,t=divmod(round(m),60);return f'{h}h {t:02d}m'
class Controller(QObject):
    changed=pyqtSignal()
    message=pyqtSignal(str)
    resetMode=pyqtSignal()
    def __init__(self):
        super().__init__()
        self.p=[];self.old=[];self.sel=-1;self.past=[];self.future=[];self.mode=0;self.map=None
        self.prefs=QSettings(str(home/'quick.ini'),QSettings.Format.IniFormat)
        self.maps=[self.prefs.value('satellite'+str(i),False,type=bool) for i in range(2)]
        self.light=self.prefs.value('light',False,type=bool)
        self.unit=self.prefs.value('unit','NM')
        self.f=json.loads(self.prefs.value('flight','[480,0,0,0,35000,15,20,20]'))
        self.layers=[True,False,False,True,True]
        self.results=[];self.refresh()
    @pyqtProperty('QVariantMap',notify=changed)
    def state(self):return self.values
    @pyqtSlot(str,result='QVariantList')
    def find(self,s):
        try:
            self.results=request(['search',s]) if s.strip() else []
            return [f'{i}  {code}  ·  {n}   {x:.2f}, {y:.2f}' for i,code,n,x,y in self.results]
        except Exception as ex:self.message.emit(str(ex));return []
    @pyqtSlot(result=str)
    def status(self):
        r=request(['status']);return f"48,092 座机场 · 239 个国家和地区\n全部场地 {r['count']:,} 条 · {r['message']}"
    def snapshot(self):return self.p,self.old,self.sel
    def checkpoint(self):
        self.past=(self.past+[self.snapshot()])[-100:];self.future=[]
    def change(self,p,old=None,i=-1,fit=False):
        validate(p);self.checkpoint();self.p=p;self.sel=i
        if old is not None:self.old=[list(q) for q in old] if len(old)>=2 else []
        self.refresh(fit)
    def move(self,i,q):
        if i>=len(self.p):return
        self.p=self.p[:i]+[['FIX',*q]]+self.p[i+1:];self.sel=i;self.refresh()
    def select(self,i):
        self.sel=i;self.refresh()
    def add(self,q,fit=True):
        a=self.p.copy();m=self.mode;i=len(a)
        if m in (3,4) and self.sel<0:self.message.emit('请先选中一个航点');return
        if m==1:i=0
        elif m==2:i=len(a)-1 if len(a)>1 else len(a)
        elif m==3:i=self.sel+1
        elif m==4:i=self.sel
        elif len(a)>1:i-=1
        a[i:i+int(m in (1,2,4))]=[q]
        if len(a)>1000:self.message.emit('航点上限为 1000');return
        self.change(a,a if len(a)==2 and len(self.old)<2 else None,i,fit)
        self.mode=0;self.resetMode.emit()
    def refresh(self,fit=False):
        p=self.p
        ready=len(p)>1
        stored=len(self.old)>1
        same=ready and stored and all(p[j][1:]==self.old[j][1:] for j in (0,-1))
        # Keep the reference for undo and JSON, but exclude unrelated routes everywhere.
        r=calc(p,self.old if same else [],self.f)
        self.r=r
        s,g,h,d,o=r['dist'];st,t,ot=r['times']
        has=same
        note=''
        if ready and stored and not same:
            note=f'原始航线 {self.old[0][0]} → {self.old[-1][0]} 的起终点与当前不一致，已暂停比较。可恢复原起终点或将当前设为原始航线。'
        values=[v for v in (st,t,ot if same else None) if v is not None]
        dist=lambda x:f'{x/(1852 if self.unit=="NM" else 1000):,.1f}'
        legs=[];tips=[]
        for i,(name,x,y) in enumerate(p):
            m,a,b,dt,save,off=r['rows'][i] if ready else [0]*6
            mid=0<i<len(p)-1
            legs.append([name,f'{x:.5f}',f'{y:.5f}',dist(m) if i else '—',f'{a%360:.1f}° → {b%360:.1f}°' if m else '—',duration(dt) if i else '—',dist(off) if mid else '—',dist(save) if mid else '—'])
            if mid and save>max(1852,s*.001):
                tips.append([save,i,f'{name} 偏离直达线 {dist(off)} {self.unit}。{p[i-1][0]} 直飞 {p[i+1][0]} 可省 {dist(save)} {self.unit}。'])
        stats=[['理论最短',dist(s)],['原始航程',dist(o) if has else '—'],['额外航程','+'+dist(max(0,d-s))],['增加比例',f'{(d/s-1)*100:.1f}%' if s else '—'],['预计总时间',duration(t)],['直达用时',duration(st)],['候选最短',duration(min(values) if values else None)],['原始用时',duration(ot) if has else '—'],['航程变化',(('−' if d<o else '+')+dist(abs(d-o)) if abs(d-o)>.001 else '0.0') if same else '—'],['时间变化',f'{t-ot:+.1f} min' if has and ot!=None and t!=None else '—']]
        self.values=dict(baselineNote=note,maps=self.maps,names=[i[0] for i in p],sel=self.sel,unit=self.unit,light=self.light,flight=self.f,layers=self.layers,legs=legs,ready=ready,total=dist(d) if ready else '—',stats=stats if ready else [],tips=sorted(tips,reverse=True)[:5],undo=bool(self.past),redo=bool(self.future),lengths=[dist(x) if (has if i==4 else ready) else '—' for i,x in enumerate(r['dist'])],model='固定地速优先' if self.f[1] else '手动均匀风' if self.f[2] else '无风模型')
        if self.map:
            self.map.state=dict(light=self.light,points=p,sel=self.sel,paths=[path if on else [] for path,on in zip(r['paths'],self.layers)])
            if fit:self.map.fit()
            self.map.update()
        self.changed.emit()
    @pyqtSlot(str,str)
    def act(self,op,s):
        try:
            if op=='mode':self.mode=int(s);return
            if op=='add':
                a=request(['parse',s])
                if len(a)!=1:raise ValueError('请用下方文本框批量载入')
                self.add(a[0]);return
            if op=='pick':
                i,c,n,x,y=self.results[int(s)];self.add([i,x,y]);return
            if op=='parse':
                a=request(['parse',s])
                if a:self.change(a,a,fit=True)
                return
            if op in ('undo','redo'):
                a,b=(self.past,self.future) if op=='undo' else (self.future,self.past)
                if not a:return
                b.append(self.snapshot());self.p,self.old,self.sel=a.pop()
            elif op=='clear':self.change([],[]);return
            elif op=='base':self.change(self.p,self.p,self.sel);return
            elif op=='select':self.select(int(s));return
            elif op in ('del','up','down'):
                i=int(s);a=self.p.copy()
                if op=='del':a.pop(i);j=-1
                else:
                    j=i+(-1 if op=='up' else 1)
                    if not 0<=j<len(a):return
                    a[j],a[i]=a[i],a[j]
                self.change(a,i=j);return
            elif op=='theme':
                self.light=not self.light;self.prefs.setValue('light',self.light)
            elif op=='unit':
                self.unit='km' if self.unit=='NM' else 'NM';self.prefs.setValue('unit',self.unit)
            elif op=='layer':self.layers[int(s)]=not self.layers[int(s)]
            elif op=='flight':
                i,v=s.split(',');f=self.f.copy();f[int(i)]=float(v)
                calc([],[],f);self.f=f;self.prefs.setValue('flight',json.dumps(f))
            elif op in ('open','save','db'):
                if op=='save':
                    if not self.p:raise ValueError('请先添加航点')
                    file,flt=QFileDialog.getSaveFileName(None,'保存航线','route','JSON (*.json);;CSV (*.csv);;GPX (*.gpx);;KML (*.kml);;Text (*.txt)')
                    if file:
                        path=Path(file)
                        if not path.suffix:path=path.with_suffix('.'+flt.split('*.')[1][:-1])
                        request(['save',self.p,self.old],path);self.message.emit('已保存 '+path.name)
                else:
                    file=QFileDialog.getOpenFileName(None,'导入文件','','CSV (*.csv)' if op=='db' else '航线 (*.json *.csv *.gpx *.kml *.txt)')[0]
                    if file:
                        a=request([op],Path(file))
                        if op=='db':self.message.emit(f'写入 {a} 条')
                        else:self.change(*a,fit=True)
                return
            elif op=='refresh':request(['refresh']);return
            elif op=='key':request(['key',s]);self.message.emit('已保存密钥' if s else '密钥已移除');return
            elif op=='google':
                from online_map import show
                show(self.p,self.r,self.layers,request(['key']));return
            self.refresh()
        except Exception as ex:self.message.emit(str(ex))
app=QApplication(sys.argv)
app.setApplicationName('Flight Route Analyzer')
app.setWindowIcon(QIcon(str(root/'flight.ico')))
app.setFont(QFont('Microsoft YaHei UI',10))
if not soft:QQuickWindow.setGraphicsApi(QSGRendererInterface.GraphicsApi.VulkanRhi)
qmlRegisterType(QuickMap,'Flight',1,0,'FlightMap')
ctl=Controller()
view=QQuickView()
view.setColor(QColor('#10273d'))
view.setTitle('Flight Route Analyzer   /   0.6.2')
view.setResizeMode(QQuickView.ResizeMode.SizeRootObjectToView)
view.setMinimumSize(QSize(920,560))
view.rootContext().setContextProperty('bridge',ctl)
view.setSource(QUrl.fromLocalFile(str(root/'Main.qml')))
if view.status()!=QQuickView.Status.Ready:raise SystemExit(2)
item=view.rootObject()
chart=item.findChild(QuickMap,'chart')
ctl.map=chart;chart.owner=ctl;chart.satellite=ctl.maps
chart.activate(soft);ctl.refresh()
app.aboutToQuit.connect(chart.stop)
if test:
    if '--perf' in sys.argv:from perf6 import run
    else:from quicktest import run
    view.resize(1920,1080) if "--hd" in sys.argv else view.resize(1380,850);view.show()
    QTimer.singleShot(1100,lambda:run(app,view,item,chart,ctl,soft))
else:view.showMaximized()
code=app.exec()
if test:
    from data import db
    db.close();scratch.cleanup()
sys.exit(code)

