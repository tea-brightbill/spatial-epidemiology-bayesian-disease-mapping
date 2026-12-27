"""Rank split diagnostics, prior and posterior checks. No evaluation outcomes."""
from shared import *
from scipy.stats import rankdata,norm
from scipy.fft import rfft,irfft,next_fast_len
def rank(a):
    r=rankdata(a.reshape(-1,a.shape[2]),axis=0)
    return norm.ppf((r-.375)/(len(r)+.25)).reshape(a.shape)
def var(a):
    n=a.shape[1]
    w=a.var(1,ddof=1).mean(0)
    return w,(1-1/n)*w+a.mean(1).var(0,ddof=1)
def rhat(a):
    w,vv=var(a);return np.sqrt(vv/w)
def ess(a):
    m,n,p=a.shape
    w,vv=var(a)
    h=next_fast_len(2*n)
    f=rfft(a-a.mean(1,keepdims=True),n=h,axis=1)
    ac=irfft(np.mean(abs(f)**2,axis=0),n=h,axis=0)[:n]/n
    rho=1-(w-ac)/vv;rho[0]=1
    pair=rho[::2]+rho[1::2]
    seq=np.maximum(0,np.minimum.accumulate(pair,axis=0))
    return m*n/np.maximum(1/np.log10(m*n),2*seq.sum(0)-1)
def diagnostics(a):
    m,n,p=a.shape
    a=a.reshape(m*2,n//2,p)
    z=rank(a);fold=rank(abs(a-np.median(a,axis=(0,1))))
    lo,hi=np.quantile(a,[.05,.95],axis=(0,1))
    return np.maximum(rhat(z),rhat(fold)),ess(z),np.minimum(ess(a<=lo),ess(a>=hi))
def ppc(vals):
    r=pearson(vals,x)
    return {'zero counties':(vals==0).sum(1),'Pearson sum':(r*r).sum(1),'peak absolute residual':abs(r).max(1),'Moran':moran(r,row('CR85'))}
def fits(name):return np.stack([np.load(F/f'{name}_{i}.npz')['out'] for i in range(4)])
def main():
    pars=[];chains=[];rep=[];audit=[];county=[];prior=[];scaling=[]
    for k in ['CR85','queen','rook','CC89']:
        hh,U,K,s=components(k)
        for j,f in enumerate(D.fips):scaling.append(dict(graph=k,fips=f,variance=K[j,j],main_scale=s[0],rank=(hh>1e-9).sum()))
    csv('scaling',scaling)
    for j,(name,(key,u,b,drop)) in enumerate(models.items()):
        a=fits(name);n=a.shape[1]
        off=3 if key else 2
        cols=['alpha','sigma']+(['phi'] if key else [])+['log_'+str(f) for f in D.fips]
        rh,bulk,tail=diagnostics(a)
        flat=a.reshape(-1,a.shape[-1])
        for k,par in enumerate(cols):
            l,m,h=np.quantile(flat[:,k],[.05,.50,.95])
            pars.append(dict(model=name,parameter=par,mean=flat[:,k].mean(),median=m,q05=l,q95=h,sd=flat[:,k].std(ddof=1),mcse_mean_approx=flat[:,k].std(ddof=1)/np.sqrt(bulk[k]),rhat=rh[k],bulk=bulk[k],tail=tail[k]))
        for i in range(4):
            ar=np.load(F/f'{name}_{i}.npz');w=int(ar['warm']);tr=ar['trace'];s=tr[w:];H=s[:,2]
            chains.append(dict(model=name,chain=i,seed=int(ar['seed']),warm=w,draws=n,gradient_error=float(ar['err']),step=s[:,0].mean(),mean_steps=s[:,1].mean(),bfmi=np.mean(np.diff(H)**2)/np.var(H),acceptance=s[:,5].mean(),warm_divergent=sum(abs(tr[:w,3])>1000),divergent=sum(abs(s[:,3])>1000),max_abs_energy_error=max(abs(s[:,3]))))
        z=chains[-4:]
        rec=dict(model=name,max_rhat=rh.max(),min_bulk=bulk.min(),min_tail=tail.min(),min_bfmi=min(c['bfmi'] for c in z),divergent=sum(c['divergent'] for c in z))
        rec['pass_gate']=rec['max_rhat']<1.01 and rec['min_bulk']>400 and rec['min_tail']>400 and rec['min_bfmi']>.3 and rec['divergent']==0
        audit.append(rec);print(name,*[round(x,4) for x in list(rec.values())[1:-1]],rec['pass_gate'],flush=True)
        rates=np.exp(flat[:,off:])
        lo,med,hi=np.quantile(rates,[.05,.5,.95],axis=0)
        for k,f in enumerate(D.fips):
            county.append(dict(model=name,fips=f,omitted=int(D.fips[drop]) if drop>=0 else '',mean=rates[:,k].mean(),q05=lo[k],median=med[k],q95=hi[k],p_above=(rates[:,k]>t).mean()))
        if drop>=0:continue
        gen=np.random.default_rng(8542+j)
        obs=ppc(y[None,:])
        for stat,data in ppc(gen.poisson(rates*x)).items():
            l,m,h=np.quantile(data,[.05,.5,.95])
            rep.append(dict(model=name,statistic=stat,observed=obs[stat][0],q05=l,median=m,q95=h,upper_fraction=(data>=obs[stat][0]).mean()))
        if name in ('BYM2','IID','lowPhi','tightSD'):
            N=20000
            phi=gen.beta(1,b,(N,1)) if key else 0.
            var0=components(key)[2].diagonal() if key else np.ones(100)
            lograte=gen.normal(0,1.5,(N,1))+gen.exponential(u/-np.log(.05),(N,1))*gen.normal(size=(N,100))*np.sqrt((1-phi)+phi*var0)
            # marginal rates only, not spatially joint simulations
            l,m,h=np.exp(np.quantile(lograte,[.025,.5,.975]))
            prior.append(dict(model=name,q025=l,median=m,q975=h,above_1000=np.mean(lograte>np.log(1000))))
    for key,data in [('parameters',pars),('chains',chains),('checks',audit),('replications',rep),('prior',prior),('posterior',county)]:csv(key,data)
    assert all(r['pass_gate'] for r in audit)
if __name__=='__main__': main()

