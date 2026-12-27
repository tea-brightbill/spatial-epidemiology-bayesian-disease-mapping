"""Build an aggregate-only SQLite companion, with keys and a SQL audit."""
import sqlite3,csv,math
from pathlib import Path
dst=Path('private/index/study.sqlite')
dst.parent.mkdir(exist_ok=True,parents=True)
if dst.exists():raise FileExistsError(dst)
conn=sqlite3.connect(dst)
conn.execute('PRAGMA foreign_keys=ON')
keys={'design':'fips','areas':'period,fips','local':'period,fips','edges':'graph,a,b','forecasts':'model,fips','county_scores':'model,fips','posterior':'model,fips','performance':'model','contrast':'fips','scaling':'graph,fips','eb':'fips','parameters':'model,parameter','chains':'model,chain','blocks':'block','checks':'model','global':'graph,period','replications':'model,statistic','periods':'period','quartiles':'period,group','influence':'selection','chain_scores':'model,chain','integration':'parameter','geography':'graph','prior':'model','R_validation':'test'}
def quote(k):return '"'+k.replace('"','""')+'"'
def maybe(v):
    if v=='':return None
    try:return int(v)
    except ValueError:
        try:return float(v)
        except ValueError:return v
with conn:
    for k,pk in keys.items():
        with open('results/'+k+'.csv',encoding='utf8') as src:
            header,*rows=csv.reader(src)
        rows=[[maybe(v) for v in r] for r in rows]
        cols=[]
        for h,column in zip(header,zip(*rows)):
            types={type(t) for t in column if t!=None}
            typ='TEXT' if h in ['parameter','sizes'] or str in types else ('REAL' if float in types else 'INTEGER')
            cols.append(quote(h)+' '+typ)
        if k!='design':
            for fld in set(header)&{'a','b','fips'}:cols.append(f'FOREIGN KEY({fld}) REFERENCES design(fips)')
        if k=='county_scores':cols.append('FOREIGN KEY(model,fips) REFERENCES forecasts(model,fips)')
        conn.execute('CREATE TABLE '+quote(k)+'('+','.join(cols)+', PRIMARY KEY ('+','.join(map(quote,pk.split(',')))+')) STRICT')
        conn.executemany('INSERT INTO '+quote(k)+' VALUES ('+','.join(['?']*len(header))+')',rows)
    conn.execute("""CREATE VIEW paired AS SELECT a.fips,d.name,d.block,a.log_mass-b.log_mass AS delta
        FROM county_scores a JOIN county_scores b USING(fips) JOIN design d USING(fips)
        WHERE a.model='BYM2' AND b.model='IID'""")
    assert conn.execute('PRAGMA integrity_check').fetchall()==[('ok',)]
    assert not conn.execute('PRAGMA foreign_key_check').fetchall()
    assert conn.execute('SELECT count(*),sum(delta>0) FROM paired').fetchone()==(100,48)
    assert conn.execute('SELECT max(abs(delta-contrast)) FROM paired JOIN contrast USING(fips)').fetchone()[0]<1e-11
    assert conn.execute('SELECT sum(births),sum(deaths) FROM areas').fetchone()==(752354,1503)
    print('Verified SQL tables',len(keys),'contrast',conn.execute('SELECT avg(delta) FROM paired').fetchone())
conn.close()

