import json
from pathlib import Path
p=Path(__file__).parent
d=json.loads((p/'analysis.json').read_text())
coords=[[(0,2.1),(1.6,3),(3.3,2.2),(3.3,.75),(1.7,-.08),(0,.55),(1.65,1.42)],[(6,2.1),(7.7,3),(9.35,2.05),(9.3,.4),(6.1,.4)]]
lines=[r'\begin{tikzpicture}[x=1.65cm,y=1.35cm,term/.style={draw,rounded corners,align=center,text width=2.2cm,minimum height=8mm,inner sep=2pt,font=\small}]']
ids={}
for i,grp in enumerate(d['clusters']):
 for j,(k,(x,y)) in enumerate(zip(grp,coords[i])):
  ID=f'n{i}{j}';ids[k]=ID
  col='teal' if i==0 else 'blue'
  label=k.replace('artificial intelligence','artificial\\\\intelligence').replace('performance optimization','performance\\\\optimization').replace('velocity-based training','velocity-based\\\\training').replace('reinforcement learning','reinforcement\\\\learning')
  lines.append(fr'\node[term,fill={col}!10,draw={col}!65!black] ({ID}) at ({x},{y}) {{{label} ({d["freq"][k]})}};')
lines.append(r'\begin{scope}[on background layer]')
for a,b,w in d['edges']:
 if a in ids and b in ids:lines.append(fr'\draw[black!40,line width={.3+w*.30:.2f}pt] ({ids[a]}) -- ({ids[b]});')
lines.extend([r'\end{scope}',r'\end{tikzpicture}'])
(p/'network.tex').write_text('\n'.join(lines)+'\n')
