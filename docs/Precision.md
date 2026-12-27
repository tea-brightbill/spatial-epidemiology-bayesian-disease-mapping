# Post-review precision sensitivity analysis

The [frozen supplementary plan](Precision-plan.md) and [its SHA-256 record](../evidence/precision_lock.json) were written after review of the primary results and before the new streams started. They are separate from the [original comparative protocol](Protocol.md). This analysis changes simulation precision only.

## Main comparison

The original prespecified analysis remains unchanged. The table pairs its estimates with the supplementary estimates for the two early counties identified in review. The final rows give the later counties with the smallest original and supplementary adjusted values in that window. U and L denote the upper and lower tails.

| County and period | Tail | Original hits | New hits | Original two-sided p | New two-sided p | Original Holm | New Holm |
|---|:---:|---:|---:|---:|---:|---:|---:|
| Northampton 1974–78 | U | 3 | 1,265 | 0.0004000 | 0.0002532 | 0.08000 | 0.05064 |
| Robeson 1974–78 | U | 3 | 1,881 | 0.0004000 | 0.0003764 | 0.08000 | 0.07490 |
| Cabarrus 1979–84 | L | 19 | 13,425 | 0.0020000 | 0.0026852 | 0.39600 | 0.52630 |
| Robeson 1979–84 | U | 21 | 8,837 | 0.0022000 | 0.0017676 | 0.43340 | 0.34998 |

The counts are from the smaller inclusive tail out of 19,999 or 10,000,000 maps. Both tail counts and all intervals are available in [the full comparison](../results/precision.csv).

| County and period | Original simultaneous Holm band | Supplementary simultaneous Holm band |
|---|---:|---:|
| Northampton 1974–78 | 0.00147–0.32955 | 0.04532–0.05628 |
| Robeson 1974–78 | 0.00147–0.32955 | 0.06842–0.08171 |
| Cabarrus 1979–84 | 0.13088–0.82862 | 0.50903–0.54389 |
| Robeson 1979–84 | 0.15301–0.88018 | 0.33585–0.36444 |

![Two early counties with original and supplementary Monte Carlo bounds](../figures/10_precision.png)

Both analyses yielded zero adjusted point estimates at or below 0.05. Only early Northampton's new band includes 0.05. The side of this threshold for the limiting adjusted probability remains unresolved. The change in precision leaves all other analyses, including the forecasting comparison, untouched.

## Why the adjustment can move

A very small tail probability leaves few simulated maps at least as extreme as a county's observed local Moran statistic. The prespecified run had 19,999 maps in each period. For both early Northampton and early Robeson, three simulations reached the smaller tail. Adding one, doubling and dividing by 20,000 gave 0.0004. Holm adjustment across 200 tests gave 0.080 for both. At first rank an additional tail hit changes the adjusted probability by 0.020 before capping. The two counties tied in that run. A more precise calculation can separate them.

An independent reviewer reported an estimate near 0.051 for Northampton using two million early maps. This prompted the precision question. The new analysis uses its own fixed streams for both windows. The reviewer’s counts do not enter the computations.

## Reference distribution

For the 100 counties, let B denote births, D total deaths and E the vector D B / sum(B). Under homogeneous underlying risk, simulate a multinomial vector with D trials and the period's birth shares. We used D = 667 or 836. Compute Pearson residuals (Y − E) / sqrt(E). Center them across all 100 counties to obtain z. For each county i, the local statistic equals z_i times the mean of z over its CR85 neighbors divided by the statewide mean of squared z. Compute this statistic anew for every map. The 246 unordered edges and original observed values have the same fingerprints as in the accepted analysis.

With M draws, the two directional hit counts L and U include equality under the original absolute tolerance of 10⁻¹². Ties enter both counts. Each reported two-sided estimate is min(1, 2 min(L + 1, U + 1)/(M + 1)). The add-one correction gives valid nonzero simulation estimates. In increasing order of these 200 estimates, multiply by 200, 199, …, 1. Take cumulative maxima and cap at one. Map the resulting Holm-adjusted values back to the original county-period order.

## Simulation uncertainty

For a single direction, a fixed observed statistic turns each independent map into a hit or miss. For h hits the directional standard error estimate is sqrt[(h/M)(1 − h/M)/M]. Directional Clopper–Pearson limits use beta quantiles at error/2 and 1 − error/2 with shapes (h, M − h + 1) and (h + 1, M − h). At the boundaries use zero for the lower endpoint if h is zero and one for the upper endpoint if h equals M. These limits use binomial hit counts directly. They target the underlying simulation probabilities, while the displayed estimates use add-one.

- A 95% pointwise interval for an ideal two-sided probability uses directional error 0.05/2. Double the minimum of the two lower limits and separately double the minimum of the uppers, capping each at one.
- For 95% simultaneous coverage, use 0.05/400 for each direction and apply the same transformation. Apply Holm separately to the vectors of 200 lower and 200 upper endpoints. The adjustment is monotone in every coordinate, including when ranks change. Equivalently the adjusted value for a focal test is the largest Bonferroni intersection value over all subsets containing that test. Each such value is monotone.
- The union bound covers arbitrary dependence between directions and across counties. The resulting bounds are conservative. Coverage is defined separately for each run size. No claim of joint 95% coverage over both runs is made. A band that crosses 0.05 signals uncertainty about the exact numerical decision even if a point estimate is on one side.

These intervals quantify only finite simulation error for fixed observed maps and the specified reference. Birth sampling, ascertainment, geographic definitions, unmeasured causes, posterior uncertainty and prediction in new time periods lie outside their scope.

## Computation and evidence

NumPy PCG64 child streams used SeedSequence entropy 812025073 and spawn keys (0,) and (1,). Each window used 1,000 consecutive batches of 10,000, with checkpoint writes every 25 batches. The final aggregates include every scheduled map. The deterministic replay used original seeds 898173 and 898174 to recover original directional counts missing from the original export. No new random stream entered that reconstruction.

The [comparison file](../results/precision.csv) gives 200 paired rows. Columns starting with `original_` or `new_` contain the replicate count B, lower and upper hits, overlapping ties, directional standard errors, two-sided p, the Holm estimate, pointwise p limits and simultaneous Holm limits. [Run metadata](../results/precision_run.json) contains count-array and terminal RNG state hashes. [R verification](../results/precision_validation.csv) records differences after independently reconstructing the observed statistic, reducing the saved counts and applying the beta quantiles and adjustment. That check shares the simulated maps and draws no new ones. See [reproduction](Reproduce.md).

Method references include the R documentation for [exact binomial inference](https://stat.ethz.ch/R-manual/R-devel/library/stats/help/binom.test.html) and [multiple comparisons](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/p.adjust.html), including Holm (1979).
