from PyQt6.QtCore import Qt,QPointF,QTimer,QRectF
from PyQt6.QtGui import QImage,QPainter,QPainterPath,QColor,QPen,QFont
from PyQt6.QtQuick import QQuickPaintedItem
from PyQt6.QtCore import pyqtSlot,pyqtSignal
from PyQt6.QtGui import QPolygonF
from pathlib import Path
import struct
from engine import lib
import ctypes as ct,sys,json,math,time
from math import sin,cos,asinh,sinh,atan,atan2,tan,asin,sqrt,pi,radians,degrees
root=Path(__file__).resolve().parent
class Camera(ct.Structure):
    _fields_=[(k,ct.c_int) for k in ('w','h','sphere','light')]+[(k,ct.c_float) for k in ('a','b','scale','dpi')]
def clamp(x,lo,hi):return min(hi,max(lo,x))
def my(a):return .5-asinh(tan(radians(clamp(a,-85.05112878,85.05112878))))/(2*pi)
class QuickMap(QQuickPaintedItem):
    location=pyqtSignal(str)
    backend=pyqtSignal(str)
    def __init__(self,parent=None):
        super().__init__(parent)
        self.ready=False;self.device='';self.a=.76;self.b=.42;self.zoom=2
        self.sphere=False;self.drag=None;self.last=0;self.prev=None;self.frames=0
        self.state=dict(points=[],paths=[[]]*5,sel=-1,light=False)
        self.setAcceptedMouseButtons(Qt.MouseButton.LeftButton)
        self.setAcceptHoverEvents(True)
        self.satellite=[False,False]
        self.earth=QImage(str(root/'bmng.jpg')).convertToFormat(QImage.Format.Format_RGBA8888)
        if self.earth.width()!=5400 or self.earth.height()!=2700:
            raise ValueError('Invalid Blue Marble image')
        self.readBorders()
        self.tiles={}
        self.pathsRef=None
        self.owner=None;self.cpuImg=None
    def activate(self,software):
        if not software:
            try:self.init()
            except Exception as ex:
                self.device='CPU · '+str(ex)
        else:self.device='CPU'
        self.backend.emit(self.device)
        # Warm the low zoom levels before the first interactive frame.
        d=self.window().devicePixelRatio() if self.window() else 1
        for n in (512,1024,2048,4096):
            self.warm(n,self.owner.light,d)
        self.update()
    def init(self):
        self.lib=ct.CDLL(str(root/'build/quickmap.dll'))
        lib=self.lib
        lib.gpuInit.argtypes=[ct.c_void_p,ct.c_char_p,ct.c_int,ct.c_char_p,ct.c_int,ct.c_int]
        lib.gpuStatus.restype=ct.c_char_p
        lib.gpuFrame.argtypes=[ct.POINTER(Camera),ct.c_void_p,ct.c_void_p]
        atlas=(root/'cities.bin').read_bytes();code=(root/'map.spv').read_bytes()
        if len(atlas)!=22282240:raise ValueError('Atlas data size')
        atlas+=self.earth.constBits().asstring(self.earth.sizeInBytes())
        if not lib.gpuInit(None,atlas,len(atlas),code,len(code),1):
            raise RuntimeError(lib.gpuStatus().decode())
        self.ready=True
        self.device=lib.gpuStatus().decode()
    def stop(self):
        if self.ready:self.lib.gpuStop();self.ready=False
    def scale(self):
        return .425*min(self.width(),self.height())*self.zoom if self.sphere else 256*2**self.zoom
    def project(self,a,b):
        r=self.scale()
        if self.sphere:
            t,l=radians(a),radians(b)-self.a
            v=sin(t);h=cos(t);f=h*cos(l)
            return (self.width()/2+r*h*sin(l),self.height()/2-r*(v*cos(self.b)-f*sin(self.b)),v*sin(self.b)+f*cos(self.b)>=0)
        return (self.width()/2+r*((b/360+1-self.a)%1-.5),self.height()/2+r*(my(a)-self.b),True)
    def coord(self,x,y):
        r=self.scale();u=(x-self.width()/2)/r;v=(self.height()/2-y)/r
        if self.sphere:
            q=1-u*u-v*v
            if q<0:return None
            f=sqrt(q)
            return degrees(asin(clamp(v*cos(self.b)+f*sin(self.b),-1,1))),((degrees(self.a+atan2(u,f*cos(self.b)-v*sin(self.b)))+180)%360)-180
        return degrees(atan(sinh(pi*(1-2*clamp(self.b-v,0,1))))),(self.a+u)%1*360-180
    def readBorders(self):
        # Natural Earth polygon rings are geographic degrees, including island parts.
        data=(root/'countries.shp').read_bytes()
        pos=100
        from array import array
        edges=array("d")
        while pos<len(data):
            length=struct.unpack_from('>I',data,pos+4)[0]*2
            pos+=8
            parts,count=struct.unpack_from('<II',data,pos+36)
            starts=set(struct.unpack_from(f'<{parts}I',data,pos+44))
            off=pos+44+parts*4
            for i,(lon,lat) in enumerate(struct.iter_unpack('<dd',data[off:off+16*count])):
                x=lon/360+.5
                y=my(lat)
                if i not in starts and abs(x-last)<=.5:
                    edges.extend((last,prev,x,y))
                last,prev=x,y
            pos+=length
        lib.indexBorders.argtypes=[ct.c_void_p,ct.c_int]
        lib.indexBorders.restype=None
        lib.indexBorders(edges.buffer_info()[0],len(edges)//4)
        lib.renderBorders.argtypes=[ct.c_void_p,ct.c_int,ct.c_int]+[ct.c_double]*4+[ct.c_int]
        lib.renderBorders.restype=None
    @pyqtSlot(bool)
    def basemap(self,on):
        self.satellite[self.sphere]=on
        self.owner.prefs.setValue('satellite'+str(int(self.sphere)),on)
        self.update()
    def warm(self,n,light,d):
        key=(n,light,d)
        if key not in self.tiles:
            if self.tiles and next(iter(self.tiles))[1:]!=key[1:]:self.tiles.clear()
            tile=QImage(n,n,QImage.Format.Format_ARGB32_Premultiplied)
            tile.fill(0)
            lib.renderBorders(int(tile.bits()),n,n,.5,.5,n,d,int(light))
            self.tiles[key]=tile
        return key
    def drawLayers(self,img,d):
        flat=not self.sphere and not self.satellite[0]
        light=self.state['light']
        size=self.scale()*d
        img.fill(0)
        if flat and size>4900:
            lib.renderBorders(int(img.bits()),img.width(),img.height(),self.a,self.b,size,d,int(light))
        g=QPainter(img);g.scale(d,d);g.setRenderHint(QPainter.RenderHint.Antialiasing)
        if flat and size<=4900:
            n=2**clamp(round(math.log2(size)),9,12)
            key=self.warm(n,light,d)
            r=self.scale()
            left=self.width()/2-self.a*r
            top=self.height()/2-self.b*r
            g.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            for k in range(math.floor(-left/r),math.ceil((self.width()-left)/r)):
                g.drawImage(QRectF(left+k*r,top,r,r),self.tiles[key])
        if not self.sphere:
            r=self.scale()
            f=QFont('Segoe UI');f.setPixelSize(11);g.setFont(f)
            g.setPen(QColor('#628bac' if not self.state['light'] else '#295e7d'))
            step=clamp(2**math.ceil(math.log2(23040/r)),.001,32)
            if step>=16:step=30 if step>16 else 15
            if flat:
                g.setPen(QPen(QColor('#36558daf'),1))
                start=math.floor((self.a-.5-self.width()*.5/r)*360/step)
                for j in range(start,start+2+math.ceil(self.width()*360/(r*step))):
                    x=self.width()/2+(j*step/360+.5-self.a)*r
                    g.drawLine(QPointF(x,max(0,self.height()/2-self.b*r)),QPointF(x,min(self.height(),self.height()/2+(1-self.b)*r)))
                lo=math.ceil(self.coord(0,self.height())[0]/step)
                hi=math.floor(self.coord(0,0)[0]/step)
                for j in range(lo,min(lo+100,hi+1)):
                    y=self.height()/2+(my(j*step)-self.b)*r
                    g.drawLine(QPointF(0,y),QPointF(self.width(),y))
                g.setPen(QColor('#628bac' if not light else '#295e7d'))
            longitude=(self.a-.5)*360
            j=math.floor((longitude-self.width()*180/r)/step)
            for offset in range(2+math.ceil(self.width()*360/(r*step))):
                val=(j+offset)*step;x=self.width()/2+(val-longitude)*r/360
                if 0<=x<self.width()-30:g.drawText(QPointF(x+4,self.height()-8),f'{(val+180)%360-180:g}°')
            start=math.ceil(self.coord(0,self.height())[0]/step)
            end=math.floor(self.coord(0,0)[0]/step)
            for j in range(start,min(start+100,end+1)):
                y=self.height()/2+(my(j*step)-self.b)*r
                g.drawText(QPointF(5,y-3),f'{j*step:g}°')
        points=self.state['points'];paths=self.state['paths'];r=self.scale()
        if not self.sphere and self.pathsRef is not paths:
            self.pathsRef=paths
            self.planar=[]
            for pointsOnLine in paths:
                line=QPainterPath()
                for j,(lat,lon) in enumerate(pointsOnLine):
                    u=lon/360+.5
                    if j:u+=round(prev-u)
                    (line.lineTo if j else line.moveTo)(u,my(lat))
                    prev=u
                self.planar.append(line)
        for i in (4,0,2,3,1):
            if not paths[i]:continue
            pen=QPen(QColor(['#1ecba2','#ab97ff','#ffb653','#30caff','#fa718e'][i]))
            pen.setWidthF([5,2,2,3,4][i])
            if i in (1,2,4):pen.setDashPattern([[1,2],[1,3],[4,3],[],[3,2]][i])
            g.setPen(pen);path=QPainterPath();previous=None
            if not self.sphere:
                from PyQt6.QtGui import QTransform
                path=QTransform(r,0,0,r,self.width()/2-self.a*r,self.height()/2-self.b*r).map(self.planar[i])
            for a,b in (paths[i] if self.sphere else ()):
                x,y,show=self.project(a,b)
                if not show:previous=None;continue
                if previous is None:path.moveTo(x,y)
                else:
                    if not self.sphere:x+=round((previous-x)/r)*r
                    path.lineTo(x,y)
                previous=x
            if self.sphere:g.drawPath(path)
            else:
                rect=path.boundingRect()
                for j in range(math.ceil((-rect.right()-6)/r),math.floor((self.width()-rect.left()+6)/r)+1):
                    g.drawPath(path.translated(j*r,0))
        font=QFont('Segoe UI');font.setPixelSize(13);font.setBold(True);g.setFont(font)
        for i,(n,a,b) in enumerate(points):
            x,y,show=self.project(a,b)
            if not show or x<-100 or y<-30 or x>self.width()+10 or y>self.height()+30:continue
            color=QColor('#ffbd5b' if i==self.state['sel'] else '#4de1ff')
            g.setPen(QPen(QColor('#071c32'),2));g.setBrush(color);g.drawEllipse(QPointF(x,y),6,6)
            n=n[:25];tw=g.fontMetrics().horizontalAdvance(n)+10
            tx=clamp(x+8,1,self.width()-tw);ty=clamp(y-24,0,self.height()-20)
            g.fillRect(QRectF(tx,ty,tw,19),QColor('#db071c32'));g.setPen(color);g.drawText(QPointF(tx+5,ty+14),n)
        g.end()
    def paint(self,g):
        if self.width()<2 or self.height()<2:return
        d=self.window().devicePixelRatio() if self.window() else 1
        w,h=round(self.width()*d),round(self.height()*d)
        if not self.sphere and not self.satellite[0]:
            # Let the Qt scene graph composite directly without a GPU readback.
            if getattr(self,'outlineSize',None)!=(w,h):
                self.outlineSize=w,h
                self.outline=QImage(w,h,QImage.Format.Format_ARGB32_Premultiplied)
            self.drawLayers(self.outline,d)
            rect=QRectF(0,0,self.width(),self.height())
            g.fillRect(rect,QColor('#e7f2fa' if self.state['light'] else '#081628'))
            g.drawImage(rect,self.outline)
            self.frames+=1
            return
        if self.ready:
            if self.prev!=(w,h):
                self.overlay=QImage(w,h,QImage.Format.Format_ARGB32_Premultiplied)
                self.result=QImage(w,h,QImage.Format.Format_RGB32)
                self.prev=w,h
            self.drawLayers(self.overlay,d)
            cam=Camera(w,h,self.sphere,int(self.state['light'])+2*int(self.satellite[self.sphere]),self.a,self.b,self.scale()*d,d)
            ok=self.lib.gpuFrame(ct.byref(cam),int(self.overlay.constBits()),int(self.result.bits()))
            if ok==1:
                self.frames+=1;g.drawImage(QRectF(0,0,self.width(),self.height()),self.result);return
            self.stop();self.device='CPU';self.backend.emit(self.device)
        self.softwarePaint(g,w,h,d)
    def softwarePaint(self,g,w,h,d):
        if self.satellite[self.sphere]:
            width,height=round(self.width()),round(self.height())
            image=QImage(width,height,QImage.Format.Format_RGBA8888)
            lib.satelliteCPU(ct.c_void_p(int(self.earth.constBits())),ct.c_void_p(int(image.bits())),width,height,int(self.sphere),ct.c_double(self.a),ct.c_double(self.b),ct.c_double(self.scale()))
            g.drawImage(QRectF(0,0,self.width(),self.height()),image)
            layer=QImage(w,h,QImage.Format.Format_ARGB32_Premultiplied)
            self.drawLayers(layer,d)
            g.drawImage(QRectF(0,0,self.width(),self.height()),layer)
            self.frames+=1
            return
        if self.cpuImg is None:
            self.cpuImg=QImage(str(root/'cities.png'))
        g.fillRect(QRectF(0,0,self.width(),self.height()),QColor('#e7f2fa' if self.state['light'] else '#081628'))
        r=self.scale()
        if not self.sphere:
            u=self.width()/2-self.a*r;v=self.height()/2-self.b*r

            g.setPen(QColor('#5283a860'))
            for l in range(-75,76,15):
                y=self.project(l,0)[1];g.drawLine(QPointF(0,y),QPointF(self.width(),y))
            for l in range(-180,180,15):
                x=self.project(0,l)[0];g.drawLine(QPointF(x,0),QPointF(x,self.height()))
        else:
            g.setBrush(QColor('#103151'));g.setPen(QColor('#4895b4'))
            g.drawEllipse(QPointF(self.width()/2,self.height()/2),r,r)
            if not hasattr(self,'cloud'):
                tiny=self.cpuImg.scaled(512,512,Qt.AspectRatioMode.IgnoreAspectRatio,Qt.TransformationMode.SmoothTransformation)
                self.cloud=[(degrees(atan(sinh(pi*(1-2*(y+.5)/512)))),(x+.5)*360/512-180) for x in range(512) for y in range(512) if tiny.pixelColor(x,y).alpha()>40]
            dots=QPolygonF()
            for a,b in self.cloud:
                x,y,visible=self.project(a,b)
                if visible:dots.append(QPointF(x,y))
            g.setPen(QPen(QColor('#528fb1'),2));g.drawPoints(dots)
        layer=QImage(w,h,QImage.Format.Format_ARGB32_Premultiplied)
        self.drawLayers(layer,d);g.drawImage(QRectF(0,0,self.width(),self.height()),layer);self.frames+=1
    @pyqtSlot()
    def fit(self):
        a=[q for path in self.state['paths'] for q in path] or [q[1:] for q in self.state['points']]
        if not a:
            self.a,self.b,self.zoom=(radians(105),radians(20),1) if self.sphere else (.76,.42,2)
        elif self.sphere:
            x=y=z=0.
            for t,l in a:
                t,l=radians(t),radians(l)
                x+=cos(t)*cos(l);y+=cos(t)*sin(l);z+=sin(t)
            self.a=atan2(y,x);self.b=atan2(z,math.hypot(x,y));self.zoom=1
            r=max(1,self.scale());span=.03
            for q in a:
                u,v,ok=self.project(*q)
                if not ok:span=1;break
                span=max(span,math.hypot(u-self.width()/2,v-self.height()/2)/r)
            self.zoom=min(30,1/span)
        else:
            xs=sorted((l/360+.5)%1 for t,l in a);ys=[my(t) for t,l in a]
            gap,start=max((b-a,b) for a,b in zip(xs,xs[1:]+[xs[0]+1]))
            self.a=(start+(1-gap)/2)%1;self.b=(max(ys)+min(ys))/2
            r=min(max(80,self.width()-110)/max(.00001,1-gap),max(60,self.height()-95)/max(.00001,max(ys)-min(ys)))
            self.zoom=clamp(math.log2(r/256),0,12)
        self.update()
    @pyqtSlot(bool)
    def globe(self,on):
        self.sphere=on;self.fit()
    def info(self,e):
        q=self.coord(e.position().x(),e.position().y())
        if q:self.location.emit(f'{q[0]:.5f}°,  {q[1]:.5f}°')
        return q
    def hoverMoveEvent(self,e):self.info(e)
    def mousePressEvent(self,e):
        if not self.owner:return
        x,y=e.position().x(),e.position().y();i=-1
        for j,(_,a,b) in enumerate(self.state['points']):
            u,v,ok=self.project(a,b)
            if ok and math.hypot(u-x,v-y)<12:i=j;break
        self.drag=x,y,self.a,self.b,i;self.moved=False;e.accept()
    def mouseMoveEvent(self,e):
        if not self.drag:return
        q=self.info(e);x,y,a,b,i=self.drag
        dx=e.position().x()-x;dy=e.position().y()-y;r=self.scale()
        if not self.moved and math.hypot(dx,dy)<3:return
        if i>=0:
            if not q:return
            if not self.moved:self.owner.checkpoint()
            if time.monotonic()-self.last>.032:
                self.owner.move(i,q);self.last=time.monotonic()
        elif self.sphere:self.a=a-dx/r;self.b=clamp(b+dy/r,-pi/2,pi/2)
        else:self.a=(a-dx/r)%1;self.b=clamp(b-dy/r,0,1)
        self.moved=True;self.update()
    def mouseReleaseEvent(self,e):
        if not self.drag:return
        i=self.drag[-1];q=self.info(e);self.drag=None
        if self.moved:
            if i>=0 and q:self.owner.move(i,q)
        elif i>=0:self.owner.select(i)
        elif q:self.owner.add(['FIX',*q],False)
    def mouseUngrabEvent(self):self.drag=None
    @pyqtSlot(float)
    def step(self,d):self.magnify(d,self.width()/2,self.height()/2)
    def magnify(self,d,x,y):
        if self.sphere:self.zoom=clamp(self.zoom*1.35**d,.65,80)
        else:
            old=self.scale();self.zoom=clamp(self.zoom+d,0,18);k=1/old-1/self.scale()
            self.a=(self.a+(x-self.width()/2)*k)%1;self.b=clamp(self.b+(y-self.height()/2)*k,0,1)
        self.update()
    def wheelEvent(self,e):
        self.magnify(e.angleDelta().y()/120,e.position().x(),e.position().y());e.accept()

