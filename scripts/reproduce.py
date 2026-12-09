#!/usr/bin/env python3
"""Rebuild report tables from a private snapshot, or replay public aggregates."""
import argparse, csv, json, re, statistics
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def norm(s):
    return ' '.join(s.casefold().split())

def bib(path):
    data = {}
    chunks = re.split(r'(?m)^@(?=\w+\{)', path.read_text(encoding='utf-8-sig'))[1:]
    for chunk in chunks:
        def field(name):
            m = re.search(r'(?im)^\s*'+name+r'\s*=\s*\{(.*)\},?$',chunk)
            return m[1] if m else ''
        pid = re.search(r'/publications/(\d+)',field('url'))[1]
        assert pid not in data, f'duplicate Scopus ID: {pid}'
        data[pid] = dict(cited=int(re.search(r'Cited by:\s*(\d+)', field('note'))[1]),
                         year=int(field('year')), type=field('type'),
                         authors=field('author').split(' and '), keywords=field('author_keywords'))
    return data

def indicators(rows):
    c = sorted((r['cited'] for r in rows),reverse=True)
    return dict(records=len(c), citations=sum(c), mean=round(statistics.mean(c),2),
                median=statistics.median(c), h=max((i for i,v in enumerate(c,1) if i<=v),default=0),
                i10=sum(v>=10 for v in c))

def network(freq, counts, cutoff):
    nodes=sorted(w for w,n in freq.items() if n>=cutoff)
    node_set=set(nodes)
    edges={p:n for p,n in counts.items() if set(p)<=node_set}
    weights={p:n/(freq[p[0]]*freq[p[1]]) for p,n in sorted(edges.items())}
    degree=Counter()
    for (a,b),w in weights.items():
        degree[a]+=w
        degree[b]+=w
    m=sum(weights.values())
    parts=[{w} for w in nodes if degree[w]]
    while m:
        best=1e-12
        chosen=None
        for i,j in combinations(range(len(parts)),2):
            a,b=map(sorted,(parts[i],parts[j]))
            w=sum(weights.get(tuple(sorted((u,v))),0) for u in a for v in b)
            delta=w/m-sum(degree[u] for u in a)*sum(degree[v] for v in b)/(2*m*m)
            if delta>best:
                best,chosen=delta,(i,j)
        if chosen is None:
            break
        i,j=chosen
        parts[i]|=parts.pop(j)
    clusters=sorted((sorted(p) for p in parts),key=lambda p:(-len(p),p))
    return dict(cutoff=cutoff,terms=len(nodes),connected=len(degree),
                isolates=len(nodes)-len(degree),edges=len(edges),communities=len(clusters),
                clusters=clusters)

