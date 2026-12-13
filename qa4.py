from PyQt6.QtCore import *
from PyQt6.QtTest import QTest
from PyQt6.QtQuick import QQuickItem
import sys,traceback
def run(app,view,item,chart,ctl,soft):
    try:
        print(view.rendererInterface().graphicsApi(),chart.device,chart.frames)
        def click(name):
            b=item.findChild(QQuickItem,name)
            assert b is not None,name
            xy=b.mapToScene(QPointF(b.width()/2,b.height()/2)).toPoint()
            QTest.mouseClick(view,Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,xy);QTest.qWait(380)
            print(name,xy,flush=True)
        click('search')
        for k in (Qt.Key.Key_S,Qt.Key.Key_I,Qt.Key.Key_N):QTest.keyClick(view,k)
        QTest.qWait(350)
        assert ctl.results[0][0]=='WSSS'
        QTest.keyClick(view,Qt.Key.Key_Return);QTest.qWait(200)
        assert ctl.p[0][0]=='WSSS'
        click('demo');assert len(ctl.p)==2
        pos=chart.mapToScene(QPointF(chart.width()/2,chart.height()/2)).toPoint()
        QTest.mouseClick(view,Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,pos)
        QTest.qWait(180)
        assert len(ctl.p)==3
        old=ctl.p[1]
        QTest.mousePress(view,Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,pos)
        QTest.mouseMove(view,pos+QPoint(35,30),60)
        QTest.mouseRelease(view,Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,pos+QPoint(35,30))
        QTest.qWait(250)
        assert ctl.p[1]!=old
        QTest.keyClick(view,Qt.Key.Key_Z,Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(200);assert ctl.p[1]==old
        QTest.keyClick(view,Qt.Key.Key_Z,Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(200);assert len(ctl.p)==2
        click('globe');assert chart.sphere
        view.grabWindow().save('soft.png' if soft else 'quick.png')
        click('theme');assert ctl.light
        click('settings')
        view.grabWindow().save('settings.png')
        click('closeSettings')
        click('unit');assert ctl.unit=='km'
        print('PASS',chart.frames)
    except Exception:
        traceback.print_exc();app.exit(1);return
    app.quit()
