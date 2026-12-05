"""B06 / RNF05: cópia consistente SQLite e restauração em ambiente separado."""
import argparse, sqlite3, os, time
from datetime import date
from contextlib import closing
from pathlib import Path

def check(path):
    with closing(sqlite3.connect(path)) as db:
        if db.execute('PRAGMA integrity_check').fetchone()[0]!='ok': raise RuntimeError('Falha de integridade.')
        return {t:db.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in ('products','variants','sales','sale_items')}

def copy(source,target):
    source,target=Path(source),Path(target)
    if not source.is_file(): raise FileNotFoundError(source)
    if source.resolve()==target.resolve() or target.exists(): raise ValueError('Destino deve ser novo e diferente da origem.')
    target.parent.mkdir(parents=True,exist_ok=True); temp=target.with_suffix(target.suffix+'.tmp')
    if temp.exists(): temp.unlink()
    try:
        with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(temp)) as dst: src.backup(dst)
        result=check(temp); os.replace(temp,target); return result
    finally:
        if temp.exists(): temp.unlink()

def daily(source,directory):
    target=Path(directory)/('vellor-'+date.today().isoformat()+'.db')
    if not target.exists(): print('B06 backup concluído:',target,copy(source,target),flush=True)
    return target

def loop(source,directory):
    while True:
        try: daily(source,directory)
        except Exception as e: print('B06 falha no backup:',e,flush=True)
        time.sleep(3600)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('operation',choices=['daily','restore']);p.add_argument('source');p.add_argument('destination');a=p.parse_args()
    if a.operation=='daily':print(daily(a.source,a.destination))
    else:print('Restaurado:',copy(a.source,a.destination))