def extract(directory):
    a=bib(directory/'query_a.bib')
    b=bib(directory/'query_b.bib')
    assert set(b)<=set(a), 'Query B is not nested in A for this export'
    screening=read(directory/'Scopus_Abstract_Screening.csv')
    assert len(screening)==len(a)==len({r['id'] for r in screening})
    assert {r['id'] for r in screening}==set(a)
    for r in screening:
        assert (r['id'] in b)==(r['pool']=='refined')
    chosen=[r for r in screening if r['abstract_decision']=='include_direct']
    support=[a[r['id']] for r in screening if r['abstract_decision']=='include_supporting']
    direct=[a[r['id']] for r in chosen]
    preserved=bib(directory/'Scopus_Direct_Candidates.bib')
    assert set(preserved)=={r['id'] for r in chosen}
    alias={r['variant']:r['preferred'] for r in read(ROOT/'data/thesaurus.csv')}
    topics=lambda s: {alias.get(norm(w),norm(w)) for w in s.split(';') if norm(w)}
    kws=[topics(r['keywords']) for r in preserved.values()]
    rrows=read(directory/'normalized_records.csv')
    assert len(rrows)==len(direct)
    rt=[topics(r['DE']) for r in rrows]
    assert Counter(map(frozenset,kws))==Counter(map(frozenset,rt))
    assert indicators(direct)==indicators(preserved.values())==indicators([dict(cited=int(r['TC'])) for r in rrows])
    f=Counter(w for words in kws for w in words)
    e=Counter(p for words in kws for p in combinations(sorted(words),2))
    mat=read(directory/'co_word_matrix.csv')
    row_key=next(iter(mat[0]))
    assert len(mat)==len(f) and {r[row_key] for r in mat}==set(f)
    for r in mat:
        i=r[row_key]
        assert set(r)-{row_key}==set(f)
        for j in f:
            assert int(r[j])==(f[i] if i==j else e[tuple(sorted((i,j)))])
    au=lambda r: {w.strip() for w in r['AU'].split(';') if w.strip() and w!='NA'}
    source=lambda r:r['SO']
    indexed=Counter(w for r in rrows for w in set(r['ID'].split(';')) if w and w!='NA')
    top=lambda c,n: sorted(c.items(),key=lambda z:(-z[1],z[0]))[:n]
    return dict(
        retrieval=dict(query_a=indicators(a.values()),query_b=indicators(b.values()),a_only=len(set(a)-set(b))),
        screening={p:dict(Counter(r['abstract_decision'] for r in screening if r['pool']==p)) for p in ('refined','broader-only')},
        direct=indicators(direct),supporting=indicators(support),
        years={str(y):[sum(r['year']==y for r in grp) for grp in (direct,support)] for y in range(2020,2026)},
        types=dict(Counter(r['type'] for r in direct)),
        categories=dict(Counter(r['direct_category'] for r in chosen)),
        sources=len(set(map(source,rrows))),author_labels=len(set().union(*(au(r) for r in rrows))),
        author_appearances=sum(len(au(r)) for r in rrows),
        top_authors=top(Counter(w for r in rrows for w in au(r)),8),
        top_sources=top(Counter(map(source,rrows)),6),
        indexed_terms=len(indexed),top_indexed=top(indexed,8),
        keyword_count=len(f),matrix_shape=[len(f),len(f)],
        keyword_trends={w:{str(y):sum(int(r['PY'])==y and w in t for r,t in zip(rrows,rt))
                            for y in range(2020,2026)} for w,_ in top(f,6)},
        top_citations=sorted((int(r['TC']) for r in rrows),reverse=True)[:10],
        recurring_keywords={w:n for w,n in sorted(f.items()) if n>=2},
        recurring_pairs=[[i,j,n] for (i,j),n in sorted(e.items()) if f[i]>=2 and f[j]>=2])

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--private-dir',type=Path, help='legacy BibTeX replay')
    ap.add_argument('--query-a',type=Path,help='broad Scopus CSV')
    ap.add_argument('--query-b',type=Path,help='focused Scopus CSV')
    ap.add_argument('--charts',action='store_true',help='render charts from the CSV run')
    ap.add_argument('--output',type=Path,default=ROOT/'build')
    ap.add_argument('--write-reference',action='store_true',help='create a new reference explicitly (private mode only)')
    args=ap.parse_args()
    ref=ROOT/'data/reference/report_aggregates.json'
    csv_mode=bool(args.query_a or args.query_b)
    if csv_mode and (not args.query_a or not args.query_b or args.private_dir or args.write_reference):
        ap.error('Pass both --query-a and --query-b without legacy options')
    if args.charts and not csv_mode:
        ap.error('--charts requires --query-a and --query-b')
    if csv_mode:
        from scopus_csv import extract_csv
        try:
            payload=extract_csv(args.query_a,args.query_b)
        except (ValueError,OSError) as exc:
            ap.error(str(exc))
        # Keep the original aggregate values available for comparison only.
        data=dict(payload[0])
    elif args.private_dir:
        data=json.loads(json.dumps(extract(args.private_dir)))
        if args.write_reference:
            ref.write_text(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
        else:
            assert data==json.loads(ref.read_text(encoding='utf-8')), 'Private rebuild differs from reference'
    else:
        if args.write_reference: ap.error('--write-reference requires --private-dir')
        data=json.loads(ref.read_text(encoding='utf-8'))
    f=data.pop('recurring_keywords')
    e={(a,b):n for a,b,n in data.pop('recurring_pairs')}
    data['thresholds']=[network(f,e,t) for t in (2,3,4)]
    if not csv_mode: assert [(r['terms'],r['connected'],r['edges'],r['communities']) for r in data['thresholds']]==[(29,26,56,4),(13,12,16,2),(6,6,6,2)]
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'results.json').write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
    with (args.output/'keyword_thresholds.csv').open('w',encoding='utf-8',newline='') as f:
        keys=['cutoff','terms','connected','isolates','edges','communities']
        w=csv.DictWriter(f,keys,extrasaction='ignore');w.writeheader();w.writerows(data['thresholds'])
    if csv_mode:
        f,e=payload[2:4]
        terms=sorted(f)
        with (args.output/'co_word_matrix.csv').open('w',encoding='utf-8',newline='') as stream:
            w=csv.writer(stream); w.writerow(['keyword', *terms])
            for i in terms:
                w.writerow([i, *(f[i] if i==j else e[tuple(sorted((i,j)))] for j in terms)])
        if args.charts:
            from csv_charts import build
            build(args.output/'figures',payload,data)
        recorded=json.loads(ref.read_text(encoding='utf-8'))
        rebuilt=json.loads(json.dumps(payload[0]))
        differences=sorted(k for k in rebuilt if rebuilt[k]!=recorded.get(k))
        meta=dict(input_records=[rebuilt['retrieval'][k]['records'] for k in ('query_a','query_b')],
                  matches_historical_count_metrics=not differences,
                  fields_different_from_historical_reference=differences,
                  note='Index keyword counts are computed from CSV metadata; legacy R parsing may differ.')
        (args.output/'csv_comparison.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf-8')
        print('CSV rebuild complete')
        if differences:
            print('Different from original reference:', ', '.join(differences))
    else:
        print('Private rebuild verified' if args.private_dir else 'Public aggregate replay complete')
if __name__=='__main__':
    main()
