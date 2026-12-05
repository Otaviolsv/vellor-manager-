import json, tempfile, unittest, threading, http.client, time, sqlite3, uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from core import Store,RuleError
from app import Server

class Increment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.store=Store(Path(cls.tmp.name)/'test.db'); cls.store.add_user('a','TesteAdmin123!','admin');cls.store.add_user('f','TesteFunc123!','employee'); cls.a=cls.store.login('a','TesteAdmin123!'); cls.f=cls.store.login('f','TesteFunc123!');cls.server=Server(('127.0.0.1',0),cls.store);cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start()
    @classmethod
    def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.tmp.cleanup()
    def setUp(self):
        with self.store.tx(True) as db:
            for t in ['sale_requests','sale_items','sales','movements','variants','products']:db.execute('DELETE FROM '+t)
        self.pid=self.store.product(self.a,{'name':'Camiseta','category':'Roupas','price':'59.90','variants':[{'color':'Preto','size':'M'},{'color':'Branco','size':'G'}]});self.v=self.store.catalog();self.id=self.v[0]['id'];self.other=self.v[1]['id']
    def request(self,path,data=None,cookie=''):
        if path=='/api/sales' and data is not None and 'request_id' not in data: data={**data,'request_id':str(uuid.uuid4())}
        conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=10);headers={'Cookie':cookie,'Content-Type':'application/json','X-Vellor-Request':'1'};conn.request('GET' if data is None else 'POST',path,None if data is None else json.dumps(data),headers);r=conn.getresponse();status=r.status;ck=r.getheader('Set-Cookie');body=json.loads(r.read());conn.close();return status,body,ck
    def login(self,name,pw):return self.request('/api/login',{'username':name,'password':pw})[2].split(';')[0]
    def stock(self,id):return next(v['stock'] for v in self.store.catalog() if v['id']==id)
    def count(self,t):
        with self.store.tx() as db:return db.execute('SELECT count(*) FROM '+t).fetchone()[0]
    def test_B01_login_logout_permissions(self):
        self.assertEqual(self.request('/api/catalog')[0],401);self.assertEqual(self.request('/api/login',{'username':'a','password':'wrong'})[0],400)
        c=self.login('f','TesteFunc123!');self.assertEqual(self.request('/api/me',cookie=c)[1]['role'],'employee');self.assertEqual(self.request('/api/products',{},c)[0],403);self.assertEqual(self.request('/api/stock',{'id':self.id,'delta':1,'kind':'entry'},c)[0],403);self.assertEqual(self.request('/api/logout',{},c)[0],200);self.assertEqual(self.request('/api/catalog',cookie=c)[0],401)
        with self.store.tx() as db:self.assertNotIn('TesteAdmin123!',db.execute('SELECT hash FROM users WHERE username="a"').fetchone()[0])
    def test_B02_save_edit(self):
        self.store.product(self.a,{'name':'Camiseta nova','category':'Básicas','price':'60.25','variants':[{'id':self.id,'color':'Azul','size':'P'}]},self.pid);v=self.store.catalog('nova','Azul','P')[0];self.assertEqual((v['name'],v['cents'],v['id']),('Camiseta nova',6025,self.id));self.assertEqual(len(self.store.catalog()),2)
    def test_B02_validation(self):
        for name,price in [('',10),('Peça',-1),('Peça','1.001')]:
            with self.assertRaises(RuleError):self.store.product(self.a,{'name':name,'category':'Roupas','price':price,'variants':[{'color':'Preto','size':'M'}]})
        self.assertEqual(self.count('products'),1)
    def test_B03_stock(self):
        self.store.movement(self.a,self.id,2,'entry');self.assertEqual(self.store.movement(self.a,self.id,3,'entry'),5);self.assertEqual(self.store.movement(self.a,self.id,-1,'adjust'),4);self.assertEqual(self.stock(self.other),0)
        with self.assertRaises(RuleError):self.store.movement(self.a,self.id,-5,'adjust')
        self.assertEqual(self.stock(self.id),4)
    def test_B04_filter(self):
        self.store.movement(self.a,self.id,2,'entry');v=self.store.catalog('camiseta','preto','M');self.assertEqual(len(v),1);self.assertEqual(v[0]['stock'],2)
    def test_B04_unicode_literal(self):
        self.store.product(self.a,{'name':'Peça ÁGUA','category':'Roupas','price':'20','variants':[{'color':'Azul','size':'P'}]})
        self.assertEqual(len(self.store.catalog('água')),1)
        self.assertEqual(len(self.store.catalog('%')),0)
    def test_B04_performance(self):
        with self.store.tx(True) as db:
            db.executemany('INSERT INTO variants(product_id,color,size) VALUES(?,?,?)',[(self.pid,'Cor'+str(i),'M') for i in range(998)])
        cookies=[]
        for i in range(5):
            name='performance'+str(i);self.store.add_user(name,'TestePerf123!','employee');cookies.append(self.login(name,'TestePerf123!'))
        def query(i):
            t=time.perf_counter();status,v,_=self.request('/api/catalog',cookie=cookies[i]);self.assertEqual((status,len(v)),(200,1000));return time.perf_counter()-t
        with ThreadPoolExecutor(5) as ex:times=list(ex.map(query,range(5)))
        print('RNF01: 1000 variações, 5 requisições concorrentes, máximo %.4fs'%max(times),flush=True);self.assertLessEqual(max(times),2)
    def test_B05_insufficient_then_correct(self):
        self.store.movement(self.a,self.id,1,'entry');c=self.login('f','TesteFunc123!');self.assertEqual(self.request('/api/sales',{'items':[{'id':self.id,'quantity':2}]},c)[0],400);self.assertEqual((self.stock(self.id),self.count('sales')),(1,0));status,s,_=self.request('/api/sales',{'items':[{'id':self.id,'quantity':1}]},c);self.assertEqual((status,s['total'],self.stock(self.id),self.count('sales')),(200,5990,0,1))
    def test_B05_multi_item_total(self):
        for i in [self.id,self.other]:self.store.movement(self.a,i,3,'entry')
        s=self.store.sale(self.f,[{'id':self.id,'quantity':2},{'id':self.other,'quantity':1}]);self.assertEqual((s['total'],self.stock(self.id),self.stock(self.other),self.count('sale_items')),(17970,1,2,2))
    def test_B05_positive_and_duplicates(self):
        self.store.movement(self.a,self.id,1,'entry')
        for items in [[{'id':self.id,'quantity':0}],[{'id':self.id,'quantity':1},{'id':self.id,'quantity':1}]]:
            with self.assertRaises(RuleError):self.store.sale(self.f,items)
        self.assertEqual((self.count('sales'),self.stock(self.id)),(0,1))
    def test_B05_atomic_rollback(self):
        self.store.movement(self.a,self.id,1,'entry')
        with self.store.tx(True) as db:db.execute("CREATE TRIGGER fail_sale BEFORE UPDATE OF stock ON variants BEGIN SELECT RAISE(ABORT,'simulated'); END")
        try:
            with self.assertRaises(sqlite3.IntegrityError):self.store.sale(self.f,[{'id':self.id,'quantity':1}])
            self.assertEqual((self.count('sales'),self.count('sale_items'),self.stock(self.id)),(0,0,1))
        finally:
            with self.store.tx(True) as db:db.execute('DROP TRIGGER fail_sale')
    def test_B05_concurrency(self):
        self.store.movement(self.a,self.id,1,'entry');barrier=threading.Barrier(2)
        def attempt(_):
            barrier.wait()
            try:self.store.sale(self.f,[{'id':self.id,'quantity':1}]);return True
            except RuleError:return False
        with ThreadPoolExecutor(2) as ex:r=list(ex.map(attempt,range(2)))
        self.assertEqual((sum(r),self.count('sales'),self.stock(self.id)),(1,1,0))
    def test_B05_idempotent_http_retry(self):
        self.store.movement(self.a,self.id,4,'entry');c=self.login('f','TesteFunc123!')
        data={'items':[{'id':self.id,'quantity':1}],'request_id':str(uuid.uuid4())}
        with ThreadPoolExecutor(2) as ex: results=list(ex.map(lambda _:self.request('/api/sales',data,c),range(2)))
        self.assertEqual([r[0] for r in results],[200,200]);self.assertEqual(results[0][1],results[1][1]);self.assertEqual((self.count('sales'),self.stock(self.id)),(1,3))
        data['items'][0]['quantity']=2;self.assertEqual(self.request('/api/sales',data,c)[0],400)
        self.assertEqual((self.count('sales'),self.stock(self.id)),(1,3))
    def test_B05_invalid_request_id(self):
        self.store.movement(self.a,self.id,2,'entry');c=self.login('f','TesteFunc123!')
        for key in ['', 'invalid', 123]:
            self.assertEqual(self.request('/api/sales',{'items':[{'id':self.id,'quantity':1}],'request_id':key},c)[0],400)
        self.assertEqual((self.count('sales'),self.stock(self.id)),(0,2))
    def test_B06_backup_restore(self):
        from backup import daily,copy,check
        self.store.movement(self.a,self.id,2,'entry');self.store.sale(self.f,[{'id':self.id,'quantity':1}])
        directory=Path(self.tmp.name)/'backup';saved=daily(self.store.path,directory);restored=Path(self.tmp.name)/'restored.db';self.assertEqual(daily(self.store.path,directory),saved)
        self.assertEqual(copy(saved,restored),check(self.store.path))
        other=Store(restored);self.assertEqual(other.catalog(),self.store.catalog())
        with other.tx() as db: self.assertEqual(db.execute('SELECT total FROM sales').fetchone()[0],5990)
if __name__=='__main__':unittest.main()
