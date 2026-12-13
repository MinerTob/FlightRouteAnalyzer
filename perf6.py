from PyQt6.QtCore import QTimer
import time,statistics,math,sys
def run(app,view,item,chart,ctl,soft):
    ctl.act('parse','MPTO DCT ZSAM')
    print(chart.device,chart.width(),chart.height(),"window",view.width(),view.height(),"DPR",view.devicePixelRatio(),flush=True)
    count=24 if '--short' in sys.argv else 180
    samples=[];phase=0
    def tick():
        nonlocal phase
        now=time.perf_counter()
        if samples and samples[-1][1]==chart.frames:return
        samples.append((now,chart.frames))
        i=len(samples)
        if i>count+5:
            ms=[1000*(b[0]-a[0]) for a,b in zip(samples[4:],samples[5:])]
            print(['pan','zoom','detail'][phase],len(ms),round(1000/statistics.mean(ms),2),'fps median/p95 ms',round(statistics.median(ms),2),round(sorted(ms)[int(.95*len(ms))],2),"max",round(max(ms),2),flush=True)
            samples.clear();phase+=1
            if phase==3:
                view.frameSwapped.disconnect(tick);QTimer.singleShot(0,app.quit);return
        chart.a=(.94+i*.002)%1;chart.b=.38+.04*math.sin(i*.065)
        chart.zoom=[2.5,3.5-1.5*math.cos(i*.072),7.25][phase]
        QTimer.singleShot(0,chart.update)
    view.frameSwapped.connect(tick);chart.update()
