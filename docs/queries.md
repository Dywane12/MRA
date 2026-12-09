# Scopus search

Run in **Scopus Advanced Search**. The original BibTeX files with abstracts are stamped **11 November 2026**. Search titles, abstracts and keywords. Include English journal articles, conference papers and book chapters published in 2020–2025 inclusive. Save each run separately as BibTeX with abstracts, author and indexed keywords, Scopus URLs, full bibliographic information and citation counts. Preserve the retrieval date, selected export fields and reported hit count.

## Query A (435 original records)

```text
TITLE-ABS-KEY (
  "adaptive training plan*" OR "training plan generation"
  OR "personalized training" OR "personalised training"
  OR "training prescription" OR "training progression"
  OR "adaptive training load"
)
AND TITLE-ABS-KEY (
  athlete* OR "athletic performance" OR "athlete performance"
  OR "resistance training" OR "strength training"
)
AND (LIMIT-TO(LANGUAGE, "English"))
AND (LIMIT-TO(DOCTYPE, "ar") OR LIMIT-TO(DOCTYPE, "cp") OR LIMIT-TO(DOCTYPE, "ch"))
AND PUBYEAR > 2019 AND PUBYEAR < 2026
```

## Query B (102 original records)

```text
TITLE-ABS-KEY (
  "adaptive training plan*" OR "training plan generation"
  OR "personalized training" OR "personalised training"
  OR "training prescription" OR "training progression"
  OR "adaptive training load"
)
AND TITLE-ABS-KEY (
  athlete* OR "athletic performance" OR "athlete performance"
  OR "resistance training" OR "strength training"
)
AND TITLE-ABS-KEY (
  feedback OR "athlete monitoring" OR "training load"
  OR "training load adjustment" OR "training load optimization"
  OR "training response" OR "goal setting"
)
AND (LIMIT-TO(LANGUAGE, "English"))
AND (LIMIT-TO(DOCTYPE, "ar") OR LIMIT-TO(DOCTYPE, "cp") OR LIMIT-TO(DOCTYPE, "ch"))
AND PUBYEAR > 2019 AND PUBYEAR < 2026
```

Scopus indexing and citation counts change. Treat a rerun as a new snapshot. A later focused CSV contained 101 rows and matched only 18 of the 43 direct candidates, so it was not substituted for the November data. The direct set includes records found only in A. The exact input count and visualization settings of the later broad VOSviewer screenshot were not recorded.
