# Reproduction and independent checks

## Fast offline checks

In the unmodified standalone directory, run `python -B verify.py` with Python 3.10 or newer. This reads only the standard library. It checks the manifest, identities from the frozen records that refer to public files, county and graph calculations, aggregated scores, diagnostic thresholds, atlas fields, embedded report images and local documentation links. Use a separate copy for regeneration. An offline verifier cannot authenticate the provenance of a replacement manifest on its own. Use the archive hash supplied separately.

The sibling private-review directory has an optional, additional verification program. It checks the full forecast lock, study distribution contents after extraction, actual retained draws and SQLite identities. Its instructions are in Review.md. No study code depends on this sibling to refit the models.

## Reproduce only the precision supplement

The supplementary investigation is independent of model fitting. Start in a fresh copy with the original distributed inputs. Use the pinned analysis environment, base R and the thread settings below. No network connection is required. The [plan](Precision-plan.md) and [lock](../evidence/precision_lock.json) accompany this edition. Both period runs validate the original input bytes before drawing maps. Use `python -B verify.py` first.

```powershell
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:PYTHONUTF8="1"
python -B code/precision.py 0
python -B code/precision.py 1
python -B code/precision_summary.py
Rscript --vanilla code/precision_verify.R
python -B code/precision_figure.py
python -B code/12_atlas.py
```

The period arguments select 1974–78 and 1979–84 respectively. Each creates one local checkpoint in private/precision. Restarting the same command resumes from the last complete checkpoint. Keep the same NumPy version and the same inputs. Never run two processes for the same period in one copy. The original execution ran the two independent periods concurrently. The summary requires two complete streams, reconstructs both directional counts by replaying the original streams, and exports aggregate comparisons. The R check uses the resulting binary arrays. The visualization and report steps do not rerun simulations. To inspect without simulation, use the distributed CSV, offline verifier and private review companion.

## Reconstruct the primary analysis

Work from the root of a **new copy** of this standalone directory. Use a short path and an empty private directory. The steps create local working files and replace aggregate exports within that copy. The two original evidence records and the separate supplementary lock are preserved as historical records. New run locks appear under private/index. They are deliberately write-once to prevent accidentally substituting results after evaluation. Do not use Python optimization flags.

The original analysis used 64-bit Python 3.13.17, NumPy 2.5.5, SciPy 1.18.1, pandas 3.1.1, Matplotlib 3.11.2, Shapely 2.1.2 and pyproj 3.7.2 on Windows. R 4.3.3 base and stats read the R object and verify results. The reporting environment used Python 3.12.14 with Pillow 13.0.0, reportlab 4.4.9 and pypdf 6.21.4. SQLite 3.37+ supports strict tables. Use the two pinned requirement files in separate disposable environments as appropriate. The examples below name the analysis interpreter python and the reporting interpreter report-python. Substitute their local executable names. Use the same one-thread settings for both. No installed R spatial packages, remote inference, geocoding or API credentials are needed.

```powershell
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
$env:OMP_NUM_THREADS="1"
$env:NUMEXPR_NUM_THREADS="1"
$env:BLIS_NUM_THREADS="1"
$env:PYTHONUTF8="1"
$env:MPLBACKEND="Agg"
python -B code/00_fetch.py
Rscript --vanilla code/01_extract.R
python -B code/02_geography.py
python -B code/03_plan.py
python -B code/04_fit.py
python -B code/diagnose.py
```

Run one step at a time and check exit status. Only 00_fetch requires HTTPS unless you already have the two pinned archives in private/source. It checks both hashes and extracts named members only. The R step writes a restricted intermediate table for representation checks. The geography script exports an early-only design with later births and separates later deaths. Source objects contain both windows, so this is a procedural separation. For each model and chain 04_fit writes a completed array atomically and skips existing files on resumption. Reuse them only under the same specification and input hashes.

**Convergence gate.** The first diagnostic pass on the study machine identified one divergence for BYM2_smallest. If the diagnostic assertion fails, inspect results/checks.csv and results/chains.csv. For this same failure, run `python -B code/recover.py` once and repeat `python -B code/diagnose.py`. The correction archives the old draws, changes seeds and multiplies the adapted step by 0.63 for every chain of a failing configuration. Investigate any different failure before proceeding. Passing thresholds are in the [protocol](Protocol.md). If a new platform passes on the first run, no correction is necessary. Never proceed to the next step if diagnostics fail.

```powershell
python -B code/05_freeze.py
python -B code/06_score.py
python -B code/07_spatial.py
python -B code/08_integrate.py
python -B code/09_draws.py
Rscript --vanilla code/10_verify.R
python -B code/11_graphics.py
python -B code/14_database.py
```

The database program requires a new output file. It reconstructs the original 25-table database. Supplementary outputs remain separate. Run the locked supplement on the distributed inputs in a separate copy to avoid differences in the regenerated primary hashes. The final atlas and report require both primary and supplementary results. For the distributed, complete results, execute `python -B code/12_atlas.py` to regenerate the atlas. For optional report regeneration on the pinned run use the reporting environment.

```text
report-python -B code/13_report.py
report-python -B code/check_editions.py
node code/check_browser.cjs --report
```

The narrative is an authored record specific to the accepted draws. The report script checks the primary estimate and assembles that record, including fixed tables and text. Review every numerical statement before adapting to another sample, seed, platform or new run. The optional browser check uses Node, Playwright and an installed Chrome. Create the private/pages folder for local proofs before the optional browser check. The HTML report and atlas work offline without these development tools. Reports share their content with the PDF through the same generation source.

## Interpretation of reproducibility

The scale matrix uses numerical eigendecomposition. Legitimate sign or basis changes, linear algebra implementations, distribution generators and floating-point differences can alter trajectories and simulation results. Replication of a posterior targets agreement within Monte Carlo uncertainty. Exact file identity applies to this distributed run. Timings and internal timestamps necessarily change on recomputation. The code records seeds, chain counts, simulation settings and complete diagnostics. No assumption of exact hash equality between independently refitted chains is required.

The independent R checks compare the same draws and the same observations across implementations. The quadrature check uses no saved draws until comparison. Both checks are internal to this project. The private review material includes the retained arrays to permit independent scoring without another sampling run.
