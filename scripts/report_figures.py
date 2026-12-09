#!/usr/bin/env python3
"""Stage private data and rerun the original Python chart and network scripts."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-dir',type=Path,required=True)
    parser.add_argument('--output',type=Path,default=ROOT/'build/report_figures')
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    legacy=ROOT/'scripts/legacy'
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        (work/'data').mkdir()
        (work/'figures').mkdir()
        for name in ('Scopus_Abstract_Screening.csv','normalized_records.csv','co_word_matrix.csv'):
            shutil.copyfile(args.private_dir/name,work/'data'/name)
        for name in ('Scopus_Abstract_Screening.csv','Scopus_Direct_Candidates.bib'):
            shutil.copyfile(args.private_dir/name,work/name)
        for name in ('build_charts.py','analyze.py','draw_network.py'):
            shutil.copyfile(legacy/name,work/name)
            subprocess.run([sys.executable,str(work/name)],cwd=work,check=True,
                           env={**os.environ,'PYTHONHASHSEED':'0','SOURCE_DATE_EPOCH':'1796169600'})
        for path in work.joinpath('figures').glob('*.pdf'):
            shutil.copyfile(path,args.output/path.name)
        for name in ('analysis.json','keyword_edges.csv','keyword_clusters.csv','network.tex'):
            shutil.copyfile(work/name,args.output/name)
if __name__=='__main__':
    main()
