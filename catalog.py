import csv,hashlib,io,collections,json,gzip
from pathlib import Path
s=''.join(p.read_text(encoding='utf-8-sig') for p in sorted(Path('import').glob('part*.csv')))
for nl in ['\n','\r\n']:
 for end in ['',nl]:
    raw=(s.rstrip().replace('\n',nl)+end).encode()
    sha=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
    print(len(raw),sha)
rows=list(csv.DictReader(io.StringIO(s)))
print(len(rows),len(set(r['id'] for r in rows)),len(set(r['ident'] for r in rows)))
print(collections.Counter(r['type'] for r in rows))
print([r['ident'] for r in rows if not (r['latitude_deg'] and r['longitude_deg'])][:10])
print(len(set(r['iso_country'] for r in rows if r['type'].endswith('_airport'))))
print([r['ident'] for r in rows if r['iso_country']=='ZZ'][:10])

