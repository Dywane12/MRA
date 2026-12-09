# Run from the extracted project directory in RStudio.
# This resumes from the successful co-word export; it does not rerun Scopus conversion.
dir.create("r_recovery", showWarnings = FALSE)
K0 <- as.matrix(read.csv("data/co_word_matrix.csv", row.names = 1,
                         check.names = FALSE, fileEncoding = "UTF-8"))
storage.mode(K0) <- "double"
stopifnot(identical(dim(K0), c(168L,168L)), identical(rownames(K0), colnames(K0)),
          all(is.finite(K0)), isSymmetric(K0))
tab <- do.call(rbind, lapply(2:4, function(t) {
  ix <- which(diag(K0) >= t)
  K <- K0[ix, ix, drop = FALSE]
  linked <- which(rowSums(K) > diag(K))
  data.frame(threshold=t, terms=nrow(K), linked=length(linked),
             isolates=nrow(K)-length(linked), edges=sum(K[upper.tri(K)] > 0))
}))
write.csv(tab, "r_recovery/thresholds.csv", row.names = FALSE)
print(tab)
capture.output(sessionInfo(), file="r_recovery/sessionInfo.txt")
if (requireNamespace("bibliometrix", quietly = TRUE)) {
  set.seed(2026)
  for (t in 2:4) {
    ix <- which(diag(K0) >= t)
    K <- K0[ix, ix, drop = FALSE]
    linked <- which(rowSums(K) > diag(K))
    K <- K[linked, linked, drop = FALSE]
    if (nrow(K) < 2) next
    file <- sprintf("r_recovery/network_min%d.pdf", t)
    grDevices::pdf(file, width=11, height=8)
    ok <- tryCatch({
      bibliometrix::networkPlot(K, normalize="association", n=nrow(K),
                                type="fruchterman", cluster="louvain",
                                remove.isolates=TRUE)
      TRUE
    }, error=function(e) {
      message("networkPlot at threshold ", t, ": ", conditionMessage(e))
      FALSE
    }, finally=grDevices::dev.off())
    if (!ok) unlink(file)
  }
}
