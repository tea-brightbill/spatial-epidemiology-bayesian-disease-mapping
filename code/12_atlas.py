"""Bundle projected map paths and aligned statistical fields into offline SVG."""
from pathlib import Path
import csv,json
def read(name):return list(csv.DictReader(open('results/'+name+'.csv',encoding='utf8')))
def ix(name,**where):return {r['fips']:r for r in read(name) if all(r[k]==v for k,v in where.items())}
parts=json.loads(Path('results/outlines.json').read_text())
ao,bo=[ix('areas',period=s) for s in ['1974-78','1979-84']]
le,ll=[ix('local',period=s) for s in ['1974-78','1979-84']]
early,late=[ix("precision",period=s) for s in ["1974-78","1979-84"]]
n,m=[ix('posterior',model=s) for s in ['IID','BYM2']]
c=ix('contrast');eb=ix('eb');pred=ix('forecasts',model='BYM2')
rows=[]
for f,r in sorted(ix('design').items(),key=lambda q:q[1]['name']):
    path=''.join('M'+' '.join(f'{x:.3f},{-y:.3f}' for x,y in ring)+'Z' for p in parts[f] for ring in p)
    data=dict(fips=f,name=r['name'],path=path,block=int(r['block']))
    for k,o,w in [('a',ao[f],le[f]),('b',bo[f],ll[f])]:
        for key in ['births','deaths','expected','smr','rate','rate_low','rate_high','pearson']:data[k+key]=float(o[key])
        data[k+'holm']=float(w['holm']);data[k+'quad']=w['quadrant']
        prec=early[f] if k=='a' else late[f]
        assert abs(float(w['holm'])-float(prec['original_holm']))<1e-12
        data[k+'local']=float(w['local_I'])
        for col in ['original_p','new_p','new_holm','new_holm_lo','new_holm_hi']:
            data[k+col]=float(prec[col])
    data.update(iid=float(n[f]['mean']),bym=float(m[f]['mean']),lo=float(m[f]['q05']),hi=float(m[f]['q95']),p=float(m[f]['p_above']),width=float(m[f]['q95'])-float(m[f]['q05']),eb=float(eb[f]['mean']),score=float(c[f]['contrast']),count=float(pred[f]['expected']),cl=int(pred[f]['lo']),ch=int(pred[f]['hi']))
    rows.append(data)
path=Path('code/atlas.html').read_text(encoding='utf8')
Path('atlas/index.html').write_text(path.replace('/*BUNDLE*/',json.dumps(rows,separators=(',',':'),allow_nan=False)),encoding='utf8')
print('Offline county records',len(rows))

