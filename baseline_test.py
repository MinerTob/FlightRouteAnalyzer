def baseline_test(ctl):
    from data import save,load,home
    ctl.act('parse','WSSS DCT ZGNN')
    original=ctl.p.copy()
    assert ctl.old==original and len(original)==2
    ctl.act('add','VHHH')
    assert ctl.old==original and ctl.r['dist'][3]>ctl.r['dist'][4]
    ctl.act('base','')
    ref=ctl.p.copy()
    ctl.act('del','1')
    assert ctl.old==ref and ctl.r['dist'][3]<ctl.r['dist'][4]
    ctl.act('mode','2')
    ctl.act('add','ZSAM')
    assert ctl.old==ref
    print('Endpoint change:',ctl.values['stats'],flush=True)
    assert ctl.values['stats'][-1][1]=='—' and not ctl.map.state['paths'][4]
    ctl.act('undo','')
    assert ctl.old==ref and ctl.map.state['paths'][4]
    assert ctl.values['stats'][-1][1].startswith('-')
    ctl.act('redo','')
    assert not ctl.map.state['paths'][4]
    ctl.act('base','')
    assert ctl.old==ctl.p and ctl.map.state['paths'][4]
    ctl.act('undo','')
    assert ctl.old==ref
    f=home/'compare.json'
    save(f,ctl.p,ctl.old)
    assert load(f)==[ctl.p,ref]
    ctl.act('clear','')
    ctl.act('mode','1')
    ctl.act('add','WSSS')
    ctl.act('mode','2')
    ctl.act('add','ZGNN')
    assert ctl.p==ctl.old==original
    print('BASELINE PASS',flush=True)
