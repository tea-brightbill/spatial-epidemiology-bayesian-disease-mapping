"""Standard-library verification. No network, installation or model fitting."""
from pathlib import Path
import hashlib,json,csv,math,re,base64,html
if not __debug__:raise RuntimeError('Do not disable assertions')
root=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check_manifest(folder):
    lines=(folder/'MANIFEST.sha256').read_text().splitlines()
    seen=set()
    for line in lines:
        h,f=line.split('  ',1)
        p=folder/f
        assert not Path(f).is_absolute() and '..' not in Path(f).parts and f not in seen and p.resolve().is_relative_to(folder)
        assert not p.is_symlink() and p.is_file() and sha(p)==h,f
        seen.add(f)
    ignored={'.git','__pycache__'}
    if folder==root:ignored.add('private')
    actual={p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file() and not set(p.relative_to(folder).parts)&ignored}
    assert actual==seen|{'MANIFEST.sha256'},actual^seen
    return len(lines)+1
def read(n):
    with (root/'results'/(n+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
def close(a,b,eps=1e-9):
    a=float(a);b=float(b)
    assert a==b or abs(a-b)<eps,(a,b)
def avg(a):return sum(a)/len(a)
def check_precision(areas,local,atlas):
    data=read('precision')
    assert len(data)==200
    run=json.loads((root/'results/precision_run.json').read_text())
    assert run['lock_sha256']==sha(root/'evidence/precision_lock.json')
    assert run['entropy']==812025073 and [v['spawn_key'] for v in run['streams']]==[[0],[1]]
    for s in run['streams']:assert s['batches']==1000 and s['per_batch']==10000 and s['draws']==10000000
    for k,n in [('original',19999),('new',10000000)]:
        raw=[];adj=[]
        for i,(r,a,b) in enumerate(zip(data,areas,local)):
            def field(f):return float(r[k+'_'+f])
            assert all(r[q]==a[q]==b[q] for q in ['period','fips']) and r['name']==a['name'] and r['quadrant']==b['quadrant']
            close(r['local_I'],b['local_I'])
            assert field('B')==n
            L=int(r[k+'_lower_hits']);U=int(r[k+'_upper_hits'])
            assert min(L,U)>=0 and max(L,U)<=n and L+U>=n and L+U-n==field('ties')
            for t,h in [('lower',L),('upper',U)]:
                close(field(t+'_mcse'),math.sqrt(h*(n-h)/n**3),1e-12)
            raw.append(min(1.,(2+2*min(L,U))/(n+1)))
            adj.append(field('holm'))
            close(raw[-1],field('p'),1e-13)
            for q in ['p','holm']:
                assert 0<=field(q+'_lo')<=field(q)<=field(q+'_hi')<=1
            if k=='original':
                close(b['p'],raw[-1]);close(b['holm'],adj[-1])
            else:
                area=atlas[r['fips']]
                key='ab'[i//100]
                for f in ('original_p','new_p','new_holm','new_holm_lo','new_holm_hi'):
                    close(area[key+f],r[f],1e-13)
                close(area[key+'local'],r['local_I'])
                assert area[key+'quad']==r['quadrant']
        bound=0.
        for j,i in enumerate(sorted(range(200),key=lambda i:raw[i])):
            bound=min(1.,max(bound,(200-j)*raw[i]))
            close(adj[i],bound,1e-13)
        assert min(adj)>.05
    assert [(r['period'],r['fips']) for r in data if float(r['new_holm_lo'])<=.05<=float(r['new_holm_hi'])]==[('1974-78','37131')]
    for f,p in [('37131',.05063999493600051),('37155',.07490359250964075)]:
        r=next(t for t in data[:100] if t['fips']==f)
        close(r['new_holm'],p,1e-13)
        close(r['original_holm'],.08)
    log=read('precision_validation')
    assert len(log)==28 and sum(int(x['n']) for x in log)==5400 and all(float(x['max_error'])<=float(x['tolerance']) for x in log)
    print('PASS | original and post-review local calculations, 200 comparisons, 20 million scheduled maps, atlas numerics')

def main():
    count=check_manifest(root)
    for k in ['protocol','forecast','precision']:
        for f,h in json.loads((root/'evidence'/(k+'_lock.json')).read_text())['sha256'].items():
            if not f.startswith('private/'):assert sha(root/f)==h,f
    d=read('design');fips=[r['fips'] for r in d]
    assert list(map(int,fips))==list(range(37001,37200,2))
    v=[float(r['future_births'])/1000 for r in d]
    areas=read('areas')
    z=[int(r['deaths']) for r in areas[100:]]
    adj={f:[] for f in fips}
    for a in read('edges'):
        if a['graph']=='CR85':
            adj[a['a']].append(a['b']);adj[a['b']].append(a['a'])
    assert sum(map(len,adj.values()))==492
    local=read('local')
    assert len(local)==200 and min(float(i['holm']) for i in local)>.05
    for j,(n,total) in enumerate([(329962,667),(422392,836)]):
        rows=areas[j*100:j*100+100]
        assert [r['fips'] for r in rows]==fips
        assert sum(int(r['births']) for r in rows)==n and sum(int(r['deaths']) for r in rows)==total
        res={}
        for r in rows:
            e=int(r['births'])*total/n
            close(r['expected'],e);close(r['smr'],int(r['deaths'])/e)
            res[r['fips']]=(int(r['deaths'])-e)/math.sqrt(e)
        m=avg(list(res.values()))
        lag={i:avg([res[k]-m for k in adj[i]]) for i in fips}
        ss=avg([(q-m)**2 for q in res.values()])
        I=[(res[i]-m)*lag[i]/ss for i in fips]
        g=[a for a in read('global') if a['graph']=='CR85'][j]
        close(avg(I),g['pearson'])
        for i,u in enumerate(I):close(u,local[100*j+i]['local_I'])
    fc=read('forecasts');individual=read('county_scores');summary=read('performance')
    assert len(fc)==len(individual)==1700 and len(summary)==17
    ls={}
    for r in summary:
        key=r['model']
        a=[i for i in fc if i['model']==key]
        b=[i for i in individual if i['model']==key]
        assert [i['fips'] for i in a]==[i['fips'] for i in b]==fips
        logm=[float(i['log_mass']) for i in b];ls[key]=logm
        mu=[float(i['expected']) for i in a]
        err=[(i-j)/u for i,j,u in zip(mu,z,v)]
        close(r['logscore'],avg(logm));close(r['mae'],avg(list(map(abs,err))))
        close(r['rmse'],math.sqrt(avg([q*q for q in err])));close(r['bias'],avg(err))
        close(r['birth_mae'],sum(abs(u-j) for u,j in zip(mu,z))/sum(v))
        close(r['coverage'],avg([int(i['lo'])<=j<=int(i['hi']) for i,j in zip(a,z)]))
        close(r['width'],avg([int(i['hi'])-int(i['lo']) for i in a]))
        close(r['predicted_deaths'],sum(mu))
        close(r['conditional_mae'],avg([abs(q*sum(z)/sum(mu)-j)/u for q,j,u in zip(mu,z,v)]))
        gain=sum(j*math.log(q*sum(v)/sum(mu)/u) if q else -math.inf for q,j,u in zip(mu,z,v) if j>0)/sum(z)
        close(r['allocation_per_death'],gain)
    delta=[a-b for a,b in zip(ls['BYM2'],ls['IID'])]
    for r,x in zip(read('contrast'),delta):close(r['contrast'],x)
    t=json.loads((root/'results/temporal.json').read_text())
    close(t['mean'],avg(delta));close(t['mean'],-.03468634392591844)
    assert sum(i>0 for i in delta)==t['positive']==48
    ch=read('chains')
    assert len(ch)==52 and sum(int(i['draws']) for i in ch)==156000 and all(int(i['divergent'])==0 and float(i['bfmi'])>.3 for i in ch)
    assert all(float(i['rhat'])<1.01 and min(float(i['tail']),float(i['bulk']))>400 for i in read('parameters'))
    rv=read('R_validation')
    assert sum(int(i['n']) for i in rv)==34287 and all(float(i['max_error'])<=float(i['tolerance']) for i in rv)
    assert max(float(i['relative']) for i in read('integration'))<.02
    at=(root/'atlas/index.html').read_text(encoding='utf8')
    bundle=json.loads(at.split('const rows=')[1].split(';\nconst fields=')[0])
    atlas={a['fips']:a for a in bundle}
    assert len(atlas)==100 and sorted(atlas)==fips
    for i,f in enumerate(fips):
        a=atlas[f]
        close(a['score'],delta[i])
        for j,pfx in enumerate('ab'):
            for name in ['deaths','births','rate','expected','smr','pearson','rate_low','rate_high']:close(a[pfx+name],areas[i+j*100][name])
            close(a[pfx+'holm'],local[i+j*100]['holm'])
        for model,k in [('BYM2','bym'),('IID','iid'),('EB','eb')]:
            x=next(q for q in fc if q['model']==model and q['fips']==f)
            close(a[k],x['rate'])
            if model=='BYM2':
                for short,long in [('cl','lo'),('ch','hi'),('count','expected')]:close(a[short],x[long])
        q=next(q for q in read('posterior') if q['model']=='BYM2' and q['fips']==f)
        for short,long in [('lo','q05'),('hi','q95'),('p','p_above')]:close(a[short],q[long])
        close(a['width'],float(q['q95'])-float(q['q05']))
    check_precision(areas,local,atlas)
    web=(root/'report/Study.html').read_text(encoding='utf8')
    images=re.findall('data:image/png;base64,([a-zA-Z0-9+/=]+)',web)
    assert len(images)==10 and web.count('<section id=')==22 and (root/'report/Study.pdf').read_bytes().startswith(b'%PDF')
    for enc,p in zip(images,sorted((root/'figures').glob('*.png'))):assert base64.b64decode(enc)==p.read_bytes()
    for p in list(root.glob('*.md'))+list((root/'docs').glob('*.md')):
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
            if not link.startswith(('https://','#')):assert (p.parent/link.split('#')[0]).exists(),(p,link)
    print('PASS',count,'files including manifest | 100 counties | 17 forecasts | paired mean',avg(delta))
if __name__=='__main__':main()
