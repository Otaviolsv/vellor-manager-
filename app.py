"""Servidor HTTP local para o incremento TP4. Executar: python app.py --demo."""
import argparse, json, secrets, sqlite3, time, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit, parse_qs
from pathlib import Path
from core import Store, RuleError

class Server(ThreadingHTTPServer):
    def __init__(self,address,store):
        self.store=store; self.sessions={}; self.lock=threading.Lock(); super().__init__(address,Handler)

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,data,headers=()):
        body=json.dumps(data,ensure_ascii=False).encode() if not isinstance(data,bytes) else data
        self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8' if not isinstance(data,bytes) else 'text/html; charset=utf-8'); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('X-Frame-Options','DENY')
        for k,v in headers: self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
    def token(self):
        c=SimpleCookie(); c.load(self.headers.get('Cookie','')); return c['sid'].value if 'sid' in c else ''
    def dispatch(self):
        path=urlsplit(self.path); route=path.path; method=self.command; store=self.server.store
        if route=='/' and method=='GET': return self.reply(200,Path(__file__).with_name('index.html').read_bytes())
        if method=='POST':
            # JSON + cabeçalho não simples: impede envio por formulário de outro site; sem CORS.
            if self.headers.get('X-Vellor-Request')!='1' or self.headers.get_content_type()!='application/json': return self.reply(403,{'error':'Requisição não autorizada.'})
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=65536: raise RuleError('Corpo inválido.')
            data=json.loads(self.rfile.read(n))
            if not isinstance(data,dict): raise RuleError('Dados inválidos.')
        if route=='/api/login' and method=='POST':
            user=store.login(data.get('username',''),data.get('password','')); token=secrets.token_urlsafe(32)
            with self.server.lock:
                self.server.sessions.pop(self.token(),None); self.server.sessions[token]=(user,time.monotonic()+8*3600)
            return self.reply(200,user,[('Set-Cookie',f'sid={token}; HttpOnly; SameSite=Strict; Path=/; Max-Age=28800')])
        token=self.token()
        with self.server.lock: session=self.server.sessions.get(token)
        if not session or session[1]<time.monotonic(): return self.reply(401,{'error':'Faça login.'})
        user=session[0]
        if route=='/api/me' and method=='GET': return self.reply(200,user)
        if route=='/api/logout' and method=='POST':
            with self.server.lock: self.server.sessions.pop(token,None)
            return self.reply(200,{},[('Set-Cookie','sid=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0')])
        if route=='/api/catalog' and method=='GET':
            q=parse_qs(path.query); return self.reply(200,store.catalog(*(q.get(k,[''])[0] for k in ('name','color','size'))))
        if route=='/api/products' and method=='POST': return self.reply(200,{'id':store.product(user,data,data.get('id'))})
        if route=='/api/stock' and method=='POST': return self.reply(200,{'stock':store.movement(user,data.get('id'),data.get('delta'),data.get('kind'))})
        if route=='/api/sales' and method=='POST':
            if not data.get('request_id'): raise RuleError('Identificador de venda obrigatório.')
            return self.reply(200,store.sale(user,data.get('items'),data['request_id']))
        self.reply(404,{'error':'Página inexistente.'})
    def do_GET(self): self.handle_request()
    def do_POST(self): self.handle_request()
    def handle_request(self):
        try: self.dispatch()
        except PermissionError as e: self.reply(403,{'error':str(e)})
        except (RuleError,ValueError,TypeError,AttributeError,KeyError,sqlite3.IntegrityError) as e: self.reply(400,{'error':str(e) if isinstance(e,RuleError) else 'Dados inválidos ou duplicados.'})
        except sqlite3.Error: self.reply(503,{'error':'Banco temporariamente indisponível.'})

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--db',default='vellor.db'); p.add_argument('--port',type=int,default=8000); p.add_argument('--demo',action='store_true'); p.add_argument('--backup-dir',default='backups'); p.add_argument('--create-user',choices=['admin','employee']); p.add_argument('--username'); args=p.parse_args(); store=Store(args.db)
    if args.create_user:
        import getpass
        if not args.username: p.error('--username obrigatório')
        store.add_user(args.username,getpass.getpass('Senha: '),args.create_user)
    elif args.demo:
        with store.tx() as db: empty=not db.execute('SELECT 1 FROM users LIMIT 1').fetchone()
        if empty:
            store.add_user('admin','VellorAdmin123!','admin'); store.add_user('funcionario','VellorLoja123!','employee')
            u=store.login('admin','VellorAdmin123!'); store.product(u,{'name':'Camiseta básica','category':'Camisetas','price':'59.90','variants':[{'color':'Preto','size':'M'},{'color':'Branco','size':'G'}]}); store.movement(u,1,1,'entry'); store.movement(u,2,5,'entry')
    if not args.create_user:
        from backup import loop
        threading.Thread(target=loop,args=(args.db,args.backup_dir),daemon=True).start()
        print(f'Vellor Manager: http://127.0.0.1:{args.port}',flush=True); Server(('127.0.0.1',args.port),store).serve_forever()
