# Guide to estimates and machine-readable results

CSV files use comma separators and FIPS identifiers. Rates and rate errors are per 1,000 live births. Log scores are natural logarithms. Empty graph-adjusted p fields indicate tests outside the primary family. Empty omission identifiers mark complete fits. Gamma shape and rate apply only to the two gamma mixtures. Negative infinity is a meaningful predictive penalty.

## Geography and observations

| File in results | Unit and contents |
|---|---|
| design.csv | 100 ascending FIPS rows. Early births and deaths, later births, projected centroid coordinates in km, outline part count and frozen Ward group. |
| boundary.json, outlines.json | Source CRS, transformation and validation summary. Coordinates in km, keyed by FIPS, followed by polygon, ring and coordinate pair. |
| edges.csv, geography.csv | One row per graph and undirected pair with smaller ID first. Graph characteristics count components including isolates. |
| scaling.csv | Per-county diagonal of the structured covariance, graph rank and nonsingleton component scaling constant. Every graph here has one nonsingleton component. |
| periods.csv, quartiles.csv | Window summaries and descriptive comparisons using the same early birth quartile assignments. Noise SD uses the common-rate Poisson variance. |
| areas.csv | 200 county-period rows. Expected counts under each period's state rate, crude rates and SMRs with central exact 95% limits and Pearson residuals. |

## Association

The fixed-total simulation uses each period's own birth probabilities. Seeds 898173 and 898174 each generate 19,999 multinomial vectors followed by 19,999 independent negative binomial vectors. Inclusive comparisons add one in the numerator and denominator. A rounding tolerance of 1e−12 includes numerical ties. Monte Carlo SE is an approximate binomial summary. In the global table, raw denotes rate Moran I, pearson denotes Pearson Moran I and iid_p uses the fitted, independent gamma–Poisson reference. Holm correction applies to the two CR85 Pearson tests. Local signs compare centered residual and neighboring lag, with H positive and L otherwise. Local tests have their own Holm family of 200.

## Models and computation

- Pooled, Crude, Jeffreys and EB are statewide plug-in, county plug-in, independent Jeffreys posterior and gamma–Poisson empirical Bayes. eb.csv gives the fitted prior shape, weight on the direct estimate, mean and central 90% latent interval.
- IID and BYM2 are matched lognormal Poisson hierarchies. CC89, queen and rook use different graphs. tightSD halves the prior 95th percentile for sigma. lowPhi uses Beta(1,2) mixing. Suffixes largest, smallest and outlier denote omission of the training likelihood for Mecklenburg, Tyrrell and Anson.
- With K = U diag(h) U-transpose, county effects are sigma times U diag(sqrt(1 − phi + phi h)) z, with independent standard normals z. Sigma and phi are sampled on log and logit scales. The density on those scales includes the corresponding Jacobians. A unit Gaussian momentum and diagonal leapfrog speeds implement fixed preconditioning. Each independent trajectory length is drawn uniformly from 1.55 to 4.1 in integration time and rounded up to whole steps. Warmup adapts toward 0.90 acceptance. The Metropolis rule uses the Hamiltonian change at each trajectory.
- posterior.csv has 1,300 latent rate summaries with a fixed early reference for p_above. parameters.csv reports log rates and hyperparameters, split rank and folded R-hat, bulk ESS from normal scores and the smaller ESS of the two quantile indicators. The autocorrelation calculation uses positive monotone pairs. The mean SE field uses the bulk ESS as an approximation. chains.csv and checks.csv give chain and specification diagnostics. Prior draws summarize marginal rates only. replications.csv summarizes discrepancies computed on full early replicate maps, with the CR85 statistic for every model.
- integration.csv compares the IID sampling estimates with two deterministic integrations over the early likelihood. Intercept grid from −0.4 to below 1.65, SD midpoint grid from zero to 1.35. Conditional modes solve the Poisson-normal first-order condition using the Wright omega function. The two grids use spacing 0.02 and 0.01 with 16 and 30 normal quadrature nodes respectively. A small refinement change supports numerical stability on this finite domain. It is not an analytic bound on tail error.

## Validation

forecasts.csv stores pre-evaluation mean rates, expected counts and central 90% count limits. Mixture quantiles are integer inverse CDFs. The actual score uses the log of the average Poisson mass, calculated in log space. county_scores.csv adds the observed count, marginal log mass, rate error, interval indicator, error after conditioning on the total and the allocation log contribution. The allocation score sums those contributions and divides by observed deaths. A county with zero observed and predicted deaths contributes zero.

performance.csv aggregates 17 comparisons. chain_scores.csv and temporal.json distinguish Monte Carlo error from variability across geographic groups. The chain SE uses independent chain-score variances from each model divided by four and added before taking the square root. contrast.csv retains paired differences and leave-one-score-out means. blocks.csv uses the ten fixed groups, with seed 810257 for paired group resampling. influence.csv includes each same-node refit and the 99-county comparison. R_validation.csv provides numeric comparisons and absolute tolerances. The aggregate SQLite companion contains the 25 CSV tables and a paired-score view.

```sql
SELECT block, count(*) AS counties, avg(delta) AS log_score_difference
FROM paired GROUP BY block ORDER BY block;
```

See the [frozen protocol](Protocol.md) and the [scientific report](../report/Study.pdf) for estimands, priors and limitations.

## Post-review supplement

The [precision guide](Precision.md) explains the 200 side-by-side records, directional counts, pointwise and simultaneous uncertainty, seeds and independent checks. The original local.csv and all other primary tables are frozen. Use precision.csv for the paired comparison, precision_run.json for completion and reproducibility data and precision_validation.csv for numerical tolerances.
