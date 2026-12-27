"""Temporal scoring only. Verify forecast and design locks first."""
from shared import *
from diagnose import fits
from scipy.stats import poisson,spearmanr
from scipy.special import logsumexp,xlogy
def main():
    check(P/'plan.json');check(P/'forecasts.json')
    late=pd.read_csv(P/'late.csv')
    assert np.array_equal(late.fips,D.fips)
    z=late.held.values
    fc=pd.read_csv(R/'forecasts.csv')
    individual=[];summary=[];chain_scores=[]
    for name,d in fc.groupby('model',sort=False):
        assert np.array_equal(d.fips,D.fips)
        mu=d.expected.values
        if name in models:
            m=np.exp(fits(name)[:,:,-100:])*v
            l=xlogy(z,m)-m-gammaln(z+1)
            mass=logsumexp(l,axis=(0,1))-np.log(m.shape[0]*m.shape[1])
            for i,e in enumerate(l):
                vals=logsumexp(e,axis=0)-np.log(len(e))
                chain_scores.append(dict(model=name,chain=i,logscore=vals.mean()))
        elif name in ['EB','Jeffreys']:
            mass=nbinom.logpmf(z,d['shape'].values,d.gamma_rate.values/(d.gamma_rate.values+v))
        else:mass=poisson.logpmf(z,mu)
        err=(mu-z)/v;cover=(d.lo.values<=z)&(d.hi.values>=z)
        share=mu/mu.sum()
        cond=share*z.sum()
        oracle=(cond-z)/v
        skill=xlogy(z,share/(v/v.sum()))
        for i,f in enumerate(D.fips):
            individual.append(dict(model=name,fips=f,observed=int(z[i]),log_mass=mass[i],rate_error=err[i],covered=int(cover[i]),conditional_error=oracle[i],allocation_log=skill[i]))
        summary.append(dict(model=name,logscore=mass.mean(),mae=np.mean(abs(err)),rmse=np.sqrt(np.mean(err**2)),bias=err.mean(),birth_mae=np.average(abs(err),weights=v),predicted_deaths=mu.sum(),coverage=cover.mean(),width=(d.hi-d.lo).mean(),conditional_mae=np.mean(abs(oracle)),allocation_per_death=skill.sum()/z.sum()))
    csv('performance',summary);csv('county_scores',individual);csv('chain_scores',chain_scores)
    block=D.block.to_numpy()
    scores=pd.DataFrame(individual).pivot(index='fips',columns='model',values='log_mass')
    delta=(scores.BYM2-scores.IID).values
    sums=np.bincount(block,delta)[1:];counts=np.bincount(block)[1:]
    sample=np.random.default_rng(810257).integers(0,10,(10000,10))
    sim=sums[sample].sum(1)/counts[sample].sum(1)
    lower,upper=np.quantile(sim,[.025,.975])
    c=pd.DataFrame(chain_scores).pivot(index='chain',columns='model',values='logscore')
    mcse=np.sqrt((c.BYM2.var()+c.IID.var())/4)
    out=D[['fips','name','block']].copy()
    out['contrast']=delta;out['without_county']=(delta.sum()-delta)/99
    out.to_csv(R/'contrast.csv',index=False)
    csv('blocks',dict(block=np.arange(1,11),n=counts,mean=sums/counts,without=(delta.sum()-sums)/(100-counts)))
    infl=[]
    for label,i in omit.items():
        diff=scores['BYM2_'+label]-scores['IID_'+label]
        infl.append(dict(selection=label,county=D.name[i],fips=D.fips[i],full=diff.mean(),other99=diff.drop(D.fips[i]).mean(),original99=out.without_county[i],omitted_change=diff.iloc[i]-delta[i]))
    csv('influence',infl)
    temporal=dict(early=t,late=z.sum()/v.sum(),relative_change=(z.sum()/v.sum())/t-1,spearman=spearmanr(y/x,z/v).statistic,mean=delta.mean(),mcse=mcse,block_low=lower,block_high=upper,county_low=out.without_county.min(),county_high=out.without_county.max(),positive=int((delta>0).sum()),crude_impossible=int(((y==0)&(z>0)).sum()))
    (R/'temporal.json').write_text(json.dumps(temporal,indent=2))
    print(temporal);print(pd.DataFrame(summary).iloc[:11].round(5).to_string(index=False))
if __name__=='__main__':main()

