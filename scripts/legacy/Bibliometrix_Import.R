# In RStudio set the working directory to the extracted project directory.
# install.packages("bibliometrix")  # once, if not already installed
library(bibliometrix)
set.seed(2026)
dir.create("bibliometrix_output", showWarnings = FALSE)
M <- convert2df("Scopus_Direct_Candidates.bib", dbsource = "scopus",
                format = "bibtex", remove.duplicates = FALSE)
stopifnot(nrow(M) == 43, "DE" %in% names(M))
lookup <- read.csv("thesaurus.csv", stringsAsFactors = FALSE)
normalize <- function(s) {
  if (is.na(s)) return("")
  x <- tolower(trimws(strsplit(s, ";", fixed = TRUE)[[1]]))
  x <- gsub("[[:space:]]+", " ", x)
  i <- match(x, lookup$variant)
  x[!is.na(i)] <- lookup$preferred[i[!is.na(i)]]
  paste(sort(unique(x[nzchar(x)])), collapse = ";")
}
M$DE <- vapply(M$DE, normalize, character(1))
write.csv(M, "bibliometrix_output/normalized_records.csv", row.names = FALSE)
capture.output(summary(biblioAnalysis(M, sep = ";"), k = 10, pause = FALSE),
               file = "bibliometrix_output/summary.txt")
N <- biblioNetwork(M, analysis = "co-occurrences", network = "author_keywords", sep = ";")
write.csv(as.matrix(N), "bibliometrix_output/co_word_matrix.csv")
for (threshold in 2:4) {
  # Directly apply the document-count threshold; drop isolates from the plotted network.
  K <- N[diag(N) >= threshold, diag(N) >= threshold, drop = FALSE]
  K <- K[rowSums(K) > diag(K), colSums(K) > diag(K), drop = FALSE]
  if (nrow(K) < 2) next
  pdf(sprintf("bibliometrix_output/network_min%d.pdf", threshold), width = 11, height = 8)
  tryCatch(networkPlot(K, normalize = "association", n = nrow(K),
                       type = "fruchterman", cluster = "louvain",
                       labelsize = 0.9, remove.isolates = TRUE),
           finally = dev.off())
}
for (alg in c("walktrap", "louvain")) {
  # minfreq is a thematicMap cluster frequency setting (per thousand),
  # not the minimum document count used above.
  obj <- thematicMap(M, field = "DE", n = 30, minfreq = 5, n.labels = 2,
                     repel = TRUE, stemming = FALSE, cluster = alg)
  ggplot2::ggsave(paste0("bibliometrix_output/thematic_", alg, ".pdf"),
                  plot = obj$map, width = 9, height = 7)
}
capture.output(sessionInfo(), file = "bibliometrix_output/sessionInfo.txt")
# To use the browser interface: biblioshiny()
