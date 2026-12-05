"""Build, testes e empacotamento do Vellor Manager, sem dependências Python externas."""
import hashlib
import html.parser
import py_compile
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
FILES = ('app.py','core.py','backup.py','index.html','README.md','ESPECIFICACAO.md')

class Scripts(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.inside=False; self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag=='script': self.inside=True
    def handle_endtag(self,tag):
        if tag=='script': self.inside=False
    def handle_data(self,data):
        if self.inside: self.parts.append(data)

def main():
    # Remove resultados antigos: uma falha nunca deixa um ZIP anterior pronto para publicar.
    if DIST.exists(): shutil.rmtree(DIST)
    print('1. BUILD: compilação Python e sintaxe JavaScript',flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        for n in ('app.py','core.py','backup.py','tests/test_increment.py'):
            py_compile.compile(str(ROOT/n),cfile=str(Path(tmp)/(Path(n).stem+'.pyc')),doraise=True)
        parser=Scripts(); parser.feed((ROOT/'index.html').read_text(encoding='utf-8'))
        js=Path(tmp)/'inline.js'; js.write_text('\n'.join(parser.parts),encoding='utf-8')
        subprocess.run(['node','--check',str(js)],check=True)
    print('2. TESTES: regressão e integração',flush=True)
    subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,check=True)
    print('3. PACOTE: lista explícita de arquivos, sem banco ou credenciais reais',flush=True)
    DIST.mkdir(); target=DIST/'vellor-manager.zip'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for name in FILES: z.write(ROOT/name,name)
    with zipfile.ZipFile(target) as z:
        if z.testzip() or set(z.namelist())!=set(FILES): raise RuntimeError('Pacote inválido')
    # Executa o código do ZIP extraído, não o diretório de desenvolvimento.
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(target) as z: z.extractall(tmp)
        smoke = """import tempfile, threading, http.client
from core import Store
from app import Server
with tempfile.TemporaryDirectory() as d:
    server=Server(('127.0.0.1',0),Store(d+'/smoke.db'))
    worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
    try:
        conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
        conn.request('GET','/');r=conn.getresponse();assert r.status==200 and b'Vellor Manager' in r.read();conn.close()
        conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
        conn.request('GET','/api/me');r=conn.getresponse();assert r.status==401;r.read();conn.close()
    finally:
        server.shutdown();server.server_close();worker.join()
"""
        subprocess.run([sys.executable,'-c',smoke],cwd=tmp,check=True)
    print('Smoke test do pacote: página inicial HTTP 200; API sem sessão HTTP 401',flush=True)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    (DIST/'SHA256SUMS.txt').write_text(f'{digest}  {target.name}\n',encoding='ascii')
    print('Pacote verificado:',target.name,digest,flush=True)

if __name__=='__main__': main()
