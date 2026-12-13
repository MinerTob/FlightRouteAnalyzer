import importlib.util as u,pathlib,csv,math
from PIL import Image,ImageDraw
p=pathlib.Path(u.find_spec('reverse_geocoder').origin).parent
im=Image.new('RGBA',(4096,4096))
d=ImageDraw.Draw(im)
with open(p/'rg_cities1000.csv',encoding='utf8') as h:
    for r in csv.DictReader(h):
        x=(float(r['lon'])+180)/360*4096
        y=(1-math.asinh(math.tan(math.radians(float(r['lat']))))/math.pi)*2048
        d.ellipse((x-2,y-2,x+2,y+2),fill='#4389aa')
im.save('cities.png')
