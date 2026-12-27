"""Static plates from machine-readable outputs, always in local NAD27 Albers."""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection,LineCollection
from matplotlib.patches import Polygon
from matplotlib.colors import LinearSegmentedColormap,Normalize,TwoSlopeNorm
from matplotlib.lines import Line2D
import numpy as np,pandas as pd,json
R=Path('results')
def read(n):return pd.read_csv(R/(n+'.csv'))
d=read('design');e,l=[a.reset_index(drop=True) for _,a in read('areas').groupby('period',sort=False)]
co=read('contrast');g=read('edges');post=read('posterior')
A=post[post.model=='BYM2'].reset_index(drop=True);N=post[post.model=='IID'].reset_index(drop=True)
art=json.loads((R/'outlines.json').read_text())
navy='#112F46';sea='#00776F';ochre='#AE4E25';grey='#526778';faint='#DDE6EB'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.labelcolor':grey,'text.color':navy,'axes.edgecolor':faint,'xtick.color':grey,'ytick.color':grey,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.titleweight':700,'axes.titlelocation':'left','axes.titlesize':12,'axes.titlepad':7,'axes.grid':False,'figure.facecolor':'white','savefig.facecolor':'white','savefig.dpi':210})
seq=LinearSegmentedColormap.from_list('s',['#F1F5DA','#B1DEBF','#4AB6AD','#107890','#173457'])
div=LinearSegmentedColormap.from_list('d',['#155785','#84BDCE','#F7F5E8','#E7A164','#9C361F'])
def save(fig,name):
    fig.savefig('figures/'+name+'.png',bbox_inches='tight',pad_inches=.10)
    plt.close(fig)
def setup(ax,lab):
    ax.set_aspect('equal');ax.set(xlim=(-501,336),ylim=(-142,195));ax.axis('off');ax.set_title(lab,pad=4)
def draw(ax,values,norm,cmap,lab,bounds=False):
    setup(ax,lab)
    pieces=[];colors=[]
    for i,f in enumerate(d.fips):
        for rings in art[str(f)]:
            pieces.append(Polygon(rings[0]))
            colors.append(cmap(norm(values[i])) if not bounds else '#E6EEF0')
    ax.add_collection(PatchCollection(pieces,facecolors=colors,edgecolors=navy if not bounds else 'white',linewidths=.34))
def bar(fig,ax,norm,cmap,lab,ticks):
    bc=fig.colorbar(mpl.cm.ScalarMappable(norm=norm,cmap=cmap),ax=ax,orientation='horizontal',pad=.06,shrink=.88,aspect=39,ticks=ticks)
    bc.outline.set_visible(False);bc.set_label(lab,fontsize=10)
    bc.ax.tick_params(length=0,labelsize=9)
def pair(name,data):
    fig,axs=plt.subplots(1,2,figsize=(11.1,2.88),gridspec_kw={'wspace':.075})
    for ax,(label,v,lim,cmap,desc,ticks) in zip(axs,data):
        norm=Normalize(*lim)
        draw(ax,np.asarray(v),norm,cmap,label);bar(fig,ax,norm,cmap,desc,ticks)
    save(fig,name)
def chart(ax,title):
    ax.set_title(title);ax.grid(axis='y',color=faint,lw=.7);ax.set_axisbelow(True);ax.tick_params(length=0,pad=5)
def graphs():
    fig,axs=plt.subplots(1,2,figsize=(11.1,2.62),gridspec_kw={'wspace':.08})
    xy=d.set_index('fips')[['X_km','Y_km']]
    for j,(ax,key) in enumerate(zip(axs,['CR85','CC89'])):
        draw(ax,None,None,None,['A   Historical boundaries   /   246 links','B   County seats   /   197 links'][j],True)
        sub=g[g.graph==key]
        segs=[xy.loc[[a,b]].values for a,b in sub[['a','b']].values]
        ax.add_collection(LineCollection(segs,lw=.65,color=sea))
        ax.scatter(*xy.values.T,s=7,c=navy,lw=0,zorder=4)
        if j:
            iso=xy.loc[~xy.index.isin(set(sub.a)|set(sub.b))]
            ax.scatter(*iso.values.T,s=60,facecolors='none',edgecolors=ochre,lw=1.6,zorder=5)
    save(fig,'01_networks')
graphs()
def paired_rate(fname,v1,v2,t1,t2,top,ticks):
    pair(fname,[(label,val,(0,top),seq,'Deaths per 1,000 live births',ticks) for label,val in [(t1,v1),(t2,v2)]])
