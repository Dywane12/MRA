import csv,re,collections,itertools,math,json
from pathlib import Path
C=collections.Counter
root=Path(__file__).parent
rows=list(csv.DictReader((root/'Scopus_Abstract_Screening.csv').open(encoding='utf-8-sig')))
bib=(root/'Scopus_Direct_Candidates.bib').read_text(encoding='utf-8-sig')
alias={'personalised training':'personalized training','velocity based training':'velocity-based training','heart-rate variability':'heart rate variability','hrv':'heart rate variability','rpe':'rating of perceived exertion','iot':'internet of things','ai':'artificial intelligence','deep rl':'deep reinforcement learning'}
def norm(s):return ' '.join(s.casefold().split())
def field(r,k):return (re.search(r'(?im)^\s*'+k+r'\s*=\s*\{(.*)\},?$',r) or [0,''])[1]
g={}
for r in re.split(r'(?m)^@(?=\w+\{)',bib)[1:]:
 id=re.search(r'/publications/(\d+)',r)[1]
 g[id]=(set(alias.get(norm(x),norm(x)) for x in field(r,'author_keywords').split(';') if x.strip()),int(re.search(r'Cited by:\s*(\d+)',r)[1]),field(r,'author'))
D=[r for r in rows if r['abstract_decision']=='include_direct'];assert len(D)==43 and set(g)=={r['id'] for r in D}
freq=C(w for k,_,_ in g.values() for w in k)
def network(threshold):
 nodes=sorted(w for w,n in freq.items() if n>=threshold)
 raw=C(pair for k,_,_ in g.values() for pair in itertools.combinations(sorted(k&set(nodes)),2))
 # Association strength followed by deterministic greedy modularity merges.
 edges={ij:v/(freq[ij[0]]*freq[ij[1]]) for ij,v in raw.items()}
 degree=C()
 for (i,j),v in edges.items():degree[i]+=v;degree[j]+=v
 m=sum(edges.values())
 parts=[{n} for n in nodes if degree[n]]
 while m:
  best=(1e-12,None)
  for i,j in itertools.combinations(range(len(parts)),2):
   a,b=parts[i],parts[j]
   w=sum(edges.get(tuple(sorted((u,v))),0) for u in a for v in b)
   delta=w/m-sum(degree[u] for u in a)*sum(degree[v] for v in b)/(2*m*m)
   if delta>best[0]:best=(delta,(i,j))
  if best[1] is None:break
  i,j=best[1];parts[i]|=parts.pop(j)
 parts.sort(key=lambda a:(-len(a),sorted(a)))
 return nodes,raw,edges,parts
for t in (2,3,4):
 n,r,e,p=network(t);print(t,len(n),len(e),sum(len(x) for x in p),[sorted(x) for x in p])
n,r,e,p=network(3)
print(freq.most_common(16));print('categories',C(x['direct_category'] for x in D))
for group in p:
 print('group',len(group),sum(bool(group & k) for k,_,_ in g.values()))
print('top edges',r.most_common(15))
print('coverage',sum(bool(k&set(n)) for k,_,_ in g.values()), 'total keywords',len(freq))
print('med',sorted(c for _,c,_ in g.values())[21])
with (root/'thesaurus.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['variant','preferred']);w.writerows(alias.items())
with (root/'keyword_edges.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['term1','term2','shared_papers','association_strength']);w.writerows([(*ij,r[ij],v) for ij,v in sorted(e.items())])
with (root/'keyword_clusters.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['keyword','papers','cluster']);w.writerows((v,freq[v],next((i for i,x in enumerate(p,1) if v in x),0)) for v in n)
(root/'analysis.json').write_text(json.dumps({'freq':dict(freq),'nodes':n,'edges':[[*ij,r[ij]] for ij in e],'clusters':[sorted(x) for x in p]},indent=2))
