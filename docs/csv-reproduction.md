# Rebuild from Scopus CSV exports

The current workflow takes two input files: `query_a.csv` (broad) and `query_b.csv` (focused). Keep your exports outside the repository. No BibTeX, external screening sheet, R export, saved matrix, or VOSviewer installation is needed for this route.

Export both queries from Scopus as CSV with titles, years, document types, citations, source names, author names, **author keywords**, **index keywords**, and **EID** or a Scopus record link. Use the same search date and filters for both queries. See [the queries](queries.md). For an exact snapshot test, use the separate private CSV pack: it was converted from the original November BibTeX files without using the later CSV search results.

## Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-charts.txt
.\.venv\Scripts\python.exe scripts\reproduce.py --query-a "C:\path\query_a.csv" --query-b "C:\path\query_b.csv" --charts --output build\csv-rebuild
```

On Linux/macOS, substitute `.venv/bin/python` for `.\.venv\Scripts\python.exe`. To rebuild data without Matplotlib, omit `--charts`; the tables will still be generated. The public aggregate replay still works with no arguments, and the historical BibTeX instructions are retained separately.

## Steps and outputs

1. Read and check the CSV schema. Match records by Scopus identifier and verify B is nested in A.
2. Apply the report's archived human screening decisions. The repository includes decision and category codes keyed by hashed identifiers, with no raw abstracts, titles or Scopus IDs in that index. A hash serves as a lookup key, not an anonymization guarantee. Unmatched records are counted as unscreened. The script does not infer a reviewer's judgments from export metadata.
3. Recalculate indicators, keyword counts, the full `co_word_matrix.csv`, communities, `keyword_thresholds.csv` and `results.json`. Compare the results with the original reference in `csv_comparison.json`. These reference results are only a benchmark for this route, not a source of chart values.
4. With `--charts`, write PDF charts to `figures/`, including the retrieval and screening counts, publication profile, citations, author/co-author/source counts, evidence categories, keywords, trends, matrix heatmap and thresholds. Two freshly drawn keyword networks give reproducible replacements for the broad and screened VOSviewer screenshots. Their layout and display settings differ from VOSviewer.

On the November snapshot, the rebuild yields **435 broad records, 102 focused records, 43 direct candidates, 72 supporting papers, and 446 direct citations**. The threshold rows match the report. The later 101-row export is a different snapshot. A fresh export can change coverage and citation counts. Author abbreviations in native CSV exports and index-keyword tokenization can differ from the legacy R import. For the converted snapshot only the index-keyword inventory and ranking differ from the old reference JSON.
