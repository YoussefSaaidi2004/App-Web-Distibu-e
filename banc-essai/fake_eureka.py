"""TEST HARNESS ONLY - minimal stand-in speaking the Eureka REST protocol (NOT Spring Eureka).
Used in the sandbox because Maven Central is blocked, so the real Spring Eureka server cannot be built here."""
import json, re, sys, threading, time
from urllib.parse import unquote
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from xml.sax.saxutils import escape

REG = {}   # app -> {instanceId: instance dict}
LOCK = threading.Lock()
START = time.time()

def log(msg): print(time.strftime('%H:%M:%S'), msg, flush=True)

def apps_json():
    with LOCK:
        return {"applications": {"versions__delta": "1", "apps__hashcode": "UP_%d_" % sum(len(v) for v in REG.values()),
                "application": [{"name": a, "instance": list(i.values())} for a, i in sorted(REG.items()) if i]}}

def apps_xml():
    out = ['<applications><versions__delta>1</versions__delta><apps__hashcode>UP_1_</apps__hashcode>']
    with LOCK:
        for a, insts in sorted(REG.items()):
            if not insts: continue
            out.append(f'<application><name>{a}</name>')
            for i in insts.values():
                out.append(f"<instance><instanceId>{escape(i['instanceId'])}</instanceId><hostName>{escape(i['hostName'])}</hostName>"
                           f"<app>{a}</app><ipAddr>{i['ipAddr']}</ipAddr><status>UP</status>"
                           f"<port enabled=\"true\">{i['port']['$']}</port><vipAddress>{a.lower()}</vipAddress>"
                           f"<statusPageUrl>{escape(i['statusPageUrl'])}</statusPageUrl></instance>")
            out.append('</application>')
    out.append('</applications>')
    return ''.join(out)

def dashboard():
    rows = ''
    with LOCK:
        for a, insts in sorted(REG.items()):
            if not insts: continue
            links = ' , '.join(f"<a href='{i['statusPageUrl']}'>{i['hostName']}:{a.lower()}:{i['port']['$']}</a>" for i in insts.values())
            rows += f"<tr><td><b>{a}</b></td><td>n/a ({len(insts)})</td><td>({len(insts)})</td><td><b>UP ({len(insts)})</b> - {links}</td></tr>"
    if not rows: rows = '<tr><td colspan=4>No instances available</td></tr>'
    up = int(time.time() - START)
    return f"""<html><head><title>STAND-IN registry</title><style>
body{{font-family:Arial;margin:0;color:#333}} .top{{background:#222;color:#eee;padding:18px 40px;font-size:26px}}
.warn{{background:#b00020;color:#fff;padding:8px 40px;font-weight:bold}} .c{{padding:20px 40px}}
table{{border-collapse:collapse;width:100%}} th{{background:#222;color:#fff;text-align:left;padding:6px}}
td{{padding:6px;border-bottom:1px solid #ddd}} h2{{font-weight:normal}}</style></head><body>
<div class=warn>BANC D'ESSAI (stand-in) - PAS le vrai serveur Spring Eureka : Maven Central est bloqué dans ce bac à sable</div>
<div class=top>Eureka protocol stand-in (localhost:8761)</div><div class=c>
<h2>System Status</h2><p>Uptime: {up}s &nbsp;|&nbsp; Instances: {sum(len(v) for v in REG.values())}</p>
<h2>Instances currently registered</h2><table><tr><th>Application</th><th>AMIs</th><th>Availability Zones</th><th>Status</th></tr>{rows}</table></div></body></html>"""

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, code, body=b'', ctype='application/json'):
        if isinstance(body, str): body = body.encode()
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = self.path.split('?')[0].rstrip('/')
        if p in ('', '/dashboard'): return self._send(200, dashboard(), 'text/html; charset=utf-8')
        if p == '/eureka/apps':
            if 'json' in (self.headers.get('Accept') or ''):
                return self._send(200, json.dumps(apps_json()))
            return self._send(200, apps_xml(), 'application/xml')   # py-eureka-client sends no Accept header
        if p == '/eureka/apps/delta':   # delta registry fetch: no changes to report
            if 'json' in (self.headers.get('Accept') or ''):
                return self._send(200, json.dumps({"applications": {"versions__delta": "1", "apps__hashcode": "UP_%d_" % sum(len(v) for v in REG.values()), "application": []}}))
            return self._send(200, '<applications><versions__delta>1</versions__delta><apps__hashcode>UP_%d_</apps__hashcode></applications>' % sum(len(v) for v in REG.values()), 'application/xml')
        m = re.match(r'^/eureka/apps/([^/]+)$', p)
        if m:
            a = m.group(1).upper()
            with LOCK: insts = list(REG.get(a, {}).values())
            if not insts: return self._send(404)
            return self._send(200, json.dumps({"application": {"name": a, "instance": insts}}))
        self._send(404)
    def do_POST(self):
        m = re.match(r'^/eureka/apps/([^/]+)/?$', self.path.split('?')[0])
        n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n)
        if not m: return self._send(404)
        inst = json.loads(body)['instance']; inst['status'] = 'UP'
        with LOCK: REG.setdefault(m.group(1).upper(), {})[inst['instanceId']] = inst
        log(f"REGISTER   {m.group(1).upper():13s} instanceId={inst['instanceId']}  port={inst['port']['$']}")
        self._send(204)
    def do_PUT(self):
        m = re.match(r'^/eureka/apps/([^/]+)/([^/?]+)', unquote(self.path))
        if m: log(f"HEARTBEAT  {m.group(1).upper():13s} instanceId={m.group(2)}")
        n = int(self.headers.get('Content-Length') or 0); self.rfile.read(n)
        ok = m and m.group(2) in REG.get(m.group(1).upper(), {})
        self._send(200 if ok else 404)
    def do_DELETE(self):
        m = re.match(r'^/eureka/apps/([^/]+)/([^/?]+)', unquote(self.path))
        if m:
            with LOCK: REG.get(m.group(1).upper(), {}).pop(m.group(2), None)
            log(f"UNREGISTER {m.group(1).upper():13s} instanceId={m.group(2)}")
        self._send(200)

if __name__ == '__main__':
    log('stand-in registry listening on :8761 (TEST HARNESS, not Spring Eureka)')
    ThreadingHTTPServer(('0.0.0.0', 8761), H).serve_forever()
