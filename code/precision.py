"""Post-review precision runs. No statistical results printed while sampling."""
from pathlib import Path
import json,csv,hashlib,sys,time,os
import numpy as np
R=Path('results')
P=Path('private/precision')
N=10_000_000
SIZE=10_000
ENTROPY=812025073
PERIODS=('1974-78','1979-84')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(n):
    with (R/(n+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
def graph():
    ids=[d['fips'] for d in rows('design')]
    assert list(map(int,ids))==list(range(37001,37200,2))
    W=np.zeros((100,100))
    for e in rows('edges'):
        if e['graph']=='CR85':
            i=ids.index(e['a']);j=ids.index(e['b'])
            assert i<j and W[i,j]==0
            W[i,j]=W[j,i]=1
    assert W.sum()==492 and W.sum(1).min()>0
    return ids,W/W.sum(1,keepdims=True)
def setup(j):
    ids,W=graph()
    group=[a for a in rows('areas') if a['period']==PERIODS[j]]
    truth=[a for a in rows('local') if a['period']==PERIODS[j]]
    assert ids==[a['fips'] for a in group]==[a['fips'] for a in truth]
    births=np.array([float(a['births']) for a in group])/1000
    obs=np.array([int(a['deaths']) for a in group])
    total=int(obs.sum())
    assert total==(667,836)[j]
    expected=total*births/births.sum()
    root=np.sqrt(expected)
    def local(counts):
        z=(counts-expected)/root
        z-=z.mean(1,keepdims=True)
        return z*(z@W.T)/(z*z).mean(1,keepdims=True)
    observed=local(obs[None,:])[0]
    assert max(abs(observed-[float(a['local_I']) for a in truth]))<1e-12
    def count(gen,n):
        samples=gen.multinomial(total,births/births.sum(),size=n)
        assert np.all(samples.sum(1)==total)
        I=local(samples)
        assert np.isfinite(I).all()
        return np.stack([(I<=observed+1e-12).sum(0,dtype=np.int64),
                         (I>=observed-1e-12).sum(0,dtype=np.int64)])
    return group,truth,count
def check():
    if not __debug__:raise RuntimeError('Assertions required')
    lock=Path('evidence/precision_lock.json')
    for path,h in json.loads(lock.read_text())['sha256'].items():
        assert sha(path)==h,path
    return sha(lock)
def run(j):
    assert j in (0,1)
    fingerprint=check()
    P.mkdir(parents=True,exist_ok=True)
    dest=P/f'window{j}.npz'
    tmp=P/f'window{j}.partial.npz'
    group,truth,count=setup(j)
    gen=np.random.Generator(np.random.PCG64(np.random.SeedSequence(ENTROPY,spawn_key=(j,))))
    table=np.zeros((N//SIZE,2,100),dtype=np.int64)
    k=0;elapsed=0.;cpu=0.
    if dest.exists():
        with np.load(dest,allow_pickle=False) as data:
            assert str(data['lock'])==fingerprint and int(data['period'])==j
            k=int(data['batches'])
            assert 0<=k<=len(table) and data['hits'].shape==table[:k].shape
            table[:k]=data['hits']
            assert sha_bytes(table[:k])==str(data['digest'])
            gen.bit_generator.state=json.loads(str(data['state']))
            elapsed=float(data['seconds']);cpu=float(data['cpu'])
    start=time.perf_counter();clock=time.process_time()
    print('Stream',j,'start maps',k*SIZE,flush=True)
    for i in range(k,len(table)):
        table[i]=count(gen,SIZE)
        assert np.all(table[i].sum(0)>=SIZE)
        if (i+1)%25==0:
            segment=table[:i+1]
            np.savez(tmp,period=j,lock=fingerprint,batches=i+1,hits=segment,
                     state=json.dumps(gen.bit_generator.state),digest=sha_bytes(segment),
                     seconds=elapsed+time.perf_counter()-start,cpu=cpu+time.process_time()-clock)
            os.replace(tmp,dest)
            if (i+1)%100==0:print('Stream',j,'maps',(i+1)*SIZE,flush=True)
    print('Complete',j,N,flush=True)
def sha_bytes(a):return hashlib.sha256(a.tobytes()).hexdigest()
if __name__=='__main__':run(int(sys.argv[1]))
