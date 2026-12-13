from engine import *
import sqlite3,json,csv,io,re,win32crypt
import xml.etree.ElementTree as ET
home=Path(os.environ.get('FRA_HOME',Path(os.environ['LOCALAPPDATA'])/'FlightRouteAnalyzer'))
home.mkdir(exist_ok=True)
key=home/'maps.dpapi'
db=sqlite3.connect(home/'nav.sqlite')
db.execute('create table if not exists nav(id text,iata text,name text,x real,y real,unique(id,x,y))')
seed="""WSSS,SIN,Singapore Changi 新加坡樟宜,1.350190,103.994003
ZGNN,NNG,Nanning Wuxu 南宁吴圩,22.598071,108.181922
RJTT,HND,Tokyo Haneda 东京羽田,35.549678,139.786958
VHHH,HKG,Hong Kong 香港,22.311840,113.914862
ZSAM,XMN,Xiamen Gaoqi 厦门高崎,24.543889,118.127454
MPTO,PTY,Panama Tocumen 巴拿马,9.071360,-79.383499
PU,,Papa Uniform VOR-DME,1.423330,103.932999"""
with db:db.executemany('insert or ignore into nav values(?,?,?,?,?)',csv.reader(seed.splitlines()))
import threading,urllib.request
with db:
    db.execute("create index if not exists by_iata on nav(iata)")
    for row in json.loads((root/'airports.json').read_text(encoding='utf-8-sig')):
        db.execute("insert into nav select ?,?,?,?,? where not exists(select 1 from nav where id=? and iata=?)",(*row,*row[:2]))
    db.execute("update nav set name='Nanyang Jiangying Airport 南阳姜营' where id='ZHNY' and name='Nanyang Jiangying Airport 衡阳南岳'")
db.execute('attach database ? as world',(str(root/'world.sqlite'),))
def search(s):
    s=s.strip().upper()
    if not s:return []
    def combine(local,global_rows):
        out=list(local)
        for ident,icao,iata,name,x,y in global_rows:
            if any((i in (icao,ident) and c==iata) or (abs(a-x)<1e-6 and abs(b-y)<1e-6) for i,c,n,a,b in out):continue
            out.append((s if s in (icao,ident) else (icao or ident),iata,name,x,y))
        return out[:30]
    fields='select id,icao,iata,name,x,y from world.air '
    exact=combine(db.execute('select * from nav where id=? or iata=? limit 30',(s,s)),db.execute(fields+'where id=? or icao=? or iata=? limit 30',(s,s,s)))
    if exact:return exact
    return combine(db.execute("select * from nav where id like ? or iata like ? or instr(upper(name),?)>0 limit 30",(s+'%',s+'%',s)),db.execute(fields+"where id like ? or icao like ? or iata like ? or instr(upper(name),?)>0 or instr(upper(city),?)>0 order by case kind when 'large_airport' then 0 when 'medium_airport' then 1 else 2 end limit 30",(s+'%',s+'%',s+'%',s,s)))
state=dict(running=False,message='无需 Google Maps')
def sync_airports():
    try:
        with urllib.request.urlopen('https://davidmegginson.github.io/ourairports-data/airports.csv',timeout=30) as response:
            content=response.read(64000001)
        if len(content)>64000000:raise ValueError('文件过大')
        rows=[]
        for r in csv.DictReader(io.StringIO(content.decode('utf-8-sig'))):
            if r['type'] not in ('large_airport','medium_airport','small_airport'):continue
            ident=r.get('icao_code') or r['ident']
            x,y=float(r['latitude_deg']),float(r['longitude_deg'])
            validate([[ident,x,y]])
            rows.append((ident,r['iata_code'],r['name'],x,y))
        if len(rows)<1000:raise ValueError('数据不完整')
        con=sqlite3.connect(home/'nav.sqlite')
        try:
            with con:
                con.executemany("insert into nav select ?,?,?,?,? where not exists(select 1 from nav where id=? and iata=?)",((*row,*row[:2]) for row in rows))
            state['message']=f'新增 {con.total_changes} 座机场，已有同码记录已保留'
        finally:con.close()
    except Exception as e:
        state['message']='更新失败，保留本地库。请检查网络或手动导入。'+str(e)[:100]
    finally:state['running']=False
def resolve(s):
    result=[]
    for token in re.split(r'[;\s]+',re.sub(r'\s*,\s*',',',s.strip())):
        if token.upper()=='DCT':continue
        if ',' in token:
            x,y=map(float,token.split(','))
            result.append(['FIX',x,y])
        else:
            rows=[r for r in search(token) if token.upper() in r[:2]]
            if len(rows)!=1:raise ValueError('未知或重名，请搜索选择 '+token)
            i,_,_,x,y=rows[0];result.append([i,x,y])
    return validate(result)
