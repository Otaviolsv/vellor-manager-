"""Regras de negócio B01–B05. SQLite, valores monetários em centavos."""
import hashlib, hmac, secrets, sqlite3, json, uuid
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

class RuleError(ValueError): pass

def now(): return datetime.now(timezone.utc).isoformat()
def password_hash(password, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + ':' + hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600_000).hex()

def verify(password, stored):
    return hmac.compare_digest(password_hash(password, stored.split(':')[0]), stored)

def integer(value):
    if type(value) is not int: raise RuleError('Informe uma quantidade inteira.')
    return value

def required(value):
    if not isinstance(value,str) or not value.strip(): raise RuleError('Preencha os campos obrigatórios.')
    return value.strip()

def money(value):
    try:
        d=Decimal(str(value)); c=d*100
        if not d.is_finite() or d<0 or c!=c.to_integral_value() or c>100_000_000: raise ValueError()
        return int(c)
    except (InvalidOperation, ValueError, TypeError): raise RuleError('Preço inválido (use até duas casas decimais).')

class Store:
    def __init__(self,path):
        self.path=str(path)
        with self.tx() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('admin','employee')));
            CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT NOT NULL, cents INTEGER NOT NULL CHECK(cents>=0));
            CREATE TABLE IF NOT EXISTS variants(id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id), color TEXT NOT NULL, size TEXT NOT NULL, stock INTEGER NOT NULL DEFAULT 0 CHECK(stock>=0), UNIQUE(product_id,color,size));
            CREATE TABLE IF NOT EXISTS movements(id INTEGER PRIMARY KEY, variant_id INTEGER REFERENCES variants(id), delta INTEGER NOT NULL, user_id INTEGER REFERENCES users(id), created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), total INTEGER NOT NULL, created TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS sale_requests(user_id INTEGER NOT NULL REFERENCES users(id), request_id TEXT NOT NULL, fingerprint TEXT NOT NULL, sale_id INTEGER NOT NULL REFERENCES sales(id), PRIMARY KEY(user_id,request_id));
            CREATE TABLE IF NOT EXISTS sale_items(sale_id INTEGER REFERENCES sales(id), variant_id INTEGER REFERENCES variants(id), quantity INTEGER NOT NULL CHECK(quantity>0), cents INTEGER NOT NULL, PRIMARY KEY(sale_id,variant_id));
            ''')
    @contextmanager
    def tx(self, write=False):
        db=sqlite3.connect(self.path,timeout=10); db.row_factory=sqlite3.Row
        db.execute('PRAGMA foreign_keys=ON')
        db.create_function('casefold',1,lambda v:v.casefold())
        try:
            if write: db.execute('BEGIN IMMEDIATE')
            yield db; db.commit()
        except BaseException:
            db.rollback(); raise
        finally: db.close()
    def add_user(self, username, password, role):
        if len(password)<12: raise RuleError('Senha deve ter ao menos 12 caracteres.')
        with self.tx(True) as db: db.execute('INSERT INTO users(username,hash,role) VALUES(?,?,?)',(username,password_hash(password),role))
    # B01 / RF01 / RNF02
    def login(self, username,password):
        with self.tx() as db: row=db.execute('SELECT * FROM users WHERE username=?',(username,)).fetchone()
        if not row or not verify(password,row['hash']): raise RuleError('Credenciais inválidas.')
        return {'id':row['id'],'username':row['username'],'role':row['role']}
    @staticmethod
    def admin(user):
        if user['role']!='admin': raise PermissionError('Acesso não autorizado.')
    # B02 / RF02
    def product(self,user,data, pid=None):
        self.admin(user); name=required(data.get('name')); category=required(data.get('category')); cents=money(data.get('price'))
        variants=data.get('variants')
        if not isinstance(variants,list) or not variants: raise RuleError('Informe ao menos uma variação.')
        pairs=[(required(v.get('color')),required(v.get('size'))) for v in variants]
        if len(set(pairs))!=len(pairs): raise RuleError('Variações duplicadas.')
        with self.tx(True) as db:
            if pid is None: pid=db.execute('INSERT INTO products(name,category,cents) VALUES(?,?,?)',(name,category,cents)).lastrowid
            else:
                if not db.execute('UPDATE products SET name=?,category=?,cents=? WHERE id=?',(name,category,cents,pid)).rowcount: raise RuleError('Produto inexistente.')
            for (color,size),v in zip(pairs,variants):
                vid=v.get('id')
                if vid is None:
                    db.execute('INSERT INTO variants(product_id,color,size) VALUES(?,?,?)',(pid,color,size))
                elif not db.execute('UPDATE variants SET color=?,size=? WHERE id=? AND product_id=?',(color,size,integer(vid),pid)).rowcount: raise RuleError('Variação inexistente.')
        return pid
    # B03 / RF03 / RNF04
    def movement(self,user,vid,delta,kind):
        self.admin(user); vid=integer(vid); delta=integer(delta)
        if kind not in ('entry','adjust') or delta==0 or (kind=='entry' and delta<0): raise RuleError('Movimentação inválida.')
        with self.tx(True) as db:
            row=db.execute('SELECT stock FROM variants WHERE id=?',(vid,)).fetchone()
            if not row or row['stock']+delta<0: raise RuleError('Variação inexistente ou saldo insuficiente.')
            db.execute('UPDATE variants SET stock=stock+? WHERE id=?',(delta,vid))
            db.execute('INSERT INTO movements(variant_id,delta,user_id,created) VALUES(?,?,?,?)',(vid,delta,user['id'],now()))
            return row['stock']+delta
    # B04 / RF04
    def catalog(self,name='',color='',size=''):
        with self.tx() as db:
            return [dict(r) for r in db.execute('''SELECT v.id,v.product_id,p.name,p.category,p.cents,v.color,v.size,v.stock FROM variants v JOIN products p ON p.id=v.product_id WHERE instr(casefold(p.name),casefold(?))>0 AND instr(casefold(v.color),casefold(?))>0 AND instr(casefold(v.size),casefold(?))>0 ORDER BY p.name,v.id''',(name,color,size))]
    # B05 / RF05, RF06, RNF04
    def sale(self,user,items,request_id=None):
        if not isinstance(items,list) or not items: raise RuleError('Selecione pelo menos um item.')
        quantities={}
        for item in items:
            vid=integer(item.get('id')); qty=integer(item.get('quantity'))
            if qty<=0: raise RuleError('Quantidade deve ser positiva.')
            quantities[vid]=quantities.get(vid,0)+qty
        fingerprint=json.dumps(sorted(quantities.items()),separators=(',',':'))
        if request_id is not None:
            try:
                if str(uuid.UUID(request_id))!=request_id: raise ValueError()
            except (ValueError,TypeError,AttributeError): raise RuleError('Identificador de venda inválido.')
        with self.tx(True) as db:
            if request_id is not None:
                previous=db.execute('SELECT r.fingerprint,s.id,s.total FROM sale_requests r JOIN sales s ON s.id=r.sale_id WHERE r.user_id=? AND r.request_id=?',(user['id'],request_id)).fetchone()
                if previous:
                    if previous['fingerprint']!=fingerprint: raise RuleError('Identificador já utilizado com outros itens.')
                    return {'id':previous['id'],'total':previous['total']}
            rows=[]; total=0
            for vid,qty in quantities.items():
                r=db.execute('SELECT v.stock,p.cents,p.name FROM variants v JOIN products p ON p.id=v.product_id WHERE v.id=?',(vid,)).fetchone()
                if not r or r['stock']<qty: raise RuleError('Estoque insuficiente. Corrija a quantidade.')
                total+=r['cents']*qty; rows.append((vid,qty,r['cents']))
            sid=db.execute('INSERT INTO sales(user_id,total,created) VALUES(?,?,?)',(user['id'],total,now())).lastrowid
            for vid,qty,cents in rows:
                db.execute('INSERT INTO sale_items VALUES(?,?,?,?)',(sid,vid,qty,cents))
                db.execute('UPDATE variants SET stock=stock-? WHERE id=?',(qty,vid))
                db.execute('INSERT INTO movements(variant_id,delta,user_id,created) VALUES(?,?,?,?)',(vid,-qty,user['id'],now()))
            if request_id is not None:
                db.execute('INSERT INTO sale_requests VALUES(?,?,?,?)',(user['id'],request_id,fingerprint,sid))
            return {'id':sid,'total':total}
