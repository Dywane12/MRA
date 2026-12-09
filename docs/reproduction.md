# Reproduction guide

## 1. Public replay

From the repository root, create a Python 3.12 virtual environment and invoke `scripts/reproduce.py` as shown in the README. No Scopus credentials, package installs or GUI tools are needed. The input JSON includes aggregate counts only. The script calculates networks at each minimum document frequency from the recurring term and pair counts, then writes `build/results.json` and `build/keyword_thresholds.csv`. The latter should contain 29/26/56, 13/12/16 and 6/6/6 for eligible terms, connected terms and links at cutoffs 2, 3 and 4 respectively.

## 2. Prepare the private snapshot

Place these files in an authorized directory **outside the Git repository**:

| Local filename | Origin |
|---|---|
| `query_a.bib` | 11 November broad Scopus BibTeX with abstracts (435 entries); original export name started with `export_15bed275` |
| `query_b.bib` | 11 November focused Scopus BibTeX with abstracts (102 entries); original export name started with `export_18097cf0` |
| `Scopus_Abstract_Screening.csv` | Archived record-level screening log from the existing report project |
| `Scopus_Direct_Candidates.bib` | Archived selection of 43 candidates from the existing report project |
| `normalized_records.csv` | Archived Bibliometrix record export from the existing report project |
| `co_word_matrix.csv` | Archived Bibliometrix matrix from the existing report project |

The per-record screening log and last three inputs are in the earlier report's LaTeX ZIP under `data/`. Confirm the snapshot with the SHA-256 manifest in `data/reference/`. On Linux, run `sha256sum -c /absolute/path/to/data/reference/private_sha256.txt` from the directory holding these six files. On Windows, `Get-FileHash -Algorithm SHA256` provides the equivalent hashes.

## 3. Private recalculation

```bash
.venv/bin/python scripts/reproduce.py --private-dir /absolute/path/to/snapshot --output build/private
```

1. Parse the two Scopus BibTeX files as exported. This parser targets their field layout and Scopus publication URLs, not arbitrary BibTeX.
2. Check that the 102 focused IDs occur in the broad set. Use the screening log to classify the 435 unique records, and verify that the direct IDs match the archived 43-record corpus.
3. Recalculate citation counts, h-index, i10, year and type distributions. Compare direct-set citation indicators across the broad export, direct BibTeX and R record CSV. Use the R records for its abbreviated author labels, indexed terms and source labels.
4. Normalize author keywords with the same spelling and abbreviation rules as the report. Compare keyword sets against the R export, then independently count their occurrences and all shared-document pairs. Compare every matrix cell with the R matrix.
5. Check the recalculated aggregates against the committed reference. Rebuild the three threshold networks and write JSON/CSV. On the original snapshot, both files must match the public replay byte for byte.

Treat a new Scopus retrieval as a separate version. Do not silently overwrite the benchmark using new results. To reproduce the screening process rather than reuse decisions, apply the documented title/abstract rules and report any disagreements. Full-text assessment of the unresolved papers is outside the frozen results.

## 4. Regenerate the report figures

```bash
.venv/bin/python -m pip install -r requirements-charts.txt
.venv/bin/python scripts/report_figures.py --private-dir /absolute/path/to/snapshot
```

This wrapper runs the archived, unmodified chart script to create 13 PDFs. It also reruns the earlier keyword analysis and TikZ network generator. Outputs are under `build/report_figures/`. The report's in-document TikZ/PGFPlots workflow and year chart remain in its LaTeX source. The VOSviewer images are preserved separately and cannot be guaranteed to regenerate exactly because the original map settings and later broad input count were not logged.

The archived R scripts are provided for provenance and optional retry. The report's successful Bibliometrix outputs were the normalized records, summary and co-word matrix. The plotting run produced a long-vector error. Exact R/package versions were not recorded. The recovery script starts from the saved matrix, and the tested Python workflow does not depend on either R script succeeding.

## 5. Reference checks

Original search: A 435, B 102, A-only 333. Screening: 43 direct, 72 supporting, 269 topic exclusions, 41 scope exclusions, 10 unresolved. Direct corpus: 446 citations, h-index 10, i10 10, 168 author keywords. Strongest pair counts at the three-paper threshold: 5, 5 and 4. This is a November 2026 citation and indexing snapshot.
