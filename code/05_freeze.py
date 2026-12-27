"""Compute fixed forecasts and count intervals without loading later deaths."""
from shared import *
from diagnose import fits
from scipy.stats import gamma,poisson
from scipy.special import pdtr
import importlib,sys
def mixture_quantile(m,p):
    lo=np.full(100,-1);hi=np.ceil(m.max(0)+12*np.sqrt(1+m.max(0))+30).astype(int)
    while np.max(hi-lo)>1:
        mid=(hi+lo)//2
        ge=pdtr(mid,m).mean(0)>=p
        hi=np.where(ge,mid,hi);lo=np.where(ge,lo,mid)
    return hi
def main():
    check(P/'plan.json')
    gates=pd.read_csv(R/'checks.csv')
    assert list(gates.model)==list(models) and (gates.pass_gate==True).all()
    preds=[]
    k=eb(x,y)
    for name in ['Pooled','Crude','Jeffreys','EB']+list(models):
        a,b=np.full(100,np.nan),np.full(100,np.nan)
        if name in ['Pooled','Crude']:
            theta=np.repeat(t,100) if name=='Pooled' else y/x
            l,h=poisson.interval(.90,theta*v)
        elif name in ['Jeffreys','EB']:
            a,b=(y+.5,x) if name=='Jeffreys' else (y+k,x+k/t)
            theta=a/b
            l,h=nbinom.interval(.90,a,b/(v+b))
        else:
            rates=np.exp(fits(name)[:,:,-100:].reshape(-1,100))
            theta=rates.mean(0)
            l,h=[mixture_quantile(rates*v,p) for p in (.05,.95)]
        for i,f in enumerate(D.fips):
            preds.append(dict(model=name,fips=f,rate=theta[i],expected=theta[i]*v[i],lo=int(l[i]),hi=int(h[i]),shape=a[i],gamma_rate=b[i]))
    csv('forecasts',preds)
    print('EB shape',k,'baseline',t,'omissions',[(i,D.name[j]) for i,j in omit.items()])
    paths=['private/index/plan.json','results/forecasts.csv','results/checks.csv','results/posterior.csv','results/chains.csv','results/parameters.csv','results/replications.csv','code/shared.py','code/04_fit.py','code/diagnose.py','code/05_freeze.py','code/06_score.py']+[f'private/fits/{name}_{i}.npz' for name in models for i in range(4)]
    importlib.import_module('03_plan').stamp(paths,P/'forecasts.json')
if __name__=='__main__':main()

