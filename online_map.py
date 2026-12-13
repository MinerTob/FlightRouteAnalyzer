# Optional one-use browser preview, kept outside the desktop scene.
import json,secrets,threading,webbrowser
from http.server import BaseHTTPRequestHandler,HTTPServer
def show(points,result,layers,key):
    if not key:raise ValueError('请在设置中配置 Google Maps 密钥')
    path='/'+secrets.token_urlsafe(24)
    raw=json.dumps([points,result['paths'],layers,key]).replace('<','\\u003c')
    page=('''<!doctype html><meta charset=utf-8><title>Flight Route Analyzer</title>
<style>body,#map{margin:0;height:100vh}</style><div id=map></div>
<script>
const [points,paths,visible,key]='''+raw+'''
function init(){
 let map=new google.maps.Map(document.querySelector('#map'),{center:{lat:20,lng:110},zoom:3})
 let bounds=new google.maps.LatLngBounds()
 for(let [label,lat,lng] of points){
   let position={lat,lng};new google.maps.Marker({position,map,title:label});bounds.extend(position)
 }
 paths.forEach((path,i)=>{if(visible[i])new google.maps.Polyline({map,path:path.map(([lat,lng])=>{bounds.extend({lat,lng});return {lat,lng}}),strokeColor:['#1ecba2','#ab97ff','#ffb653','#30caff','#fa718e'][i]})})
 if(!bounds.isEmpty())map.fitBounds(bounds)
}
let tag=document.createElement('script');tag.src='https://maps.googleapis.com/maps/api/js?callback=init&key='+encodeURIComponent(key);document.head.appendChild(tag)
</script>''').encode()
    class Preview(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path!=path:self.send_error(404);return
            self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Cache-Control','no-store');self.send_header('Referrer-Policy','no-referrer')
            self.end_headers();self.wfile.write(page)
    server=HTTPServer(('127.0.0.1',0),Preview);server.timeout=50
    def serve():
        with server:server.handle_request()
    threading.Thread(target=serve,daemon=True).start()
    webbrowser.open('http://127.0.0.1:'+str(server.server_port)+path)
