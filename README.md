# TOE-IE-ESG calibration-based simulation · v2.2

**[Download the revised replication package](Supplementary_File_1_v2.2_Revision.zip)** · [Figures 1–4 in PDF and PNG](DS_Figures_1-4.zip) · [Technical notes](docs/Appendix_A_Technical_Notes.md)

Nguyen Tien Minh and Do Huu Hai

*An integrated TOE-IE-ESG framework linking ESG performance and managerial cognition to digital transformation quality in small and medium-sized enterprises*

*Discover Sustainability*

The study uses 500 simulated observations to illustrate a theoretical framework. The results describe the calibrated model and do not establish effects in real firms.

The revision retains the [v2.2 simulation](simulate.py), the reference dataset and all ten original result files from [commit 1a07100](https://github.com/haidh1975/TOE-IE-ESG-Simulation/commit/1a0710077c9634b95279b2e077bb4506b72dccda). The separate [presentation script](reproduce_presentation.py) computes the ten Table 2 medians and draws the four revised figures. The original archives remain available below.

## Reproduce the revised files

Use a working copy of the repository or open the extracted `toe_ie_esg_simulation` folder. Run the commands from the directory containing `simulate.py`. Use a fresh virtual environment so that dependency versions are easy to record.

**To rebuild Table 2 and Figures 1–4 from the supplied outputs**, run

```bash
python -m pip install -r requirements-presentation.txt
python reproduce_presentation.py
```

**To regenerate the data and all numerical results first**, run

```bash
python -m pip install -r requirements.txt -r requirements-presentation.txt
python simulate.py --seed 42 --n 500 --all --reps 500
python reproduce_presentation.py
```

The simulation writes into `outputs/`. Keep the downloaded archive intact for comparison. The simulation also creates preliminary plots with descriptive filenames. For the article use the numbered PDFs below. The older plotting scripts in `outputs/figures/` are retained for historical reference and can overwrite the revised figures if run.

| Revised output | How to read it |
|---|---|
| [Table 2 with medians](outputs/table2_with_medians.csv) | The script calculates medians from the unrounded standardized scores before formatting the table. |
| [Figure 1](outputs/figures/Fig1.pdf) | Dashed arrows indicate moderation. H4 targets the ESG–substantive digitalization path. H1c runs through financing constraints. H5 was not estimated. |
| [Figure 2](outputs/figures/Fig2.pdf) | From low to high myopia, the conditional slopes are +0.296 and +0.032 for substantive digitalization and −0.056 and +0.146 for strategic digitalization. The common legend sits below both panels. |
| [Figure 3](outputs/figures/Fig3.pdf) | The indirect effect is +0.037. The 95% bootstrap percentile interval is [0.010, 0.069], as in Table 8. |
| [Figure 4](outputs/figures/Fig4.pdf) | H1c (path a) and H2 overlap. Among the sample sizes examined, H3a first exceeds 0.80 at n = 4,000 (0.980). H3b remains below 0.80 at that size (0.673). |

## Supplementary packages

| Package | Purpose |
|---|---|
| [v2.2 revision](Supplementary_File_1_v2.2_Revision.zip) | Current submission package with the simulation, outputs, median table, figure script and numbered vector PDFs. |
| [Original v2.2](Supplementary_File_1_Code_v2.2.zip) | Preserved numerical baseline with earlier artwork. |
| [v2.1](Supplementary_File_1_Code_v2.1.zip) | Historical package before the HTMT and Monte Carlo evaluation corrections. |
| [v2.0](Supplementary_File_1_Code.zip) | Historical package before the mediation and conditional-slope corrections. |

## Version 2.2 — current release

Two corrections to the released code. Neither touches the theoretical framework, the
imposed parameters, the structural equations, the seed or the sample size. v2.1 is
retained as a historical version.

| # | Problem in v2.1 | Fix in v2.2 |
|---|---|---|
| 1 | `htmt_matrix()` averaged **signed** component correlations, so `table4b_htmt.csv` contained negative entries. | Absolute values are taken for every component correlation in both the heterotrait and the monotrait averages. Values now range 0.034–0.567; the maximum is unchanged. |
| 2 | The Monte Carlo scored H1c against `FC_ESG = −0.180`, defined on the raw financing-constraint scale, while the fitted coefficient is estimated on `z(FC)`. The scale gap was recorded as bias (−0.036) and depressed coverage (0.786). | The target is rescaled per replication by `SD(FC_raw)` with `ddof = 0`. Bias **0.001**, RMSE **0.030**, coverage **0.944**. The DGP equation and the imposed coefficient are unchanged; the correction concerns the Monte Carlo evaluation scale only. |

Only `table4b_htmt.csv`, `tableA3_monte_carlo_performance.csv` and the header of
`tables5to8_ols_results.txt` change. Table 8 and all primary-sample results reproduce
unchanged.

## Version 2.1 — historical

Three corrections, all confined to the H1c mediation and the Figure 2 slopes. The
imposed parameters, the data-generating structure and the Monte Carlo design are
unchanged, and Tables 2, 3, 4, 4b, A2 and A4 and the reference dataset reproduce
byte-for-byte against v2.0.

| # | Problem in v2.0 | Fix in v2.1 |
|---|---|---|
| 1 | The total effect `c` was read from `M1_SubstDig_baseline`, which already contains `FC`. A path estimated while controlling for the mediator is not a total effect. The a-path model (`FC ~ ESG + SA_index + ROA + Leverage`) and the b/c′ model also carried different covariates, so `a`, `b`, `c` and `c′` were not mutually compatible. | All four paths now use one covariate set, `MED_X`, with `FC` excluded from the `c` equation and included in the `c′` equation. A third model, `M5c_SubstDig_total`, supplies `c`. The decomposition `c = c′ + a·b` now closes to machine precision (residual 2.2e-16). |
| 2 | `_simple_slope` computed conditional slopes as `β_x ± β_int`. The interaction regressor is the **standardized** product `z(ESG×Myopia)`, so the derivative carries a `1/SD(raw product)` factor that was omitted. | The divisor is applied. With `SD = 0.9752`, the substantive-digitalization slopes are `+0.295653` and `+0.032451` (previously `+0.2924` and `+0.0357`). |
| 3 | `SA_index` was described as a deterministic function of `lnSize` and `Age`. It is a deterministic function of `lnSize`, `lnSize²` and `Age`, so the three are not exactly collinear. | The comment states the real reason for omitting it: `R²(SA ~ lnSize + Age) = .995` and VIFs of 221, 148 and 81. Adding `SA_index` back moves `c`, `a`, `b` and `c′` by less than `.0004`, because `ESG` and `FC` have VIFs near 1. |

Only four outputs move, all through the H1c path: `table8_indirect_effect.txt`,
`tables5to8_ols_results.txt`, and the H1c rows of `table9_hypotheses.csv`
(β −0.210 → −0.212) and `tableA3_monte_carlo_performance.csv`
(bias −0.035 → −0.036, RMSE 0.047 → 0.048, coverage 0.776 → 0.786).

---

## Version 2.0 — what changed from v1.0 and why

Revision-3 reviewers correctly established that v1.0 outputs did **not** match the
manuscript. All causes were diagnosed and fixed:

| # | Problem in v1.0 | Fix in v2.0 |
|---|---|---|
| 1 | Construct scores were generated, rescaled, then **re-generated as noisy item means** and analysed. This second measurement layer attenuated every coefficient (reliability ≈ .75) and shifted all means, so fitted estimates could never equal imposed parameters. | Regressions are estimated on the **generated construct scores** — the level at which anchor parameters are defined. Item indicators are a **separate layer used only for the measurement check** and are never used in estimation. Imposed *and* recovered parameters are both reported. |
| 2 | **`ESG → FC` was never encoded.** FC depended only on size and age, both independent of ESG, so the true effect was exactly zero and H1c could not hold. | The H1c mechanism is now **encoded ex ante and explicitly** (`FC_ESG = −0.180`), justified by sustainability-linked credit access (Guo et al. 2026). The indirect effect is **bootstrapped directly** (5,000 draws), not inferred. |
| 3 | Index called **Kaplan-Zingales**. | It is the **SA index** (Hadlock & Pierce 2010). Corrected. `Size = ln(total assets)`, `Age = years since founding`. |
| 4 | **HTMT reported but never computed.** | HTMT is now computed from the retained item matrix. |
| 5 | Single-item **ESG appeared in α/CR/AVE**. | ESG is excluded; α, CR and AVE are undefined for one indicator. |
| 6 | Sensitivity applied **one common multiplier** to all coefficients and reported only sign retention. | Each coefficient is perturbed **independently**; the script reports **empirical power, mean recovered β, bias, RMSE and 95% CI coverage**, plus a power curve across sample sizes. |
| 7 | `TechF`, `EnvF` and the controls appeared in manuscript equations but **were never generated**. | All are generated and entered in the fitted models. |
| 8 | Text said **"clustered at firm level"**; code used HC3. | Everything now says **HC3 heteroskedasticity-robust**. |

The common covariate set omits the SA index. Its dependence on lnSize, lnSize² and Age is discussed in the v2.1 notes above.

## Interpreting power at n = 500

At **n = 500**, only **H1c** and **H2** are reliably recovered (power = 1.00).
The interaction hypotheses are **not** reliably detectable:

| Hypothesis | Empirical power at n = 500 |
|---|---|
| H1a ESG → Substantive digitalization | 0.65 |
| H1b ESG → Strategic digitalization | 0.19 |
| H1c ESG → Financing constraints | **1.00** |
| H2 Substantive dig. → Performance | **1.00** |
| H3a ESG × Myopia → Substantive dig. | 0.27 |
| H3b ESG × Myopia → Strategic dig. | 0.13 |
| H4 ESG × IndivF → Substantive dig. | 0.74 |

These figures come from `tableA3_monte_carlo_performance.csv`, in which every
coefficient is perturbed independently, so they incorporate parameter uncertainty as
well as sampling variability. `tableA4_power_curve.csv` holds the coefficients fixed
at their imposed values and therefore reports slightly higher power at the same
n = 500 (H1a .70, H1b .21, H3a .28, H3b .17, H4 .77). Both are correct; they answer
different questions, and the manuscript uses the perturbed values because they are
the more conservative of the two.

A single replication can cross p < .05 by a favourable draw when power is this low,
so **Table 9 decisions are power-aware**: a path is called reliably recovered only if
it is significant *and* power ≥ .80. This is a substantive finding, and the required sample size differs by path (see
`tableA4_power_curve.csv`): **H4** already reaches 0.983 power at n = 1,000; **H3a**
first exceeds 0.80 at n = 4,000; **H3b** remains below 0.80 even at n = 4,000. The
blanket figure of n ≈ 2,000–4,000 previously quoted here was wrong for H4.

---

## Simulation options

| Flag | Effect |
|---|---|
| `--seed 42` | Seed used for the manuscript (default) |
| `--n 500` | Sample size used for the manuscript (default) |
| `--sensitivity` | Monte Carlo performance study (power/bias/RMSE/coverage) |
| `--power` | Power curve across n = 250…4,000 |
| `--all` | Both of the above |
| `--reps 500` | Monte Carlo replications |

## Output → manuscript map

| Output file | Manuscript element |
|---|---|
| `reference_dataset.csv` | The N = 500 analysed dataset |
| `table2_descriptives.csv` | Table 2 summary before adding medians |
| `table2_with_medians.csv` | Complete Table 2 from the presentation script |
| `table3_correlations.csv` | Table 3 |
| `table4_measurement_check.csv` | Table 4 (α, CR, AVE) |
| `table4b_htmt.csv` | Table 4b, 21 distinct HTMT ratios. Reflect across the diagonal to obtain the full matrix and take each row maximum for Table 4. |
| `tables5to8_ols_results.txt` | Tables 5–8 (Models M1–M5c) |
| `table8_indirect_effect.txt` | Table 8 — H1c **partial**-mediation decomposition (c, a, b, c′, a·b, proportion mediated = 17.8%) |
| `table9_hypotheses.csv` | Table 9 (power-aware decisions) |
| `tableA2_imposed_parameters.csv` | Appendix Table A2 |
| `tableA3_monte_carlo_performance.csv` | Appendix Table A3 |
| `tableA4_power_curve.csv` | Appendix Table A4 |
| `figures/Fig1.pdf` to `figures/Fig4.pdf` | Revised manuscript figures |

## Calibration and recovery

The regressions use the generated construct scores. The separate item layer checks measurement calibration. Table A3 reports both imposed and recovered coefficients. Absolute bias is at most 0.005, including H1c, whose mean bias is 0.001 after standardizing the target in each replication.

## Anchor studies

| Source | Parameters used |
|---|---|
| Ramos-Vecino et al. (2026), *Sustain Technol Entrep* 5:100136 | β(IndivF→Dig) ≈ .302; β(Dig→Perf) ≈ .549 |
| Guo C, Wang Y, Yang Z (2026), *Energy Convers Manag X* 31:101947 | β(ESG→Substantive) ≈ .11; β(Myopia) ≈ −.082; β(ESG×Myopia) ≈ −.058 |
| Nykänen N, Vuori T, Luoma J (2026), *Long Range Plan* 59:102637 | ≈ 50% opportunity-dominant cognitive schemas |
| Hadlock & Pierce (2010), *Rev Financ Stud* 23(5):1909–1940 | SA index |

## Environment and citation

The [simulation requirements](requirements.txt) and [presentation requirements](requirements-presentation.txt) list the Python dependencies. For matching figure typography, install Liberation Sans in regular and bold weights. The script falls back to Arial or DejaVu Sans. Font substitution, PDF timestamps and platform-specific floating-point rounding can affect file comparisons.

See [CITATION.cff](CITATION.cff) for the software citation. The article title and author order appear at the top of this page.

## License

MIT — see `LICENSE`.

## Contact

Do Huu Hai (corresponding author) · ORCID 0000-0001-5811-7154 · haidh1975@gmail.com