def load(file):
    fmt=file.suffix.lower()
    s=file.read_text(encoding='utf-8-sig')
    if fmt=='.json':
        a=json.loads(s)
        return [validate(a['points']),validate(a.get('original',a['points']))]
    if fmt=='.csv':
        rows=list(csv.reader(io.StringIO(s)))
        if rows and rows[0][0].lower() in ('name','id','ident'):rows.pop(0)
        p=[[n,float(x),float(y)] for n,x,y in rows]
    elif fmt=='.gpx':
        z=ET.fromstring(s)
        nodes=z.findall('.//{*}rtept') or z.findall('.//{*}trkpt') or z.findall('.//{*}wpt')
        p=[[a.findtext('{*}name','FIX'),float(a.get('lat')),float(a.get('lon'))] for a in nodes]
    elif fmt=='.kml':
        z=ET.fromstring(s)
        nodes=z.findall('.//{*}LineString/{*}coordinates') or z.findall('.//{*}Point/{*}coordinates')
        p=[['FIX',float(c[1]),float(c[0])] for a in nodes for t in a.text.split() for c in [t.split(',')]]
    else:p=resolve(s)
    if not p:raise ValueError('没有航点')
    return [validate(p),p]
def save(file,p,old):
    validate(p);validate(old)
    fmt=file.suffix.lower()
    if fmt=='.json':s=json.dumps(dict(points=p,original=old),ensure_ascii=False,indent=2)
    elif fmt=='.csv':
        b=io.StringIO();w=csv.writer(b);w.writerow(['name','lat','lon']);w.writerows(p);s=b.getvalue()
    elif fmt=='.gpx':
        z=ET.Element('gpx',version='1.1',creator='FRA',xmlns='http://www.topografix.com/GPX/1/1')
        r=ET.SubElement(z,'rte')
        for n,x,y in p:ET.SubElement(ET.SubElement(r,'rtept',lat=str(x),lon=str(y)),'name').text=n
        s=ET.tostring(z,encoding='unicode')
    elif fmt=='.kml':
        z=ET.Element('kml',xmlns='http://www.opengis.net/kml/2.2')
        ET.SubElement(ET.SubElement(ET.SubElement(z,'Placemark'),'LineString'),'coordinates').text=' '.join(f'{y},{x},0' for n,x,y in p)
        s=ET.tostring(z,encoding='unicode')
    elif fmt=='.txt':s=' DCT '.join(f'{x},{y}' for _,x,y in p)
    else:raise ValueError('请选择文件格式')
    file.write_bytes(s.encode())
def request(a,file=None):
    op,*args=a
    if op=='refresh' and not state['running']:
        state.update(running=True,message='正在下载 OurAirports…')
        threading.Thread(target=sync_airports,daemon=True).start()
    if op in ('refresh','status'):return dict(state,count=db.execute('select count(*) from world.air').fetchone()[0])
    if op=='calc':return calc(*args)
    if op=='search':return search(*args)
    if op=='parse':return resolve(*args)
    if op=='open':return load(file)
    if op=='save':save(file,*args);return True
    if op=='db':
        with db,file.open(encoding='utf-8-sig') as h:
            before=db.total_changes
            for r in csv.DictReader(h):
                x,y=float(r['latitude_deg']),float(r['longitude_deg'])
                validate([[r['ident'],x,y]])
                db.execute('insert or replace into nav values(?,?,?,?,?)',(r.get('icao_code') or r['ident'],r.get('iata_code',''),r['name'],x,y))
            return db.total_changes-before
    if op=='key':
        if args:
            if args[0]:key.write_bytes(win32crypt.CryptProtectData(args[0].encode(),None,None,None,None,0))
            else:key.unlink(missing_ok=True)
        return win32crypt.CryptUnprotectData(key.read_bytes(),None,None,None,0)[1].decode() if key.exists() else ''
def reply(s,dialog):
    try:
        a=json.loads(s);f=None
        if a[0] in ('db','open','save'):
            path=dialog(a[0])
            if not path:return '{}'
            f=Path(path)
        return json.dumps({'v':request(a,f)},allow_nan=False)
    except Exception as e:return json.dumps({'error':str(e)})
if __name__=='__main__':
    for s in sys.stdin:
        a,path=json.loads(s)
        print(reply(a,lambda _:path),flush=True)
