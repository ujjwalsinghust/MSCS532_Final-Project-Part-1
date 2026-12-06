"""Plot recorded benchmark data. Run after benchmark.py. Requires matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parent
rows=list(csv.DictReader((root/'results/summary.csv').open()))
plt.rcParams.update({'font.size':10,'figure.dpi':160})
fig,axes=plt.subplots(1,3,figsize=(10,3.3))
for ax,scenario,title in zip(axes,('fixed_density','fixed_area','clustered'),('Growing area','Fixed area','One crowded cell')):
    data=[r for r in rows if r['scenario']==scenario]
    for method,style,label in [('brute','o-','All pairs'),('grid','s--','Spatial grid')]:
        ax.loglog([int(r['n']) for r in data],[float(r[method+'_median_ms']) for r in data],style,color='black',label=label)
    ax.set_title(title);ax.set_xlabel('Number of points');ax.grid(alpha=.2)
axes[0].set_ylabel('Median time (ms, log scale)');axes[0].legend()
fig.tight_layout();fig.savefig(root/'results/runtime.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(7,3.6))
for scenario,style,label in [('fixed_density','o-','Growing area'),('fixed_area','s--','Fixed area'),('clustered','^:','One crowded cell')]:
    data=[r for r in rows if r['scenario']==scenario]
    ax.loglog([int(r['n']) for r in data],[float(r['grid_candidates_mean']) for r in data],style,color='black',label=label)
ax.set(xlabel='Number of points',ylabel='Grid candidate tests (mean, log scale)');ax.legend();ax.grid(alpha=.2)
fig.tight_layout();fig.savefig(root/'results/candidates.png');plt.close(fig)
fig,ax=plt.subplots(figsize=(6,3.6))
for x in range(-1,4):ax.axvline(x,color='.6',lw=.8)
for y in range(-1,4):ax.axhline(y,color='.6',lw=.8)
from matplotlib.patches import Rectangle,Circle
ax.add_patch(Rectangle((0,0),3,3,facecolor='.92',zorder=-1))
ax.add_patch(Rectangle((1,1),1,1,fill=False,edgecolor='black',lw=2))
ax.add_patch(Circle((1.8,1.5),1,fill=False,ls='--',color='black'))
ax.plot(1.8,1.5,'ko');ax.plot(2.1,1.5,'ks');ax.annotate('Current point',(1.8,1.5),xytext=(-.8,2.5),arrowprops={'arrowstyle':'->'})
ax.annotate('Neighbor across boundary',(2.1,1.5),xytext=(2.3,.1),arrowprops={'arrowstyle':'->'})
ax.set(xlim=(-1,4.6),ylim=(-.3,3.3),aspect='equal');ax.axis('off')
fig.tight_layout();fig.savefig(root/'results/grid_diagram.png');plt.close(fig)
print('Saved runtime.png, candidates.png, and grid_diagram.png in results/')
