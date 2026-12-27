# Spatial epidemiology and Bayesian disease mapping

**Study 08 · v1.0 · Historical North Carolina**

Can a map that captures geographic clustering also estimate mortality in a later period? We studied sudden infant mortality in all 100 North Carolina counties across two historical windows. The smallest county recorded 248 early births, the largest 21,588. That difference in precision matters when interpreting a rate map.

[Scientific report (PDF)](report/Study.pdf) · [HTML report](report/Study.html) · [Interactive atlas](atlas/index.html) · [Protocol](docs/Protocol.md) · [Reproduction](docs/Reproduce.md) · [Results guide](docs/Results.md)

**For the interactive views**, download the repository and open `atlas/index.html` or `report/Study.html` locally. The atlas includes 13 layers, county lookup and keyboard navigation. Both HTML files work offline.

![Early BYM2 posterior interval widths and probabilities of exceeding the state rate](figures/07_uncertainty.png)

## What the study found

**Clustering was detectable in both periods. Spatial borrowing showed no clear advantage over the matched independent hierarchy for later prediction.** The average county difference in log predictive mass, BYM2 minus IID, was −0.0347 nats. The central 95% geographic resampling band was −0.0826 to +0.0217. This band describes reweighting ten geographic groups with the observed predictions fixed.

| Forecast | Mean log score ↑ | Rate MAE ↓ | 90% count coverage |
|---|---:|---:|---:|
| State rate | −2.5025 | 0.884 | 85% |
| Raw county rate | −∞ | 1.186 | 74% |
| Independent Jeffreys | −2.6900 | 1.264 | 90% |
| Empirical Bayes | −2.4116 | 0.874 | 92% |
| Independent Poisson hierarchy | −2.4155 | 0.892 | 93% |
| Spatial BYM2 | −2.4502 | 0.931 | 88% |

Rates use deaths per 1,000 live births. Nine counties recorded later deaths after none in the early period. The direct plug-in forecast assigned those events zero probability. Empirical Bayes had the highest observed main log score. The study retained [all 17 comparisons](results/performance.csv), including alternative graphs, priors and omission refits.

The observed statewide rate declined from 2.021 to 1.979 per 1,000. Absolute forecasts conditioned on later birth counts. Only the separate retrospective allocation calculation used the observed later total. The correlation between county rate rankings was 0.299.

![Observed rates and county contributions to the later log score comparison](figures/08_transfer.png)

## Local clustering and simulation precision

The primary birth-adjusted global Moran statistics were 0.259 and 0.141. Both passed the prespecified two-period Holm rule. Across a separate family of 200 local tests, no original adjusted estimate met 0.05.

**Post-review precision sensitivity.** A separate plan fixed 10 million multinomial maps per period. The original and supplementary estimates are shown together. Both columns of adjusted probabilities use Holm across both windows.

| Early county | Original Holm | Supplementary Holm | 95% simultaneous Monte Carlo band for supplement |
|---|---:|---:|---:|
| Northampton | 0.08000 | 0.05064 | 0.04532–0.05628 |
| Robeson | 0.08000 | 0.07490 | 0.06842–0.08171 |

Northampton’s band spans 0.05. Simulation error still leaves the precise threshold decision uncertain. Both runs had zero adjusted point estimates at or below 0.05. The supplement changed no primary estimate or forecast.

[Supplementary plan](docs/Precision-plan.md) · [Methods and side-by-side results](docs/Precision.md) · [All 200 comparisons](results/precision.csv) · [R checks](results/precision_validation.csv)

## Scope and evidence

The [spData release](https://CRAN.R-project.org/package=spData) supplies historical county totals, neighbor lists and geographic boundaries. The [spdep account](https://r-spatial.github.io/spdep/articles/sids.html) dates the windows from July 1974 through June 1978 and July 1979 through June 1984. See [data provenance](docs/Sources.md) and [attribution and reuse](NOTICE.md).

This is one retrospective transition in the same counties with known later birth volumes. An initial source preview included six later counts and the literature described later results. Those values were excluded from tuning and model selection. The [forecast lock](evidence/forecast_lock.json) preceded performance scoring. Historical aggregate data cannot establish individual risks, group differences, causal mechanisms or contemporary clinical recommendations.

## Verify the release

Run `python -B verify.py` from an unmodified copy with Python 3.10 or newer. The standard-library verifier checks [file hashes](MANIFEST.sha256), observed statistics, score arithmetic, local adjustments, atlas data and embedded figures offline. The [verification record](evidence/Validation.md) describes separate R calculations, deterministic integration, posterior diagnostics and a corrected sampling failure.

The portfolio owner directs the research and retains responsibility for interpretation and publication. Codex assisted with implementation, computation, verification and writing. ChatGPT assisted with scientific review, including the precision question. This is a research portfolio project without external peer review or clinical endorsement.
