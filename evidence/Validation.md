# Computation and verification · v1.0

## Accepted primary analysis

The [source record](sources.json) fixes the two releases. The [protocol lock](protocol_lock.json) records the design, graph files and hash of the separated later outcome vector before fitting. The [forecast lock](forecast_lock.json) fixes all 52 accepted chain files, the model code, score code, posterior and predictive exports before later performance was calculated. Names beginning with private/ refer to original working files. Their corresponding verification copies are outside the standalone candidate. These are local, unsigned records. An initial schema preview included six later counts and the original literature discusses later events. The modeling and prediction scripts never used these counts for estimation or specification choice.

## Statistical diagnostics

Thirteen prespecified Bayesian configurations used four chains each. Each chain retained 3,000 iterations after 1,250 warmup transitions. The initial run of BYM2_smallest had one divergent retained transition in zero-based chain 2. The gate stopped before forecasting. We preserved that specification's four original chains and all initial diagnostic summaries. One excessive Hamiltonian error indicates unstable integration on that trajectory. Its exact underlying geometric cause is unknown. As specified, all four chains of this configuration were regenerated with fresh seeds and the final integration step multiplied by 0.63. The corrected fit had zero divergences and minimum BFMI 0.680. No prior, county selection, graph or estimator changed.

All 13 final fits passed the gates. Across 156,000 retained joint draws, the largest split rank or folded R-hat was 1.0036. Minimum bulk and tail ESS were about 4,282 and 3,792. Maximum scaled finite-difference gradient discrepancy was below 3e−8. None of these quantities rules out all numerical error.

## Checks independent of the main implementation

- Base R used the R source table, name crosswalk and neighbor objects to reconstruct observed quantities. A constrained ordinary inverse checked spatial scaling. R rescored the same retained draws using its own distribution routines, tested the CDF limits and recomputed all 17 performance rows. The [comparison ledger](../results/R_validation.csv) has 34,287 values across 86 groups with maximum discrepancy below 1.77e−7. The separate comparisons of quantile inequalities are additional.
- Adaptive integration of the IID model was independent of the sampler. Absolute changes in the 102 means were below 2e−9 across two refinements. The largest relative difference against the sampling means was 0.693%. Spatial sampling was checked by gradients, chain behavior, graph scaling and independent downstream scoring. It was not replicated by a second spatial engine.
- A 25-table SQLite reconstruction passed integrity and foreign key checks. Its join gives −0.03468634392591844 for the paired difference.
- The final PDF and HTML contain 22 matching sections, 627 matching text and table items, ten pixel-matched images and 13 matching linked reference destinations. All pages were rendered and visually inspected. The renderer warned about unavailable system fallback fonts. The report uses standard PDF fonts and no missing text was found in the edition comparison or rendered pages.
- Offline headless Chrome tested 1,300 map layer and county combinations at each of two viewport widths (1,366 and 390), keyboard navigation, pointer selection, reset, layer values, legend ranges, adjusted probabilities, simulation bands, the report link, section targets, image loading and horizontal fit. The first graphics check identified an early residual beyond the draft color limit. The finished figure uses symmetric limits of ±7. This was display-only.

## Post-review precision supplement

The [independent supplementary plan](../docs/Precision-plan.md) was hashed with the analysis inputs and simulation program before drawing new maps. The [freeze record](precision_lock.json) pins both original locks and records the initial archive digest. Two PCG64 child streams ran 1,000 batches of 10,000 maps apiece. Progress logs showed completed map counts only. Neither stream was extended. All 20 million draws contributed. The comparison code required both completed streams and verified their digests before opening the estimates.

The identical original streams were replayed once to recover the lower and upper counts, preserving the 19,999 simulations per period. They reproduced the 200 original local p values and their 200 adjustments. R separately reconstructed observed CR85 statistics, summed the batch counts, checked all tail probabilities and standard errors, and used beta quantiles and p.adjust to check interval endpoints and Holm estimates. The [28 comparison groups](../results/precision_validation.csv) cover 5,400 values with maximum absolute difference below 5.69e−14. This second implementation uses saved counts and does not add draws. The public results record includes the final batch hashes. The private companion retains the aggregate checkpoint arrays.

The original protocols, posterior and forecast records, 28 original result files, nine original figures and all 52 accepted chain files are unchanged. No original model, prediction, bootstrap or geographic association test was refitted for release.

The archive contains independently checkable evidence of these computations. No new external validation, personal health information, deployment or publication is claimed.