paired_rate('02_observed',e.rate,l.rate,'A   Observed    /    1974–78','B   Observed    /    1979–84',10,[0,2,4,6,8,10])
fig,axs=plt.subplots(1,2,figsize=(10.7,3.6),gridspec_kw={'wspace':.25})
for j,(ax,area) in enumerate(zip(axs,[e,l])):
    from scipy.stats import poisson
    base=area.deaths.sum()*1000/area.births.sum()
    chart(ax,['A   1974–78','B   1979–84'][j])
    xx=np.geomspace(230,32000,1300)
    lo,hi=poisson.interval(.95,xx*base/1000)
    ax.fill_between(xx,lo*1000/xx,hi*1000/xx,color='#DCEDEA')
    ax.axhline(base,c=sea,lw=1.2)
    outside=(area.deaths<poisson.ppf(.025,area.expected))|(area.deaths>poisson.ppf(.975,area.expected))
    ax.scatter(area.births,area.rate,s=23,facecolors=np.where(outside,ochre,navy),alpha=.85,edgecolors='white',lw=.45,zorder=3)
    ax.set_xscale('log');ax.set(xlim=(225,33500),ylim=(-.4,11),xlabel='Live births  ·  log scale',ylabel='Deaths per 1,000')
    ax.set_xticks([250,1000,5000,20000],['250','1,000','5,000','20,000']);ax.minorticks_off()
save(fig,'03_precision')
pair('04_residuals',[(ttl,dd.pearson,(-7,7),div,'Pearson residual',[-7,-3.5,0,3.5,7]) for ttl,dd in [('A   Early deviations',e),('B   Later deviations',l)]])
fig,axs=plt.subplots(1,2,figsize=(10.8,3.25),gridspec_kw={'wspace':.25})
for j,(ax,est) in enumerate(zip(axs,[read('eb'),A])):
    chart(ax,['A   Gamma–Poisson empirical Bayes','B   Spatial BYM2'][j])
    ax.plot([0,10],[0,10],color=grey,lw=1,ls='--');ax.axhline(e.deaths.sum()*1000/e.births.sum(),c=sea,lw=.9)
    ax.scatter(e.rate,est['mean'],s=13+40*np.sqrt(d.births/d.births.max()),alpha=.75,facecolor=navy,edgecolor='white',lw=.4)
    ax.set(xlim=(-.4,10),ylim=(-.25,10),xlabel='Observed rate',ylabel='Estimated rate')
save(fig,'05_shrinkage')
paired_rate('06_surfaces',N['mean'],A['mean'],'A   Independent county effects','B   BYM2    /    historical boundaries',6,[0,1,2,3,4,5,6])
pair('07_uncertainty',[('A   Posterior uncertainty',A.q95-A.q05,(0,5),seq,'90% interval width per 1,000',[0,1,2,3,4,5]),('B   Probability above the early baseline',A.p_above,(0,1),div,'Posterior probability',[0,.25,.5,.75,1])])
fig,axs=plt.subplots(1,2,figsize=(10.9,3.35),gridspec_kw={'wspace':.23})
chart(axs[0],'A   Raw rates across periods')
axs[0].plot([0,10],[0,10],lw=1,color=grey,ls='--')
axs[0].scatter(e.rate,l.rate,alpha=.8,s=24,c=sea,edgecolors='white',lw=.45)
axs[0].set(xlabel='1974–78 rate',ylabel='1979–84 rate',xlim=(-.35,10),ylim=(-.35,10))
chart(axs[1],'B   Spatial log score minus independent')
ss=np.sort(co.contrast)
axs[1].bar(np.arange(100)+1,ss,width=1,color=np.where(ss>0,sea,ochre))
axs[1].axhline(0,lw=.7,c=navy)
axs[1].set(xlabel='Counties ordered by score difference',ylabel='Difference in nats')
save(fig,'08_transfer')
fig,ax=plt.subplots(figsize=(10.3,3.45))
pm=read('performance')
keys=['Pooled','Jeffreys','EB','IID','BYM2','queen','rook','CC89','tightSD','lowPhi']
vals=pm.set_index('model').loc[keys].logscore
base=vals.IID
chart(ax,'Mean later log score relative to the independent hierarchy')
xx=np.arange(10)
ax.vlines(xx,0,vals-base,color=grey,lw=1.6);ax.scatter(xx,vals-base,c=[sea if k=='BYM2' else navy for k in keys],s=60,zorder=5)
ax.axhline(0,lw=1,color=grey)
ax.set_xticks(xx,['Pooled','Jeffreys','EB','IID','BYM2','Queen','Rook','Seats','Tighter SD','Lower mix'],fontsize=9.5)
ax.set_ylabel('Nats per county')
save(fig,'09_models')
print('Range checks for fixed color scales')
for tag,s,top in [('rate',pd.concat([e.rate,l.rate]),10),('residual',pd.concat([abs(e.pearson),abs(l.pearson)]),7),('posterior',pd.concat([A['mean'],N['mean']]),6),('width',A.q95-A.q05,5)]:print(tag,s.max(),top)

