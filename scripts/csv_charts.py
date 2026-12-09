from pathlib import Path
from collections import Counter
from itertools import combinations
import textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def build(output, payload, data):
 output.mkdir(parents=True, exist_ok=True)
 raw, direct, f, pairs, idx, au, sources, a_only, b_count, bf, be = payload
 k_all=sorted(f)
 m=pd.DataFrame([[f[i] if i==j else pairs[tuple(sorted((i,j)))] for j in k_all] for i in k_all],
                index=k_all,columns=k_all)
 plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
 def save(fig,name):
  fig.savefig(output/f'{name}.pdf',bbox_inches='tight',pad_inches=.05);plt.close(fig)
 def bars(name,values,label,width=5,wrap=42):
  vals=list(values)[::-1]
  fig,ax=plt.subplots(figsize=(width,max(1.65,.32*len(vals)+.50)))
  names=[textwrap.fill(str(k),wrap) for k,v in vals]
  rect=ax.barh(names,[v for k,v in vals],color='#247782')
  ax.bar_label(rect,padding=3,fontsize=8)
  ax.set_xlim(0,max(1,max(v for k,v in vals))*1.17);ax.set_xlabel(label)
  ax.xaxis.get_major_locator().set_params(integer=True)
  save(fig,name)
 def top(c,n):return sorted(c.items(),key=lambda z:(-z[1],z[0]))[:n]
 states=Counter()
 for pool in raw['screening'].values():
  states.update(pool)
 bars('screening',[(label,count) for label,count in [
  ('Direct candidates',states['include_direct']),('Supporting',states['include_supporting']),
  ('Excluded',states['exclude_topic']+states['exclude_publication_scope']),
  ('Unresolved',states['full_text_needed']),('Unscreened',states['unscreened'])] if count],'Records')
 bars('types',top(raw['types'],8),'Records')
 cited=sorted(direct,key=lambda row:(-row['cited'],row['Title']))
 bars('citations',[(f"{(row['labels'] or [row['Title']])[0]} ({row['year']})",row['cited']) for row in cited[:10]],'Scopus citations')
 co=Counter(pair for row in direct for pair in combinations(sorted(set(row['labels'])),2))
 if au: bars('authors',top(au,8),'Papers (full counting)')
 if co: bars('coauthors',[(' / '.join(k),v) for k,v in top(co,8)],'Shared papers')
 bars('sources',top({k.title():v for k,v in sources.items() if v>=2} or sources,10),'Papers',wrap=34)
 bars('keywords',top(f,10),'Papers')
 if idx: bars('indexed',top(idx,8),'Papers with indexed term')
 ys=list(map(int,raw['years']))
 leaders=[k for k,v in top(f,6)]
 fig,ax=plt.subplots(figsize=(5.4,2.4))
 for term in leaders:
  ax.plot(ys,[raw['keyword_trends'][term][str(y)] for y in ys],marker='o',label=term)
 ax.set_xticks(ys);ax.set_ylabel('Papers');ax.legend(fontsize=7,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.17));save(fig,'trends')
 fig,ax=plt.subplots(figsize=(5.4,4.7))
 if any(n>=3 for n in f.values()):
  k=[str(w) for w in m.index[m.values.diagonal()>=3]]; z=m.loc[k,k].values.copy(); np.fill_diagonal(z,0)
  im=ax.imshow(z,vmin=0,vmax=max(1,z.max()),cmap='Blues')
  ax.set_xticks(range(len(k)),k,rotation=70,ha='right',fontsize=7);ax.set_yticks(range(len(k)),k,fontsize=7)
  for i,j in zip(*z.nonzero()):ax.text(j,i,str(z[i,j]),ha='center',va='center',fontsize=7,color='white' if z[i,j]>=3 else 'black')
  fig.colorbar(im,ax=ax,label='Shared papers',shrink=.8);save(fig,'heatmap')
 if raw['categories']: bars('evidence',top(raw['categories'],10),'Screened papers', wrap=38)
 cutoffs=[2,3,4]
 series={'Qualifying terms':[],'Linked terms':[],'Edges':[]}
 for t in cutoffs:
  ix=np.where(m.values.diagonal()>=t)[0]
  b=m.values[np.ix_(ix,ix)]
  series['Qualifying terms'].append(len(ix))
  series['Linked terms'].append(int(sum(b.sum(1)>b.diagonal())))
  series['Edges'].append(np.count_nonzero(np.triu(b,1)))
 fig,ax=plt.subplots(figsize=(5.4,2.4))
 for j,(label,vals) in enumerate(series.items()):
  rect=ax.bar(np.array(cutoffs)+(j-1)*.23,vals,.23,label=label)
  ax.bar_label(rect,fontsize=7)
 ax.set_xticks(cutoffs);ax.set_ylim(0,max(1,max(max(v) for v in series.values()))*1.22);ax.set_xlabel('Minimum papers per keyword')
 ax.legend(fontsize=7)
 save(fig,'thresholds')
 bars('retrieval',[('Query A: broad',a_only+b_count),('Query B: focused',b_count),('Query A only',a_only)],'Records')
 fig,ax=plt.subplots(figsize=(6,3))
 x=np.arange(len(ys))
 for j,label in enumerate(('Direct','Supporting')):
  ax.bar(x+(j-.5)*.35,[raw['years'][str(y)][j] for y in ys],.35,label=label)
 ax.set_xticks(x,ys);ax.set_ylabel('Records');ax.legend()
 save(fig,'publication_years')

 def map_chart(name,freq,counts,minimum):
  from reproduce import network
  keep=dict(top({w:n for w,n in freq.items() if n>=minimum},28))
  if not keep:
   return
  keys=sorted(keep); ixs={w:i for i,w in enumerate(keys)}
  edges={(a,b):n for (a,b),n in counts.items() if a in keep and b in keep}
  comm=network(keep,edges,minimum)['clusters']
  group={w:j for j,part in enumerate(comm) for w in part}
  fig,ax=plt.subplots(figsize=(9,7))
  angle=np.linspace(0,2*np.pi,len(keys),endpoint=False)
  xy=np.column_stack((np.cos(angle),np.sin(angle)))
  A=np.zeros((len(keys),len(keys)))
  for (a,b),n in edges.items():
   i,j=ixs[a],ixs[b]
   A[i,j]=A[j,i]=np.sqrt(n)
  # Deterministic force-directed layout: repulsion and weighted attraction.
  for step in range(160):
   delta=xy[:,None,:]-xy[None,:,:]
   dist2=np.maximum((delta**2).sum(axis=-1),.01)
   force=((.032/dist2-.045*A)*np.sqrt(dist2))[:,:,None]*delta/np.sqrt(dist2)[:,:,None]
   xy+=np.clip(force.sum(axis=1)-.12*xy,-.10,.10)*(.65-.0035*step)
  colors=plt.get_cmap('tab10')
  for (a,b),n in edges.items():
   ax.plot(*xy[[ixs[a],ixs[b]]].T,color='#78909C',linewidth=.45+.20*n,alpha=.27,zorder=1)
  for j,w in enumerate(keys):
   x,y=xy[j]
   ax.scatter(x,y,s=24+10*keep[w],color=colors(group[w]%10) if w in group else '#AAAAAA',zorder=2)
   ax.annotate(w,(x,y),xytext=(4,4),textcoords='offset points',fontsize=7,zorder=3)
  ax.margins(.18); ax.axis('off')
  ax.set_title(f'Author keyword network (minimum {minimum} papers, up to 28 terms)',loc='left')
  save(fig,name)
 map_chart('keyword_network_direct',f,pairs,2)
 map_chart('keyword_network_broad',bf,be,3)
