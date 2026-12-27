"""Audit the two representations. Never emit later deaths to the design matrix."""
from pathlib import Path
import sys,sqlite3,struct,json,hashlib
sys.path.insert(0,'private/gis')
import numpy as np, pandas as pd, shapely as sh, pyproj
from scipy.sparse.csgraph import connected_components
from scipy.cluster.hierarchy import linkage,cut_tree
P=Path('private/index');S=Path('private/source/spData/inst')
R=Path('results');R.mkdir(exist_ok=True)
db=sqlite3.connect('file:'+str(S/'shapes/sids.gpkg').replace('\\','/')+'?mode=ro',uri=True)
assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
assert db.execute('select table_name,column_name,geometry_type_name,srs_id from gpkg_geometry_columns').fetchall()==[('sids','geom','MULTIPOLYGON',4267)]
d=pd.read_sql_query('select cast(FIPS as int) fips, NAME name, CNTY_ID id, BIR74 births, SID74 deaths, BIR79 future_births, SID79 held, geom, east,north from sids order by 1',db)
db.close()
assert d.fips.tolist()==list(range(37001,37200,2)) and d.id.is_unique and d.name.is_unique
ref=pd.read_csv(P/'intake.csv').set_index('id').loc[d.id]
assert ref.index.is_unique and len(ref)==100
for x,y in zip(['births','deaths','future_births','held'],['BIR74','SID74','BIR79','SID79']):
    assert (d[x].to_numpy()==ref[y].to_numpy()).all(), x
    assert (d[x]>=0).all() and (d[x]%1==0).all()
assert (d.births>d.deaths).all() and (d.future_births>d.held).all()
assert (ref.name.str.lower().str.replace(' ','').to_numpy()==d.name.str.lower().str.replace(' ','').to_numpy()).all()
d[['fips','held']].to_csv(P/'late.csv',index=False)
del d['held'],ref
def parse(b):
    assert b[:3]==b'GP\x00' and b[3]&1 and struct.unpack('<i',b[4:8])[0]==4267
    return sh.from_wkb(b[8+[0,32,48,48,64][(b[3]>>1)&7]:])
geom=[parse(x) for x in d.geom]
assert all(g.is_valid and not g.is_empty for g in geom)
crs='+proj=aea +lat_1=34 +lat_2=36 +lat_0=35 +lon_0=-79 +datum=NAD27 +units=m +no_defs'
tr=pyproj.Transformer.from_crs('EPSG:4267',crs,always_xy=True)
proj=sh.transform(geom,tr.transform,interleaved=False)
assert sh.is_valid(proj).all()
print(sh.total_bounds(geom),sh.total_bounds(proj),sh.area(proj).sum()/1e6)
edges={}
cross=dict(zip(d.id,d.fips))
for key in ['CR85','CC89']:
    r=set((cross[a],cross[b]) for a,b in pd.read_csv(P/(key+'.csv')).values)
    s=iter((S/'weights'/('nc'+key+'.gal')).read_text().split()[4:])
    e=set();seen=set()
    for _ in range(100):
        i,n=int(next(s)),int(next(s));seen.add(i)
        for j in range(n):e.add((i,int(next(s))))
    assert next(s,None)==None and seen==set(d.fips)
    print(key,'rda vs gal directed discrepancy',sorted(e^r)[:20])
    assert e==r and all((b,a) in e and b!=a for a,b in e)
    edges[key]={(a,b) for a,b in e if a<b}
edges['queen']=set();edges['rook']=set();seat=set()
over=[]
for i,a in enumerate(geom):
    for j in range(i):
        b=geom[j];edge=(int(d.fips[j]),int(d.fips[i]))
        if np.hypot(d.east[i]-d.east[j],d.north[i]-d.north[j])<=30:seat.add(edge)
        if a.intersects(b):
            if not a.touches(b):over.append(edge)
            edges['queen'].add(edge)
            if a.boundary.intersection(b.boundary).length>0:edges['rook'].add(edge)
print('Overlap',over,'Seat distance symmetric diff',len(seat ^ edges['CC89']))
assert not over
cent=sh.get_coordinates(sh.centroid(proj))/1000
d['X_km'],d['Y_km']=cent.T
d['block']=cut_tree(linkage(cent,method='ward'),n_clusters=10).ravel()+1
d['parts']=sh.get_num_geometries(proj)
print('blocks',d.groupby('block').size().values,'training births',d.births.min(),d.births.max(),'deaths',d.deaths.sum())
graphs=[];sequence=[];idx=dict(zip(d.fips,range(100)))
for k,es in edges.items():
    W=np.zeros((100,100))
    for a,b in sorted(es):
        W[idx[a],idx[b]]=W[idx[b],idx[a]]=1
        sequence.append((k,a,b))
    n,c=connected_components(W)
    m=W.sum(1)
    rec=dict(graph=k,edges=len(es),components=n,sizes='|'.join(map(str,sorted(np.bincount(c),reverse=True))),isolates='|'.join(d.name[m==0]),min_degree=int(m.min()),max_degree=int(m.max()),difference_CR85=len(es^edges['CR85']),difference_seat30=len(es^seat))
    print(rec);graphs.append(rec)
pd.DataFrame(sequence,columns=['graph','a','b']).to_csv(R/'edges.csv',index=False)
pd.DataFrame(graphs).to_csv(R/'geography.csv',index=False)
d.drop(columns=['geom','east','north','id']).to_csv(R/'design.csv',index=False)
rings={int(k):[[np.round(np.array(o.exterior.coords)/1000,3).tolist()]+[np.round(np.array(r.coords)/1000,3).tolist() for r in o.interiors] for o in g.geoms] for k,g in zip(d.fips,proj)}
(R/'outlines.json').write_text(json.dumps(rings,separators=(',',':')))
(R/'boundary.json').write_text(json.dumps(dict(input_EPSG=4267,projection=crs,unit='km',bounds=sh.total_bounds(geom).tolist(),area_km2=sh.area(proj).sum()/1e6,valid=len(geom),overlap_pairs=over,parts=int(sum(d.parts)),source_field_check='4 x 100 matched',shapely=sh.__version__,pyproj=pyproj.__version__),indent=2))

