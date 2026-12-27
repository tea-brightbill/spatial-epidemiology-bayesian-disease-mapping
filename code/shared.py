"""Training data and binary graph operators. Run from the study root."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.sparse.csgraph import connected_components
from scipy.optimize import minimize_scalar
from scipy.special import gammaln
from scipy.stats import nbinom
import json,hashlib
R=Path('results');P=Path('private/index');F=Path('private/fits')
D=pd.read_csv(R/'design.csv')
edges=pd.read_csv(R/'edges.csv')
x=D.births.values/1000
y=D.deaths.values
v=D.future_births.values/1000
t=y.sum()/x.sum()
def W(key):
    A=np.zeros((100,100))
    ix=dict(zip(D.fips,range(100)))
    for a,b in edges[edges.graph==key][['a','b']].values:
        A[ix[a],ix[b]]=A[ix[b],ix[a]]=1
    return A
def row(key):
    A=W(key)
    return A/np.maximum(1,A.sum(1,keepdims=True))
def components(key):
    A=W(key);n,c=connected_components(A)
    Q=np.diag(A.sum(1))-A
    K=np.zeros_like(Q);scales=[]
    for i in range(n):
        ind=np.where(c==i)[0];idx=np.ix_(ind,ind)
        if len(ind)==1:
            K[idx]=1;scales.append(1.);continue
        B=np.linalg.pinv(Q[idx],hermitian=True,rcond=1e-11)
        g=np.exp(np.log(B.diagonal()).mean());scales.append(g)
        K[idx]=B/g
        assert np.max(abs(K[idx].sum(1)))<1e-8
    h,U=np.linalg.eigh(K)
    assert h.min()>-1e-8
    return np.maximum(h,0),U,K,scales
def eb(a,b):
    m=b.sum()/a.sum()
    def nll(l):
        k=np.exp(l)
        return -nbinom.logpmf(b,k,k/(k+a*m)).sum()
    return np.exp(minimize_scalar(nll,bounds=(-8,14),method='bounded',options={'xatol':1e-9}).x)
omit={'largest':x.argmax(),'smallest':x.argmin(),'outlier':np.argmax(abs((y-t*x)/np.sqrt(t*x)))}
# label -> graph, SD .95 quantile, second beta shape, omitted training index
models={'IID':(None,1,1,-1),'BYM2':('CR85',1,1,-1),'CC89':('CC89',1,1,-1),'queen':('queen',1,1,-1),'rook':('rook',1,1,-1),'tightSD':('CR85',.5,1,-1),'lowPhi':('CR85',1,2,-1)}
for label,i in omit.items():
    for name in ['IID','BYM2']:models[name+'_'+label]=(*models[name][:3],int(i))
def digest(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def check(path):
    data=json.loads(Path(path).read_text())
    for f,h in data['sha256'].items():assert digest(f)==h,f
def csv(name,data):pd.DataFrame(data).to_csv(R/(name+'.csv'),index=False)
def pearson(b,a):
    m=np.atleast_2d(b).sum(1,keepdims=True)*a/a.sum()
    return (b-m)/np.sqrt(m)
def moran(b,A):
    z=b-b.mean(axis=-1,keepdims=True)
    return (z*(z@A.T)).sum(-1)/(z*z).sum(-1)*100/A.sum()

