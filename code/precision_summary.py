"""Post-review precision estimates for the fixed 200-test family."""
from precision import *
from scipy.stats import beta
import scipy
def holm(a):
    ix=np.argsort(a,kind='stable')
    out=np.empty_like(a)
    out[ix]=np.minimum(1,np.maximum.accumulate(a[ix]*np.arange(len(a),0,-1)))
    return out
def cp(h,n,error):
    a=error/2
    lo=beta.ppf(a,np.maximum(h,1),n-h+1)
    hi=beta.isf(a,h+1,np.maximum(1,n-h))
    return np.where(h==0,0,lo),np.where(h==n,1,hi)
def twice(a):return np.minimum(1,2*np.min(a,axis=0))
def estimate(h,n,prefix):
    assert h.shape==(2,200) and np.all((h>=0)&(h<=n)) and np.all(h.sum(0)>=n)
    prob=h/n
    mc=np.sqrt(prob*(1-prob)/n)
    p=twice((h+1)/(n+1))
    pair=cp(h,n,.05/2)
    family=cp(h,n,.05/400)
    vals=dict(B=np.full(200,n),lower_hits=h[0],upper_hits=h[1],ties=h.sum(0)-n,
        lower_mcse=mc[0],upper_mcse=mc[1],p=p,holm=holm(p),p_lo=twice(pair[0]),p_hi=twice(pair[1]),
        holm_lo=holm(twice(family[0])),holm_hi=holm(twice(family[1])))
    return {prefix+'_'+k:v for k,v in vals.items()}
def main():
    seal=check()
    arrays=[];log=[];batches=[]
    for j in [0,1]:
        with np.load(P/f'window{j}.npz',allow_pickle=False) as d:
            h=d['hits']
            assert d['lock'].item()==seal and int(d['period'])==j
            assert int(d['batches'])==N//SIZE and h.shape==(N//SIZE,2,100)
            assert sha_bytes(h)==str(d['digest'])
            assert np.all((h>=0)&(h<=SIZE)) and np.all(h.sum(1)>=SIZE)
            arrays.append(h.sum(0))
            batches.append(h)
            log.append(dict(period=PERIODS[j],draws=N,batches=N//SIZE,per_batch=SIZE,spawn_key=[j],
                            counts_sha256=sha_bytes(h),end_state_sha256=hashlib.sha256(str(d['state']).encode()).hexdigest()))
    # Original deterministic replay only. No extension or pooling of either stream.
    replay=[];out=[]
    for j in [0,1]:
        fields,truth,count=setup(j)
        replay.append(count(np.random.Generator(np.random.PCG64(898173+j)),19999))
        for r,t in zip(fields,truth):
            out.append(dict(period=t['period'],fips=t['fips'],name=r['name'],quadrant=t['quadrant'],local_I=t['local_I']))
    original=estimate(np.hstack(replay),19999,'original')
    new=estimate(np.hstack(arrays),N,'new')
    for metric in ['p','holm']:
        expected=[float(a[metric]) for a in rows('local')]
        assert np.allclose(original['original_'+metric],expected,rtol=0,atol=1e-14)
    for key,col in {**original,**new}.items():
        for a,val in zip(out,col):a[key]=val.item()
    with (R/'precision.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
    summary=dict(lock_sha256=seal,numpy=np.__version__,scipy=scipy.__version__,entropy=ENTROPY,
                 original_replay_seeds=[898173,898174],tests=200,streams=log)
    (R/'precision_run.json').write_text(json.dumps(summary,indent=2))
    # Exact integer input for the independent R verifier, little endian in batch/tail/county order.
    np.stack(batches).astype('<i4').tofile(P/'batch_counts.bin')
    np.stack(replay).astype('<i4').tofile(P/'original_counts.bin')
    for j in [0,1]:
        rr=sorted(out[j*100:(j+1)*100],key=lambda r:r['new_p'])
        print(PERIODS[j],len(rr),'new Holm <= .05',sum(r['new_holm']<=.05 for r in rr))
        for r in rr[:4]:print(r['name'],*[r[k] for k in ['original_lower_hits','original_upper_hits','new_lower_hits','new_upper_hits']],*[round(r[k],8) for k in ['original_p','original_holm','new_p','new_holm','new_p_lo','new_p_hi','new_holm_lo','new_holm_hi']])
    for r in out:
        if r['name'] in ('Northampton','Robeson'):print(r)
if __name__=='__main__':main()
