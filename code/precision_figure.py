"""Only the supplementary precision plate. The nine accepted figures stay intact."""
from pathlib import Path
import csv
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':'#112F46',
                     'axes.labelcolor':'#445969','xtick.color':'#445969','ytick.color':'#112F46',
                     'axes.spines.top':False,'axes.spines.left':False,'axes.spines.right':False,
                     'axes.spines.bottom':False,'axes.titleweight':'bold','axes.titlesize':11.5})
with Path('results/precision.csv').open() as f:records=list(csv.DictReader(f))
cases=[next(row for row in records if row['name']==name and row['period']=='1974-78')
       for name in ('Northampton','Robeson')]
fig,axes=plt.subplots(1,2,figsize=(11,2.75),gridspec_kw={'wspace':.48})
for ax,key,theme,title,limits,ticks in zip(axes,['original','new'],['#43596b','#006f67'],
     ['A    Original   /   19,999 maps','B    Supplement   /   10 million maps'],
     [(0,.35),(.04,.09)],[[0,.05,.10,.15,.20,.25,.30,.35],[.04,.05,.06,.07,.08,.09]]):
    ax.set_title(title,loc='left',pad=14)
    ax.set(xlim=limits,ylim=(-.56,1.58),xticks=ticks,yticks=[1,0],yticklabels=[r['name'] for r in cases])
    ax.xaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    ax.set_xlabel('Holm-adjusted probability',labelpad=6)
    ax.tick_params(length=0,pad=6)
    ax.set_axisbelow(True);ax.grid(axis='x',color='#dee7eb',lw=.8)
    ax.axvline(.05,ls=(0,(3,2)),color='#a1421c',lw=1.55)
    for y,r in zip([1,0],cases):
        low,value,high=[float(r[key+'_holm'+end]) for end in ['_lo','','_hi']]
        assert low<=value<=high and low>=limits[0] and high<=limits[1]
        ax.hlines(y,low,high,color=theme,lw=2.3)
        ax.vlines([low,high],y-.08,y+.08,color=theme,lw=1.6)
        ax.scatter([value],[y],s=68,color=theme,edgecolors='white',linewidths=.8,zorder=4)
        ax.text(value,y+.18,f'{value:.5f}',weight='bold',ha='center',va='bottom',color=theme,fontsize=10.5,bbox=dict(facecolor='white',edgecolor='none',pad=1.2))
fig.savefig('figures/10_precision.png',dpi=220,bbox_inches='tight',pad_inches=.10)
print('Created supplementary figure with independent labeled scales.')
