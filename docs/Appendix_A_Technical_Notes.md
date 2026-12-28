# Appendix A — Technical Notes (v2.2, AUTHORITATIVE)

*Sections A.1–A.4 describe the data-generating structure, which is unchanged across
releases. Sections A.5, A.6 and A.8 document the corrections introduced in **v2.1**
(the mediation specification, the SA-index rationale and the conditional-slope
divisor). Sections A.7 and A.7b document the corrections introduced in **v2.2** (the
H1c Monte Carlo evaluation scale and the HTMT absolute-correlation fix).*

## A.1 Design decision

Regressions target the **generated construct scores**, because that is the level at
which the anchor-study parameters are defined. Item indicators are generated in a
**separate layer used only for the measurement calibration check** and never enter
any regression. Analysing noisy item means (the v1.0 approach) attenuated every
coefficient and was the principal cause of the v1.0 manuscript–code mismatch.

## A.2 Imposed parameters

All structural coefficients are declared in the `TARGETS` dictionary at the top of
`simulate.py` — a single source of truth. `tableA2_imposed_parameters.csv` is written
directly from it.

Table A2 reports the imposed structural coefficients. Selected values are
SD_ESG +0.110, SD_Myopia −0.082, SD_IndivF +0.300, SD_FC −0.188,
SD_ESGxMyopia −0.058, SD_ESGxIndivF +0.115, StD_ESG +0.043,
StD_ESGxMyopia +0.037, OP_SubstDig +0.549, FC_ESG −0.180 and FC_SAindex +0.600.
In Fig. 1, H4 labels the interaction SD_ESGxIndivF. The main effect SD_IndivF
has no hypothesis label. Table 5 gives the fitted coefficients in Model 2,
+0.162 and +0.267, respectively. The two coefficients serve different roles.

These values are unchanged in v2.1. No imposed parameter, distribution or structural
equation was altered between v2.0 and v2.1.

## A.3 Generation procedure

1. **Exogenous constructs** — ESG ~ TN(4.24, .65²) on [1,9]; Myopia ~ |N(0,.091²)| on
   [.01,.40]; IndivF ~ TN(3.09,.87²); OrgF ~ TN(3.20,.80²); TechF ~ TN(3.15,.82²);
   EnvF ~ TN(3.05,.85²); ln(Size) ~ N(3.50,.80²); Age ~ Gamma(2,8);
   ROA ~ N(.045,.060²); Leverage ~ Beta(2,3). Mutually independent by construction.
2. **Financing constraints** — SA index (Hadlock & Pierce 2010):
   `SA = −0.737·ln(Size) + 0.043·ln(Size)² − 0.040·Age`;
   then `FC = +0.600·z(SA) − 0.180·z(ESG) + ε`, ε ~ N(0,.55²).
   The ESG→FC path is encoded **explicitly and ex ante**; it did not exist in v1.0.
3. **Endogenous constructs** — structural equations with the imposed coefficients and
   residual SDs σ(SubstDig)=.92, σ(StratDig)=.96, σ(OpPerf)=.80.
4. **Measurement layer (check only)** — `x_ij = λ·L_i + √(1−λ²)·ε_ij`, λ ≈ .74–.82.
5. **Interactions** — z-standardised products of standardised constituents.
   This standardisation matters for interpretation and is discussed in A.8.

## A.4 Monte Carlo performance and power

Each coefficient is perturbed **independently** by Uniform(0.8, 1.2) over 500
replications. Reported per hypothesis: imposed mean, recovered mean, bias, RMSE,
empirical power, 95% CI coverage.

Absolute bias is small for all seven paths (|bias| ≤ .005, coverage .940–.962), H1c
included (bias 0.001, RMSE 0.030, coverage 0.944). Releases before v2.2 reported H1c
as an exception; that figure came from a scale mismatch in the evaluation, corrected
in v2.2 and explained in A.7.

**Table A3.** Empirical power at n = 500 with varying coefficients is 0.648 for H1a,
0.194 for H1b, 1.000 for H1c (path a), 1.000 for H2, 0.266 for H3a, 0.134 for H3b
and 0.742 for H4. Table 9 uses these values. Table 8 assesses a × b separately.

**Table A4 and Fig. 4.** The power curve uses 300 replications per sample size
with fixed coefficients. Among the sample sizes examined, power for H3a first
exceeds 0.80 at n = 4,000 (0.980, up from 0.753 at n = 2,000). H3b remains
below 0.80 at n = 4,000 (0.673). H4 reaches 0.983 at n = 1,000. The H1c
(path a) and H2 curves coincide at 1.000. The source is `tableA4_power_curve.csv`.
Tables A2–A4 follow the numbering of the source files. The manuscript uses
A.2, A.3 and A.4 for appendix sections.

---

# v2.1 and v2.2 corrections

