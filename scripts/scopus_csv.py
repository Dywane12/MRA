"""Read the Scopus CSV metadata and apply archived screening decisions."""
import hashlib
import json
import re
from collections import Counter
from itertools import combinations
from pathlib import Path
from reproduce import indicators, norm, read

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {'Title', 'Year', 'Source title', 'Cited by', 'Author Keywords',
          'Index Keywords', 'Document Type'}

def parse(path):
    records = {}
    rows = read(path)
    if not rows:
        raise ValueError(f'{path}: export is empty')
    missing = FIELDS - rows[0].keys()
    if missing:
        raise ValueError(f'{path}: missing columns: {", ".join(sorted(missing))}')
    if not ({'Authors','Author full names'} & rows[0].keys()):
        raise ValueError(f'{path}: export Authors and Author full names')
    for row in rows:
        eid = re.fullmatch(r'2-s2\.0-(\d+)', (row.get('EID') or '').strip(), re.I)
        link = re.search(r'/publications/(\d+)',row.get('Link') or '')
        if eid and link and eid[1] != link[1]:
            raise ValueError(f'{path}: EID and Link disagree')
        if not (eid or link):
            raise ValueError(f'{path}: an entry has no Scopus identifier; export EID or Link')
        pid = (eid or link)[1]
        if pid in records:
            raise ValueError(f'{path}: duplicate Scopus identifier {pid}')
        try:
            row['cited'] = int(row['Cited by'].strip())
            row['year'] = int(row['Year'].strip())
        except (ValueError, AttributeError) as e:
            raise ValueError(f'{path}: missing or invalid citation count/year for {pid}') from e
        records[pid] = row
    return records

def author_labels(row):
    raw = row.get('Authors') or ''
    if raw.strip():
        tokens = raw.split(';') if ';' in raw else re.split(r',\s*(?=\S)',raw)
        # Standard Scopus CSV usually separates authors with semicolons.
        # Some exports use "Surname, I., Surname, I." instead.
        if ';' not in raw and len(tokens)>1 and len(tokens)%2==0 and all(
                re.fullmatch(r'(?:[\w-]\.\s*)+', t) for t in tokens[1::2]):
            tokens=[' '.join(tokens[i:i+2]) for i in range(0,len(tokens),2)]
        labels=[' '.join(t.replace('.','').replace(',',' ').split()).upper() for t in tokens]
        if any(labels):
            return [x for x in labels if x]
    tokens = (row.get('Author full names') or '').split(';')
    labels=[]
    for token in tokens:
        token=re.sub(r'\s*\(\d+\)\s*$', '', token.strip())
        if not token:
            continue
        surname,sep,given=token.partition(',')
        initials=''.join(w[0] for w in re.findall(r'[^\W\d_]+',given))
        labels.append(' '.join((surname.strip(),initials)).strip().upper())
    return labels

def extract_csv(query_a,query_b):
    a,b=map(parse,(query_a,query_b))
    if not set(b)<=set(a):
        raise ValueError(f'Query B has {len(set(b)-set(a))} records absent from A; check the filters and export dates')
    historical=json.loads((ROOT/'data/reference/screening_decisions.json').read_text(encoding='utf-8'))
    alias={r['variant']:r['preferred'] for r in read(ROOT/'data/thesaurus.csv')}
    def topics(s):
        return {alias.get(norm(w),norm(w)) for w in s.split(';') if norm(w)}
    pools={'refined':Counter(),'broader-only':Counter()}
    categories=Counter()
    direct,support=[],[]
    for pid,row in a.items():
        state,category=historical.get(hashlib.sha256(pid.encode()).hexdigest(),('unscreened',''))
        pools['refined' if pid in b else 'broader-only'][state]+=1
        if state=='include_direct':
            direct.append(dict(row, tokens=topics(row['Author Keywords']), labels=author_labels(row)))
            categories[category]+=1
        elif state=='include_supporting':
            support.append(row)
    if not direct or not support:
        raise ValueError('This export cannot rebuild the report: no matching direct or supporting screening decisions. Use the original snapshots.')
    f=Counter(w for row in direct for w in row['tokens'])
    e=Counter(pair for row in direct for pair in combinations(sorted(row['tokens']),2))
    if not f:
        raise ValueError('Author Keywords column is empty for the shortlisted records')
    authors=Counter(w for r in direct for w in set(r['labels']))
    sources=Counter(r['Source title'].strip().upper() for r in direct)
    indexed=Counter(w.strip().upper() for r in direct for w in set(r['Index Keywords'].split(';')) if w.strip())
    top=lambda c,n: sorted(c.items(),key=lambda z:(-z[1],z[0]))[:n]
    years=sorted(set(range(2020,2026))|{r['year'] for r in a.values()})
    result=dict(
        retrieval=dict(query_a=indicators(a.values()),query_b=indicators(b.values()),a_only=len(set(a)-set(b))),
        screening={k:dict(v) for k,v in pools.items()}, direct=indicators(direct),supporting=indicators(support),
        years={str(y):[sum(r['year']==y for r in grp) for grp in (direct,support)] for y in years},
        types=dict(Counter(r['Document Type'].strip() for r in direct)),categories=dict(categories),
        sources=len(sources),author_labels=len(authors),author_appearances=sum(authors.values()),
        top_authors=top(authors,8),top_sources=top(sources,6),
        indexed_terms=len(indexed),top_indexed=top(indexed,8),
        keyword_count=len(f),matrix_shape=[len(f),len(f)],
        keyword_trends={w:{str(y):sum(r['year']==y and w in r['tokens'] for r in direct)
                          for y in years} for w,_ in top(f,6)},
        top_citations=sorted((r['cited'] for r in direct),reverse=True)[:10],
        recurring_keywords={w:n for w,n in sorted(f.items()) if n>=2},
        recurring_pairs=[[i,j,n] for (i,j),n in sorted(e.items()) if f[i]>=2 and f[j]>=2])
    broad_topics=[topics(row['Author Keywords']) for row in a.values()]
    bf=Counter(w for words in broad_topics for w in words)
    be=Counter(pair for words in broad_topics for pair in combinations(sorted(words),2))
    return result, direct, f, e, indexed, authors, sources, len(set(a)-set(b)), len(b), bf, be
