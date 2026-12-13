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
        from baseline_test import baseline_test
        baseline_test(ctl)
        click('demo');assert len(ctl.p)==2
        prefix='cpu' if soft else 'vk'
        view.grabWindow().save(prefix+'Borders.png')
        def switch():
            before=(chart.a,chart.b,chart.zoom,ctl.p.copy(),ctl.sel,ctl.r['dist'])
            click('baseMap')
            assert before==(chart.a,chart.b,chart.zoom,ctl.p,ctl.sel,ctl.r['dist'])
        switch()
        assert chart.satellite==[True,False]
        view.grabWindow().save(prefix+'Flat.png')
        click('globe');assert chart.sphere
        view.grabWindow().save(prefix+'Blue.png')
        switch()
        assert chart.satellite==[True,True]
        view.grabWindow().save(prefix+'Sphere.png')
        click('globe');switch()
        assert chart.satellite==[False,True]
        click('globe');switch()
        assert chart.satellite==[False,False]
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
