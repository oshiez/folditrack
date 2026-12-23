# local stand-in for the web host + Supabase's front door, and a mailbox that catches emails
import http.server,urllib.request,threading,socketserver,json,sys,os,email,quopri
DOCS=sys.argv[1];MAIL='/tmp/be/mail.txt';open(MAIL,'w').close()
class S(socketserver.StreamRequestHandler):
    def handle(s):
        w=lambda x:s.wfile.write((x+'\r\n').encode());w('220 x')
        while l:=s.rfile.readline():
            c=l.strip().upper()
            if c.startswith((b'EHLO',b'HELO')):w('250 x')
            elif c==b'DATA':
                w('354 go');b=b''
                while (l:=s.rfile.readline())!=b'.\r\n':b+=l
                m=email.message_from_bytes(b);t=''.join((p.get_payload(decode=True) or b'').decode() for p in m.walk() if p.get_content_type()=='text/html');open(MAIL,'a').write(json.dumps({'to':m['To'],'sub':m['Subject'],'html':t})+'\n');w('250 ok')
            elif c==b'QUIT':w('221 bye');return
            else:w('250 ok')
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def __init__(s,*a):super().__init__(*a,directory=DOCS)
    def log_message(s,*a):pass
    def go(s):
        to={'/auth/v1':'http://127.0.0.1:9999','/rest/v1':'http://127.0.0.1:3999'}.get(s.path[:8])
        if not to:return super().do_GET()
        n=int(s.headers.get('Content-Length') or 0);b=s.rfile.read(n) if n else None
        if os.path.exists('/tmp/be/down'):s.send_response(503);s.send_header('Content-Length','0');s.end_headers();return
        class NR(urllib.request.HTTPRedirectHandler):
            def redirect_request(*a):return None
        q=urllib.request.Request(to+s.path[8:],data=b,method=s.command,headers={k:v for k,v in s.headers.items() if k.lower() not in('host','content-length','connection','accept-encoding')})
        try:r=urllib.request.build_opener(NR).open(q)
        except urllib.error.HTTPError as e:r=e
        d=r.read();s.send_response(r.status);[s.send_header(k,v) for k,v in r.headers.items() if k.lower() in('content-type','location')];s.send_header('Content-Length',str(len(d)));s.end_headers();s.wfile.write(d)
    do_GET=do_POST=do_PUT=do_PATCH=do_DELETE=go
socketserver.ThreadingTCPServer.allow_reuse_address=True
threading.Thread(target=socketserver.ThreadingTCPServer(('127.0.0.1',2525),S).serve_forever,daemon=True).start()
http.server.ThreadingHTTPServer(('127.0.0.1',8130),H).serve_forever()
