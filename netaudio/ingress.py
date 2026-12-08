#!/usr/local/bin/python3
import http.client
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Proxy(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def handle_request(self):
        if self.client_address[0] != "172.30.32.2":
            self.send_error(403)
            return
        prefix = self.headers.get("X-Ingress-Path", "").rstrip("/")
        if not re.fullmatch(r"/api/hassio_ingress/[A-Za-z0-9_-]+", prefix):
            prefix = ""
        path = self.path
        if prefix and path.startswith(prefix + "/"):
            path = path[len(prefix):]
        conn = http.client.HTTPConnection("127.0.0.1", 4780, timeout=120)
        skip = {"host","connection","transfer-encoding","content-length","accept-encoding","upgrade"}
        headers = {k:v for k,v in self.headers.items() if k.lower() not in skip}
        headers["Host"] = "127.0.0.1:4780"
        headers["Accept-Encoding"] = "identity"
        length = int(self.headers.get("Content-Length", "0"))
        body_in = None
        if "chunked" in self.headers.get("Transfer-Encoding", "").lower():
            chunks = []
            while True:
                size = int(self.rfile.readline().split(b";", 1)[0].strip(), 16)
                if size == 0:
                    while self.rfile.readline() not in (b"\r\n", b"\n", b""):
                        pass
                    break
                chunks.append(self.rfile.read(size))
                self.rfile.read(2)
            body_in = b"".join(chunks)
        elif length:
            body_in = self.rfile.read(length)
        if body_in is not None:
            headers["Content-Length"] = str(len(body_in))
        if self.command in ("POST", "PUT", "PATCH", "DELETE"):
            self.log_message("Forwarding %s body: %d bytes", self.command, len(body_in or b""))
        try:
            conn.request(self.command, path, body_in, headers)
            res = conn.getresponse()
            ct = res.getheader("Content-Type","")
            streaming = "text/event-stream" in ct
            body = None if streaming else res.read()
            if body is not None and prefix and "text/html" in ct:
                html = body.decode("utf-8")
                html = re.sub(r'(src|href|action)=(["\'])/(?!/)', lambda m: m[1]+"="+m[2]+prefix+"/", html)
                script = """<script>(()=>{const p=PREFIX;const u=x=>typeof x==='string'&&x.startsWith('/')&&!x.startsWith('//')&&!x.startsWith(p+'/')?p+x:x;const f=window.fetch;window.fetch=(x,o)=>f.call(window,u(x),o);const E=window.EventSource;window.EventSource=class extends E{constructor(x,o){super(u(x),o)}};const a=XMLHttpRequest.prototype.open;XMLHttpRequest.prototype.open=function(m,x,...r){return a.call(this,m,u(x),...r)};})();</script>""".replace("PREFIX",repr(prefix))
                html = re.sub(r"<head[^>]*>",lambda m:m[0]+script,html,count=1,flags=re.I)
                html = re.sub(r"""(["'])/(_assets/[^"'\s]+)\1""", lambda m: m[1]+prefix+"/"+m[2]+m[1], html)
                body = html.encode("utf-8")
            elif body is not None and prefix and ("javascript" in ct or path.split("?")[0].endswith((".js",".mjs"))):
                js = body.decode("utf-8")
                js = re.sub(r"""(["'])/(_assets/[^"'\s]+)\1""", lambda m: m[1]+prefix+"/"+m[2]+m[1], js)
                body = js.encode("utf-8")
            self.send_response(res.status)
            for k,v in res.getheaders():
                if k.lower() in {"connection","transfer-encoding","content-length","x-frame-options","content-security-policy","etag","cache-control","content-md5"}: continue
                if k.lower()=="location" and prefix and v.startswith("/") and not v.startswith("//"): v=prefix+v
                self.send_header(k,v)
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Security-Policy","frame-ancestors 'self'")
            if body is not None: self.send_header("Content-Length",str(len(body)))
            else:
                self.send_header("Connection","close")
                self.close_connection=True
            self.end_headers()
            if self.command!="HEAD":
                if body is not None: self.wfile.write(body)
                else:
                    while True:
                        chunk=res.read1(8192)
                        if not chunk: break
                        self.wfile.write(chunk)
                        self.wfile.flush()
        except (OSError,http.client.HTTPException):
            self.close_connection=True
        finally: conn.close()
    do_GET=do_POST=do_PUT=do_PATCH=do_DELETE=do_OPTIONS=do_HEAD=handle_request

ThreadingHTTPServer(("0.0.0.0", 4782),Proxy).serve_forever()
