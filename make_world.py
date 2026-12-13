import sqlite3,sys
from catalog import *
data=s.encode()
assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()=='981f0b23a500b050dfb10762c9bc12f41beedf17'
con=sqlite3.connect('world.sqlite')
with con:
 con.execute('drop table if exists air')
 con.execute('create table air(id text primary key,icao text,iata text,name text,x real,y real,kind text,region text,city text)')
 for r in rows:
    if r['type']=='closed' or r['ident']=='ZZ-0004':continue
    x,y=float(r['latitude_deg']),float(r['longitude_deg'])
    assert -90<=x<=90 and -180<=y<=180
    con.execute('insert into air values(?,?,?,?,?,?,?,?,?)',(r['ident'],r['icao_code'],r['iata_code'],r['name'],x,y,r['type'],r['iso_country'],r['municipality']))
 con.execute('create index icao on air(icao)')
 con.execute('create index iata on air(iata)')
for r in rows:
 if r['type'].endswith('_airport'):
    assert con.execute('select x,y from air where id=?',(r['ident'],)).fetchone()==(float(r['latitude_deg']),float(r['longitude_deg']))
print(con.execute("select count(*),count(distinct region) from air where kind like '%airport'").fetchone())
print(con.execute("select count(*) from air").fetchone())
con.close()
