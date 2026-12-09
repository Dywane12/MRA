from pathlib import Path
from collections import Counter
from itertools import combinations
import textwrap
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).parent
d=pd.read_csv(root/'data/normalized_records.csv')
m=pd.read_csv(root/'data/co_word_matrix.csv',index_col=0)
a=pd.read_csv(root/'data/Scopus_Abstract_Screening.csv')
assert len(d)==43 and d.TC.sum()==446 and len(a)==435
assert list(m.index)==list(m.columns) and np.array_equal(m.values,m.values.T)
terms=lambda x: {s.strip() for s in str(x).split(';') if s.strip() and s!='nan'}
f=Counter(w for x in d.DE for w in terms(x))
pairs=Counter(pair for x in d.DE for pair in combinations(sorted(terms(x)),2))
assert set(f)==set(m.index) and all(f[w]==m.loc[w,w] for w in f)
assert all(m.loc[i,j]==n for (i,j),n in pairs.items()) and np.count_nonzero(np.triu(m.values,1))==len(pairs)
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42})
def save(fig,name):
 fig.savefig(root/'figures'/f'{name}.pdf',bbox_inches='tight',pad_inches=.05);plt.close(fig)
def bars(name,values,label,width=5,wrap=42):
 vals=list(values)[::-1]
 fig,ax=plt.subplots(figsize=(width,max(1.65,.32*len(vals)+.50)))
 names=[textwrap.fill(str(k),wrap) for k,v in vals]
 rect=ax.barh(names,[v for k,v in vals],color='#247782')
 ax.bar_label(rect,padding=3,fontsize=8)
 ax.set_xlim(0,max(v for k,v in vals)*1.17);ax.set_xlabel(label)
 ax.xaxis.get_major_locator().set_params(integer=True)
 save(fig,name)
def top(c,n):return sorted(c.items(),key=lambda z:(-z[1],z[0]))[:n]
bars('screening',[('Direct candidates',43),('Supporting',72),('Excluded',310),('Unresolved',10)],'Records')
bars('types',[('Journal articles',28),('Conference papers',14),('Book chapters',1)],'Records')
bars('citations',[(k,int(v)) for k,v in zip(['Pareja-Blanco (2020)','Weakley (2020)','Shattock (2022)','García-Ramos (2021)','Riscart-López (2021)','Connor (2022)','Pearson (2020)','Cowley (2025)','Gomes (2022)','Zahran (2020)'],sorted(d.TC,reverse=True)[:10])],'Scopus citations')
au=Counter(w for x in d.AU for w in terms(x))
co=Counter(pair for x in d.AU for pair in combinations(sorted(terms(x)),2))
bars('authors',top(au,8),'Papers (full counting)')
bars('coauthors',[(' / '.join(k),v) for k,v in top(co,8)],'Shared papers')
s=Counter(d.SO)
bars('sources',top({k.title():v for k,v in s.items() if v>=2},10),'Papers',wrap=34)
bars('keywords',top(f,10),'Papers')
idx=Counter(w for x in d.ID for w in terms(x))
bars('indexed',top(idx,8),'Papers with indexed term')
ys=list(range(2020,2026))
leaders=[k for k,v in top(f,6)]
fig,ax=plt.subplots(figsize=(5.4,2.4))
for term in leaders:
 ax.plot(ys,[sum(term in terms(x) for x in d.loc[d.PY==y,'DE']) for y in ys],marker='o',label=term)
ax.set_xticks(ys);ax.set_ylabel('Papers');ax.legend(fontsize=7,ncol=2,loc='upper center',bbox_to_anchor=(.5,-.17));save(fig,'trends')
fig,ax=plt.subplots(figsize=(5.4,4.7))
k=[str(w) for w in m.index[m.values.diagonal()>=3]]; z=m.loc[k,k].values.copy(); np.fill_diagonal(z,0)
im=ax.imshow(z,vmin=0,vmax=z.max(),cmap='Blues')
ax.set_xticks(range(len(k)),k,rotation=70,ha='right',fontsize=7);ax.set_yticks(range(len(k)),k,fontsize=7)
for i,j in zip(*z.nonzero()):ax.text(j,i,str(z[i,j]),ha='center',va='center',fontsize=7,color='white' if z[i,j]>=3 else 'black')
fig.colorbar(im,ax=ax,label='Shared papers',shrink=.8);save(fig,'heatmap')
bars('evidence',[('Plan or load decision systems',24),('Within-session adjustment or comparator',11),('Monitoring-guided prescription',8)],'Screened papers')
print('top pairs',top(co,8),'keywords',top(f,10),'trends',{k:[sum(k in terms(x) for x in d.loc[d.PY==y,'DE']) for y in ys] for k in leaders},'affiliations',d.C1.notna().sum(),'sources',len(s),'authors',len(au))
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
ax.set_xticks(cutoffs);ax.set_ylim(0,66);ax.set_xlabel('Minimum papers per keyword')
ax.legend(fontsize=7)
save(fig,'thresholds')
bars('retrieval',[('Query A: broad',435),('Query B: focused',102),('Query A only',333)],'Records')
