"""Menjalankan versi web Interstellia di WebKitGTK (tanpa layar, lewat Xvfb) untuk mengekspor data peta.
Pakai: xvfb-run -a /usr/bin/python3.12 peramban.py <halaman> <port> [query]
Kendali: POST /eval (badan = JS, hasil = JSON), POST /save?name=x (dari halaman, simpan biner ke out/)"""
import gi, sys, os, json, threading, pathlib, urllib.parse
gi.require_version('Gtk','3.0'); gi.require_version('WebKit2','4.1')
from gi.repository import Gtk, WebKit2, GLib
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
REPO='/home/claude/interstellia'; THREE='/home/claude/three/package/build'; OUT=pathlib.Path('/home/claude/web/out')
page, port = sys.argv[1], int(sys.argv[2]); query = sys.argv[3] if len(sys.argv)>3 else ''
W,H=1280,720
def patch(path, t):
    t=t.replace('https://cdn.jsdelivr.net/npm/three@0.186.1/build/','/__three/')
    if 'cooper-station/index.html' in path:
        i=t.rindex('requestAnimationFrame(frame);')
        t=t[:i]+'window.__ev=(c)=>eval(c); window.__evReady=true;'+t[i+len('requestAnimationFrame(frame);'):]
        if 'warm=0' in query:
            t=t.replace("try { await warmShaders(0.96","try { if(0) await warmShaders(0.96").replace("\nwarmFrame();","\n/*warm*/;")
    return t
class Hd(SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=REPO,**k)
    def log_message(s,*a): pass
    def do_GET(s):
        p=urllib.parse.urlparse(s.path).path
        if p.startswith('/__three/'): b=open(os.path.join(THREE,os.path.basename(p)),'rb').read(); ct='text/javascript'
        elif p.endswith('index.html'): b=patch(p,open(REPO+p,encoding='utf8').read()).encode(); ct='text/html; charset=utf-8'
        else: return super().do_GET()
        s.send_response(200); s.send_header('Content-Type',ct); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_POST(s):
        u=urllib.parse.urlparse(s.path); b=s.rfile.read(int(s.headers.get('Content-Length',0)))
        if u.path=='/save':
            n=os.path.basename(urllib.parse.parse_qs(u.query)['name'][0]); (OUT/n).write_bytes(b); r=b'ok'
        else:
            ev=threading.Event(); box={}
            js="const __r = await (async()=>{"+b.decode()+"})(); return JSON.stringify(__r===undefined?null:__r);"
            def done(w,res):
                try: box['r']=w.call_async_javascript_function_finish(res).to_string()
                except Exception as e: box['r']='ERR '+str(e)
                ev.set()
            GLib.idle_add(lambda: view.call_async_javascript_function(js,-1,None,None,None,None,done) and False)
            ev.wait(1500); r=box.get('r','TIMEOUT').encode()
        s.send_response(200); s.send_header('Content-Length',str(len(r))); s.end_headers(); s.wfile.write(r)
srv=ThreadingHTTPServer(('127.0.0.1',port),Hd); threading.Thread(target=srv.serve_forever,daemon=True).start()
win=Gtk.Window(); win.set_default_size(W,H); view=WebKit2.WebView(); win.add(view)
st=view.get_settings(); st.set_enable_webgl(True); st.set_enable_write_console_messages_to_stdout(True)
st.set_hardware_acceleration_policy(WebKit2.HardwareAccelerationPolicy.ALWAYS)
view.connect('web-process-terminated',lambda *a: print('WEB PROCESS MATI',a[1],flush=True))
win.show_all(); view.load_uri(f'http://127.0.0.1:{port}/{page}{query}')
Gtk.main()
