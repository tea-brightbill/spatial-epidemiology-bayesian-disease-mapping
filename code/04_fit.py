"""Noncentered spectral BYM2. One trajectory uses one reversible leapfrog map."""
from shared import *
from scipy.special import expit
import time,os,sys
F.mkdir(exist_ok=True,parents=True)
check(P/'plan.json')
def target(key,limit,b,drop):
    a=x.copy();d=y.copy()
    if drop>=0:a[drop]=d[drop]=0
    h,U,*_=components(key) if key else (None,None)
    if key:h=h-1
    k=-np.log(.05)/limit
    off=3 if key else 2
    def lp(q):
        alpha,s=q[0],q[1];sig=np.exp(s)
        z=q[off:]
        val=-(alpha**2/2.25+z@z)*.5+s-k*sig
        if key:
            f=expit(q[2]);sq=np.sqrt((1-f)+f*(h+1))
            val-=np.logaddexp(0.,-q[2])+b*np.logaddexp(0.,q[2])
            u=U@(sig*sq*z)
        else:u=sig*z
        eta=alpha+u;mu=a*np.exp(eta);res=d-mu
        val+=d@eta-mu.sum()
        g=np.empty_like(q);g[0]=res.sum()-alpha/2.25;g[1]=res@u+1-k*sig
        if key:
            proj=sig*(res@U)
            g[2]=.5*f*(1-f)*(proj@(z*h/sq))+1-(1+b)*f
            g[off:]=proj*sq-z
        else:g[off:]=sig*res-z
        return val,g,eta
    return lp,off
def sample(name,idx,n=3000,warm=1250,factor=1.,attempt=0):
    start=time.time()
    key,limit,b,drop=models[name]
    lp,off=target(*models[name])
    seed=802369+100*list(models).index(name)+idx+attempt*5000
    gen=np.random.default_rng(seed)
    z0=gen.normal(size=100)
    q=np.r_[np.log(t)+[-.22,.12,.28,-.11][idx],np.log([.18,.38,.61,.26][idx]),([[-1,.4,-.4,1][idx]] if key else []),z0]
    speed=np.r_[.047,.14,([.7] if key else []),np.ones(100)]
    val,g,eta=lp(q)
    J=np.eye(len(q))*1.e-5
    other=np.array([(lp(q+r)[0]-lp(q-r)[0])/2e-5 for r in J])
    err=np.max(abs(other-g)/(1+abs(g)))
    assert err<2e-6,err
    out=np.empty((n,off+100));trace=np.empty((n+warm,6))
    logstep=np.log(.12);smooth=logstep
    for iteration in range(warm+n):
        step=np.clip(np.exp(logstep),.008,.36)
        if iteration==warm:step=np.clip(np.exp(smooth)*factor,.008,.36);logstep=np.log(step)
        m=int(np.ceil(gen.uniform(1.55,4.1)/step))
        jump=speed*step;p=gen.normal(size=len(q))
        H=.5*(p@p)-val
        p+=.5*jump*g
        r=q.copy()
        for j in range(m):
            r+=jump*p
            vv,gg,ee=lp(r)
            if not np.isfinite(vv) or vv<val-1.e5:break
            if j<m-1:p+=jump*gg
        p+=.5*jump*gg
        de=.5*(p@p)-vv-H
        if not np.isfinite(de) or vv<val-1.e5:de=np.inf
        prob=np.exp(min(-de,0.))
        accept=gen.uniform()<prob
        if accept:q,val,g,eta=r,vv,gg,ee
        trace[iteration]=[step,m,H,de,prob,int(accept)]
        if iteration<warm:
            # decreasing gain during warmup only
            logstep=np.log(step)+min(.18,2.8/(iteration+1)**.55)*(prob-.90)
            smooth=logstep if iteration<warm//2 else smooth+.02*(logstep-smooth)
        else:
            out[iteration-warm,:off]=q[:off]
            out[iteration-warm,off:]=eta
    out[:,1]=np.exp(out[:,1])
    if key:out[:,2]=expit(out[:,2])
    fname=F/f'{name}_{idx}.npz'
    tmp=F/f'{name}_{idx}.partial.npz'
    elapsed=time.time()-start
    np.savez(tmp,out=out,trace=trace,warm=warm,err=err,seed=seed,seconds=elapsed)
    os.replace(tmp,fname)
    print(name,idx,round(elapsed,2),round(step,4),np.round(out[:,:off].mean(0),4),round(trace[warm:,4].mean(),3),sum(abs(trace[warm:,3])>1000),flush=True)
if __name__=='__main__':
    np.seterr(over='ignore',invalid='ignore',divide='ignore')
    for name in sys.argv[1:] or models:
        for idx in range(4):
            if not (F/f'{name}_{idx}.npz').exists():sample(name,idx)

