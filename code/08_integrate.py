"""Independent integration of IID model via adaptive Gaussian quadrature.
Only the design table is needed for the integration. Fetch HMC estimates at comparison.
"""
import numpy as np,pandas as pd
from scipy.special import wrightomega,logsumexp,roots_hermitenorm
from pathlib import Path
D=pd.read_csv('results/design.csv')
x=D.births.values/1000;y=D.deaths.values
def calc(n,step):
    nodes,wt=roots_hermitenorm(n)
    logw=np.log(wt)+nodes**2/2-.5*np.log(2*np.pi)
    # Poisson likelihood times N(alpha,sigma^2), integrated over each county log rate.
    ans=[]
    aa=np.arange(-.4,1.65,step)
    for sd in np.arange(step/2,1.35,step):
        a=aa[:,None];s2=sd**2
        # Solve exact conditional mode using omega + log(omega) = c.
        mode=a+y*s2-wrightomega(a+np.log(s2*x)+y*s2)
        h=1/np.sqrt(1/s2+x*np.exp(mode))
        q=mode[:,:,None]+h[:,:,None]*nodes
        mass=logw+q*y[:,None]-np.exp(q)*x[:,None]-.5*((q-a[:,:,None])/sd)**2
        peak=mass.max(2)
        w=np.exp(mass-peak[:,:,None]);norm=w.sum(2)
        loglik=(np.log(norm*h/sd)+peak).sum(1)
        joint=loglik-.5*(aa/1.5)**2+sd*np.log(.05)
        means=(w*np.exp(q)).sum(2)/norm
        ans.append(np.c_[joint,aa,np.repeat(sd,len(aa)),means])
    tab=np.vstack(ans)
    prob=np.exp(tab[:,0]-logsumexp(tab[:,0]))
    border=(abs(tab[:,1]-.625)>.98)|(tab[:,2]<.04)|(tab[:,2]>1.31)
    return prob@tab[:,1:],prob[border].sum()
if __name__=='__main__':
    for n,step in [(16,.02),(30,.01)]:
        v,tail=calc(n,step)
        print(n,step,v[:2],tail,flush=True)
        np.savetxt('private/index/quadrature'+str(n)+'.txt',v,fmt='%.17g')
    coarse=np.loadtxt('private/index/quadrature16.txt')
    diff=abs(v-coarse)
    m=pd.read_csv('results/parameters.csv');m=m[m.model=='IID']
    sample=pd.read_csv('results/posterior.csv')
    h=np.r_[m['mean'].values[:2],sample[sample.model=='IID']['mean'].values]
    out=pd.DataFrame(dict(parameter=['alpha','sigma']+list(map(str,D.fips)),grid16=coarse,grid30=v,refinement=diff,hmc=h,absolute=abs(v-h),relative=abs(v-h)/v))
    out.to_csv('results/integration.csv',index=False)
    print(out.iloc[:2].to_string(index=False))
    print('Maximum change and relative HMC error',diff.max(),out.relative.max())
    assert diff.max()<.0001 and tail<1e-7 and out.relative.max()<.02
