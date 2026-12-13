import tempfile,os
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
 os.environ['FRA_HOME']=d
 from data import search,db
 from collections import Counter
 stats=Counter()
 for ident,icao,iata,x,y,kind in db.execute("select id,icao,iata,x,y,kind from world.air where kind like '%airport'"):
    rows=search(ident)
    if not any(r[0] in (ident,icao) and abs(r[3]-x)<1e-6 and abs(r[4]-y)<1e-6 for r in rows):
        print('miss',ident,icao,iata,rows[:1])
    else:stats[kind]+=1
 print(stats,sum(stats.values()))
 assert sum(stats.values())==48092
 db.close()
