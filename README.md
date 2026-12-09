# Adaptive training literature: replication package

Companion repository for **Mapping the Literature on Goal-Conditioned Adaptive Training Planning**, Andrei Călin-Mihai.

- [Exact Scopus queries and export protocol](docs/queries.md)
- [Detailed replication steps and expected outputs](docs/reproduction.md)
- [GitHub Pages publishing instructions](docs/deploy.md)
- [Frozen aggregate reference values](data/reference/report_aggregates.json)

## Start with the CSV rebuild

Follow [the CSV reproduction guide](docs/csv-reproduction.md) to regenerate the results and charts using only the two Scopus CSV exports as external data inputs. Use the separate historical CSV pack for a snapshot-matched test. Keep those exports out of Git.

## Public aggregate replay

Use Python **3.12.16** for the tested configuration. On Windows, use `py -3.12` to create the environment and `.venv\Scripts\python.exe` instead of `.venv/bin/python`.

```bash
python -m venv .venv
.venv/bin/python scripts/reproduce.py
quarto render
```

The Python command uses only the standard library. The site was tested with Quarto **1.8.27**. Open `_site/index.html` through `quarto preview` or publish it using the included Pages workflow.

The repository does not contain Scopus exports or per-record screening decisions. Public replay recomputes keyword network results from frozen aggregate counts. An independent record-level rebuild requires authorized access to the original snapshot and the archived screening decisions. The supplied VOSviewer images are archived as report figures and are separate from the reproducible Python communities.

## Repository layout

| Path | Purpose |
|---|---|
| `scripts/reproduce.py` | Analyze the original records privately or replay public reference aggregates |
| `scripts/report_figures.py` | Run the archived scripts for the report charts and earlier network tables |
| `scripts/legacy/` | Original Python and R analysis scripts used or supplied with the report |
| `data/` | Search snapshot reference, checksums and keyword thesaurus |
| `*.qmd`, `_quarto.yml`, `assets/` | Website pages, configuration and report figures |
| `.github/workflows/pages.yml` | Run public replay, render and deploy to GitHub Pages |