Sections A.5, A.6 and A.8 document what changed in **v2.1**; sections A.7 and A.7b
document what changed in **v2.2**. Sections A.1 to A.4 describe the data-generating
structure, which is unchanged across all three releases, and A.4 retains the v2.0
account of the Monte Carlo design for continuity, updated only where v2.2 superseded
it.

## A.5 The `MED_X` common covariate specification

### Why the v2.0 mediation was not identified

In v2.0 the total effect `c` was read from `M1_SubstDig_baseline`. That model already
contains `FC` as a regressor. A path estimated while holding the mediator fixed is a
direct effect, not a total effect, so `c` and `c′` were both direct effects obtained
under different covariate sets.

The three equations also disagreed on controls:

| Path | v2.0 model | Covariates |
|---|---|---|
| `c` | `M1_SubstDig_baseline` | Myopia, IndivF, OrgF, TechF, EnvF, **FC**, lnSize, Age, ROA, Leverage |
| `a` | `M5a_FC_on_ESG` | **SA_index**, ROA, Leverage |
| `b`, `c′` | `M5b_SubstDig_with_FC` | IndivF, OrgF, lnSize, Age, ROA, Leverage |

With different conditioning sets the quantities are not comparable, and the
decomposition `c = c′ + a·b` has no reason to hold.

### The v2.1 specification

v2.1 defines one covariate set and uses it in every equation:

```python
MED_X = ("Myopia + IndivF + OrgF + TechF + EnvF + "
         "lnSize + Age + ROA + Leverage")
```

| Model | Equation | Supplies |
|---|---|---|
| `M5c_SubstDig_total` | `SubstDig ~ ESG + MED_X` | `c`, the **total effect**, FC absent |
| `M5a_FC_on_ESG` | `FC ~ ESG + MED_X` | `a` |
| `M5b_SubstDig_with_FC` | `SubstDig ~ ESG + FC + MED_X` | `b` and `c′`, the **direct effect**, FC present |

The only difference between the `c` equation and the `c′` equation is the presence of
`FC`. Everything else is held identical. Under OLS this is exactly the condition under
which the decomposition is an algebraic identity rather than an approximation, and the
realised residual is `|c − (c′ + a·b)| = 2.2e-16`, i.e. machine precision.

### Results at seed 42, N = 500

| Quantity | Estimate |
|---|---|
| `c` total | **+0.20864** |
| `a` ESG → FC | **−0.21237** |
| `b` FC → SubstDig | **−0.17492** |
| `c′` direct | **+0.17149** |
| `a·b` indirect | **+0.03715** |
| `c′ + a·b` | **+0.20864** |
| Proportion mediated | **17.8%** |

The sample product a × b is +0.03715. The mean of 5,000 bootstrap products
is +0.0369. Both round to +0.037. The 95% percentile limits round to
[0.010, 0.069] in Table 8 and Fig. 3. The archived numerical output gives
[0.0100, 0.0690] to four decimals.

Because `c′` remains significant and the indirect path carries a minority of the total
effect, the pattern is **partial** mediation. The proportion is computed, not assumed.

### Reading the rounded figures

The displayed values of `c′` (+0.171) and `a·b` (+0.037) sum to +0.208.
Rounding the total directly gives +0.209. The decomposition holds before rounding,
as stated in Section 5.6 and the caption of Fig. 3.

## A.6 Why `SA_index` is omitted from `MED_X`

The v2.0 code comment said `SA_index` was omitted because it is a deterministic
function of `lnSize` and `Age`. That statement was wrong, and the correction matters
because it changes the reason for the choice.

`SA` is a deterministic function of `lnSize`, **`lnSize²`** and `Age`. A model
containing only the linear terms does not span the quadratic one, so the three
regressors are **not** exactly collinear:

```
R²(SA ~ lnSize + Age)              = 0.995
R²(SA ~ lnSize + lnSize² + Age)    = 1.000
```

Entering all three together is therefore estimable, but severely ill-conditioned.
Variance inflation factors in that specification:

| Regressor | VIF |
|---|---|
| `SA_index` | **221** |
| `Age` | **148** |
| `lnSize` | **81** |
| `ESG` | 1.03 |
| `FC` | ≈ 1 |

The focal paths are unaffected because `ESG` and `FC` sit outside the
ill-conditioned block. Re-estimating all three mediation equations with `SA_index`
added changes `c`, `a`, `b` and `c′` by **less than 0.0004**:

| Path | without `SA_index` | with `SA_index` | change |
|---|---|---|---|
| `c` | +0.2086 | +0.2086 | < 0.0001 |
| `a` | −0.2124 | −0.2124 | < 0.0001 |
| `b` | −0.1749 | −0.1753 | 0.0004 |
| `c′` | +0.1715 | +0.1713 | 0.0002 |

`SA_index` is omitted to keep the control block interpretable, not because its
inclusion would change any conclusion. The data-generating structure places `SA` in
the `FC` equation only, so its exclusion from the `SubstDig` equations is also
consistent with how the data were generated.

