"""Fixed-total spatial reference distributions and descriptive estimates."""
from shared import *
from scipy.stats import chi2,gamma
def holm(values):
    order=np.argsort(values)
    return np.minimum(1,np.maximum.accumulate(values[order]*np.arange(len(order),0,-1)))[np.argsort(order)]
def local(z,A):
    z=z-z.mean(1,keepdims=True)
    lag=z@A.T
    return z*lag/(z*z).mean(1,keepdims=True),z,lag
def tail(obs,ref):
    return (1+(ref>=obs-1e-12).sum(0))/(len(ref)+1)
def main():
    check(P/'forecasts.json');check(P/'plan.json')
    B=19999
    global_rows=[];local_rows=[];data=[];desc=[];quart=[]
    bins=pd.qcut(D.births,4,labels=False).values+1
    f=pd.read_csv(R/'forecasts.csv');ebm=f[f.model=='EB']
    for j,(label,a,b) in enumerate([('1974-78',x,y),('1979-84',v,pd.read_csv(P/'late.csv').held.values)]):
        base=b.sum()/a.sum()
        m=a*base;r=pearson(b,a)
        k=eb(a,b)
        sim=np.random.default_rng(898173+j)
        deaths=sim.multinomial(int(b.sum()),a/a.sum(),size=B)
        alt=sim.negative_binomial(k,k/(m+k),size=(B,100))
        assert (alt.sum(1)>0).all()
        pr=pearson(deaths,a);gpr=pearson(alt,a)
        for graph in ['CR85','CC89','queen','rook']:
            A=row(graph)
            obs=moran(r,A)[0]
            ref=moran(pr,A)
            other=moran(gpr,A)
            simple=moran(b/a,A)
            raw=moran(deaths/a,A)
            p=tail(obs,ref);ep=tail(obs,other)
            global_rows.append(dict(period=label,graph=graph,raw=simple,raw_p=tail(simple,raw),pearson=obs,p=p,mcse=np.sqrt(p*(1-p)/B),null025=np.quantile(ref,.025),null975=np.quantile(ref,.975),iid_p=ep,iid_mcse=np.sqrt(ep*(1-ep)/B),iid025=np.quantile(other,.025),iid975=np.quantile(other,.975)))
            if graph!='CR85':continue
            li,z,lag=local(r,A);draw=local(pr,A)[0]
            assert abs(li.mean()-obs)<1.e-11
            pl=np.minimum(1,2*np.minimum(tail(li,draw),tail(-li,-draw)))
            for i,fips in enumerate(D.fips):
                quad=('H' if z[0,i]>0 else 'L')+('H' if lag[0,i]>0 else 'L')
                local_rows.append(dict(period=label,fips=fips,centered=z[0,i],lag=lag[0,i],quadrant=quad,local_I=li[0,i],p=pl[i]))
        low=chi2.ppf(.025,2*np.maximum(b,1))/2*(b>0)
        upper=chi2.ppf(.975,2*b+2)/2
        for i,fips in enumerate(D.fips):
            data.append(dict(period=label,fips=fips,name=D.name[i],births=int(round(1000*a[i])),deaths=int(b[i]),rate=b[i]/a[i],rate_low=low[i]/a[i],rate_high=upper[i]/a[i],expected=m[i],smr=b[i]/m[i],smr_low=low[i]/m[i],smr_high=upper[i]/m[i],pearson=r[0,i],training_quartile=bins[i]))
        desc.append(dict(period=label,births=round(1000*a.sum()),deaths=int(b.sum()),base=base,zeros=int((b==0).sum()),below5=int((m<5).sum()),bmin=round(a.min()*1000),bmax=round(a.max()*1000),min_rate=min(b/a),median_rate=np.median(b/a),max_rate=max(b/a),pearson_dispersion=np.sum(r*r)/99,eb_shape=k))
        for g in range(1,5):
            ix=bins==g;rates=b[ix]/a[ix]
            quart.append(dict(period=label,group=g,n=sum(ix),min_train=round(x[ix].min()*1000),max_train=round(x[ix].max()*1000),zeros=int(sum(b[ix]==0)),aggregate=b[ix].sum()/a[ix].sum(),sd=rates.std(ddof=1),noise_sd=np.sqrt(np.mean(base/a[ix])),mean_width=np.mean((upper-low)[ix]/a[ix])))
    G=pd.DataFrame(global_rows);ix=G.graph=='CR85';G.loc[ix,'holm']=holm(G.loc[ix,'p'].values)
    L=pd.DataFrame(local_rows);L['holm']=holm(L.p.values)
    csv('global',G);csv('local',L);csv('areas',data);csv('periods',desc);csv('quartiles',quart)
    shape=ebm['shape'].values;rate=ebm.gamma_rate.values
    csv('eb',dict(fips=D.fips,prior_shape=shape-y,own_weight=x/rate,mean=shape/rate,lo=gamma.ppf(.05,shape,scale=1/rate),hi=gamma.ppf(.95,shape,scale=1/rate)))
    print(pd.DataFrame(desc).to_string(index=False));print(G.round(5).to_string(index=False))
    print(L.groupby('period')[['p','holm']].min());print(pd.DataFrame(quart).round(3).to_string(index=False))
if __name__=='__main__':main()