## A.7 H1c in the Monte Carlo study

### A scale mismatch in the evaluation, now corrected

Earlier versions reported H1c as an exception: bias −0.036, RMSE 0.048, coverage
0.786, against |bias| ≤ 0.005 and coverage 0.940–0.962 for the other six paths. That
deviation was attributed to the behaviour of a standardised mediator and described as
an intrinsic property of the design. **That attribution was wrong.**

The cause was a scale mismatch in the scoring, not in the estimator. Financing
constraints are generated on a raw scale,

```
FC_raw = 0.600·z(SA) + (−0.180)·z(ESG) + ε,   ε ~ N(0, 0.55²)
```

and then standardised before estimation, so the fitted model regresses on `z(FC)`.
The Monte Carlo was comparing the recovered coefficient against the imposed value
`FC_ESG = −0.180`, which is defined on the raw scale. The two are not the same
quantity, and the gap between them was being recorded as bias.

### The correction

The target is now rescaled inside each replication by the realised standard deviation
of the raw financing-constraint variable, using the same `ddof = 0` convention as the
`z()` function in the code:

```
target_standardised = FC_ESG / SD(FC_raw)
```

`build_dataset` carries that standard deviation on the returned frame
(`df.attrs["sd_FC_raw"]`) so the scaling is replication-specific rather than applied
as a single constant.

### Result

| Statistic | Before correction | After correction |
|---|---|---|
| Imposed (mean, on fitted scale) | −0.180 | **−0.217** |
| Recovered (mean) | −0.216 | −0.216 |
| Bias | −0.036 | **0.001** |
| RMSE | 0.048 | **0.030** |
| 95% CI coverage | 0.786 | **0.944** |
| Empirical power | 1.00 | 1.00 |

H1c now behaves like the other six paths. There is no anomaly to explain, and the
earlier discussion of a large bias in a standardised mediator is withdrawn.

### Scope of the change

No structural equation, imposed parameter, seed or sample size was altered. Only the
yardstick used to score the Monte Carlo changed. The primary-sample results are
untouched: Table 8 and the H1c row of Table 9 are byte-identical to the previous
release, and `reference_dataset.csv`, `table2_descriptives.csv`,
`table3_correlations.csv`, `table4_measurement_check.csv`, `table8_indirect_effect.txt`,
`table9_hypotheses.csv`, `tableA2_imposed_parameters.csv` and
`tableA4_power_curve.csv` all reproduce unchanged. Only
`tableA3_monte_carlo_performance.csv` and `table4b_htmt.csv` move.

### A.7b HTMT computed on absolute correlations

A second correction in the same release. `htmt_matrix()` averaged **signed**
correlations, which produced negative HTMT entries in `table4b_htmt.csv` — for
example −0.054 between strategic digitalization and the organizational factor. HTMT
is a ratio of average **absolute** correlations (Henseler, Ringle & Sarstedt 2015), so
`abs()` is now applied to every monotrait and heterotrait element before averaging.
The arithmetic is otherwise unchanged.

All 21 distinct off-diagonal ratios are positive and range from 0.034 to 0.567.
The largest ratio is for substantive digitalization and operational performance.
Table 4b mirrors these ratios by construct name. The row maxima in Table 4 order
are 0.327, 0.567, 0.123, 0.130, 0.064, 0.089 and 0.567. In this simulation,
HTMT is a calibration check. The script computes HTMT and Cronbach’s alpha from
the generated items, and CR and AVE from the prespecified loadings.

## A.8 Conditional slopes with a standardised interaction

The interaction regressor is `z(ESG×Myopia)`, not the raw product. The derivative of
the standardised product with respect to `ESG` therefore carries a `1/SD` factor:

```
∂Ŷ/∂ESG = β_ESG + β_int · Myopia / SD(ESG×Myopia)
```

For Fig. 2, Model 2 holds the Individual Factor at its mean. Model 3 contains
no ESG × Individual Factor interaction. Both panels use the population SD of
the product (0.975218 at seed 42) and the unrounded estimates.

| Panel | Interaction β | Low myopia (−1 SD) | High myopia (+1 SD) |
|---|---:|---:|---:|
| (a) Substantive digitalization, Model 2 | −0.128 | +0.296 | +0.032 |
| (b) Strategic digitalization, Model 3 | +0.098 | −0.056 | +0.146 |

The high-myopia slope in panel (a) is approximately +0.03245134. Rounding once
to three decimals gives +0.032. The slopes in panel (a) imply an attenuation of
about 89%. The two panels have different vertical scales. The common origin
allows comparison of slopes and does not imply equal fitted intercepts.
The earlier v2.0 implementation omitted the divisor and reported +0.292 and
+0.036. The current implementation uses the divisor. The manuscript figures
are the numbered PDFs produced by `reproduce_presentation.py`.
