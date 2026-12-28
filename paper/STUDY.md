# How much does economic context add to fixed broadband forecasts?

**Exploratory research draft · Methods and results for independent verification**

## Abstract

Annual broadband forecasts can look accurate when a model simply carries forward the most recent level. We ask how much predictive information economic and infrastructure indicators add after recent broadband growth is known. We evaluate seven forecasts on 1,803 economy-year observations from 204 economies and territories over 2015–2024. A gradient-boosted model using broadband history and five contextual variables achieves a mean absolute error (MAE) of 0.643 fixed subscriptions per 100 people. Persistence scores 0.909 and an otherwise identical history-only model scores 0.651. The incremental improvement over history shrinks when models transfer to economies excluded from training. Uncertainty intervals for that comparison include zero in the transfer experiment and among observations with fewer than five subscriptions per 100 people. These findings motivate a practical test of whether acquiring timely auxiliary data justifies the small improvement.

## 1. Research question and positioning

For a planning team with three annual broadband counts, is it worth collecting income, population, mobile, electricity and urbanization indicators before producing the next forecast? This is a question about the economic value of information for forecasting digital infrastructure. Here we measure predictive value only. The dataset contains neither collection costs nor a measure of AI use by firms.

Diffusion research has used Gompertz curves to study broadband adoption in OECD economies [1]. Our design instead compares one-year forecast errors under several information constraints, using moving forecast origins [2]. The central comparison holds the learning algorithm and target fixed and changes the information set. A second comparison distinguishes forecasting for familiar economies from transferring the model to new ones. The contribution under investigation is the empirical value of the information set. Establishing priority will require a systematic literature review.

## 2. Data and sample construction

We use a [versioned extract](DATA.md) of World Development Indicators [3]. The unit is an economy or territory in one calendar year. The outcome is fixed broadband subscriptions per 100 people, including organizational subscriptions. Multiple subscriptions can belong to one entity. The outcome cannot identify individual users, affordability, speeds experienced by households or the digital economy as a whole.

After removing regional and income aggregates, the 2000–2024 extract contains 4,306 nonmissing broadband observations in 208 economies and territories. Let b(i,t) be the reported subscription rate. Each example requires observations for t−2, t−1, t and t+1. We match exact calendar years and never interpolate missing targets. No requirement is imposed on future observations after t+1. A separate balanced evaluation uses economies observed at all ten test dates. This conditions on future reporting and is only a sensitivity analysis.

The evaluation starts with 191 eligible rows in 2015, reaches 199 in 2022 and ends with 149 in 2024. Coverage and missingness are reported [by target year](../results/coverage.csv). Only 32 records, including aggregates, were present for 2025 in the target snapshot, so the study stops in 2024. The data reflect a single revised vintage. Evaluation is retrospective and does not establish what a forecaster could actually download in each historical year.

## 3. Methodology

### 3.1 Target and available information

Predict the change y(i,t+1) = b(i,t+1) − b(i,t). Each learned forecast adds its predicted change to the observed level and floors the result at zero. The three history features are the current level, last year's change and the two-year annualized change. Context comprises log(1 + GDP per capita in current US dollars), mobile subscriptions per 100, urban population share, electricity access share and log(1 + population). No economy identifier or calendar date enters the fitted regressors.

### 3.2 Seven competing forecasts

| Ledger column | Forecast rule |
|---|---|
| last | Repeat the current level |
| momentum | Extend the last annual change |
| drift | Extend the average change over the previous two years |
| ridge | Predict change from history and context using L2 regression with penalty 10 |
| history | Histogram gradient boosting on the three history features |
| full | Same learner on history plus five context features |
| blend | Convex average of full and drift, with an annually selected weight |

Ridge uses training-set median imputation, missing indicators for fields missing in training and standardization. The tree models route missing values internally. They minimize absolute error using 80 boosting iterations, learning rate 0.06, at most nine leaves, at least 25 samples per leaf, L2 regularization 1, seed 17 and no early stopping. These settings are fixed across years. The learner targets a conditional median, consistent with absolute loss.

### 3.3 Rolling evaluation and transfer

For each target year T, train on pairs with observed target years strictly below T and evaluate on T. The first evaluation fits on 1,709 pairs and the last on 3,363. Earlier test years enter later training sets as their outcomes become available. For the blend, select a weight from 0 to 1 in increments of 0.05 using pooled MAE from the previous three one-step validation years. Break ties in favor of drift. The earliest internal forecasts are for 2012. No test-year outcome chooses its own weight.

In the delayed experiment, all five auxiliary inputs come from t−1. Broadband history still ends at t. In the transfer experiment, sorted economy codes are shuffled with seed 19 and divided into five fixed groups. For each held-out group, all model fitting and blend selection exclude its members. Local lagged broadband values remain available when forecasting. This evaluates transfer with recent measurements, not forecasting in places without historical data.

### 3.4 Estimation and uncertainty

Each eligible economy-year receives equal weight. MAE averages absolute forecast errors. RMSE emphasizes extreme misses. Bias is prediction minus observation, averaged across rows. Macro MAE gives each economy equal weight after averaging its available years. We report the 90th percentile of absolute error as a tail measure.

For each paired comparison, compute the full model's absolute error minus its comparator's error on the same row. Negative differences favor the full model. Draw economies with replacement 5,000 times, retaining all their years and recomputing the pooled difference. Report the 2.5th and 97.5th percentiles. Separately resample whole target years to probe common shocks. Both procedures use seed 2026 and condition on fitted predictions. Neither captures all cross-economy and serial dependence or training uncertainty. Ten years give limited evidence about temporal uncertainty. Intervals are exploratory and unadjusted for multiple comparisons.

## 4. Experimental results

![Annual errors and context contrasts](../results/performance.svg)

*Figure 1. Left, annual MAE. Right, the change in MAE when economic context is added to history, with paired economy-bootstrap intervals. Values left of zero favor context.*

### 4.1 Main experiment

| Forecast | MAE | RMSE | Bias | Macro MAE |
|---|---:|---:|---:|---:|
| Persistence | 0.909 | 1.807 | −0.658 | 0.911 |
| Momentum | 0.821 | 2.540 | −0.028 | 0.880 |
| Drift | 0.740 | 2.014 | −0.011 | 0.780 |
| Ridge | 0.776 | 1.793 | +0.006 | 0.821 |
| History boosting | 0.651 | 1.675 | −0.006 | 0.682 |
| Full boosting | **0.643** | **1.654** | −0.017 | **0.675** |
| Historical validation blend | 0.644 | 1.677 | −0.016 | 0.678 |

The full model reduces pooled MAE by 29.3% relative to persistence, 13.1% relative to drift and 1.2% relative to history boosting. The choice of baseline substantially changes the apparent gain. The full model beats drift in all ten years and history boosting in nine. In 2017, adding context increases MAE by 0.0012. The paired difference against the blend is −0.0014 with an economy-bootstrap interval of [−0.0065, 0.0027]. The data provide little reason to favor one of those two forecasts.

### 4.2 When does context help?

| Evaluation | Rows | Full MAE | Full minus history | 95% economy interval |
|---|---:|---:|---:|---:|
| Overall | 1,803 | 0.643 | −0.0079 | [−0.0145, −0.0015] |
| Context delayed one year | 1,803 | 0.643 | −0.0076 | [−0.0143, −0.0007] |
| Unseen economies | 1,803 | 0.649 | −0.0051 | [−0.0121, 0.0018] |
| Balanced sample | 1,390 | 0.537 | −0.0082 | [−0.0149, −0.0012] |
| Current level below 5 | 666 | 0.212 | −0.0048 | [−0.0112, 0.0016] |
| 5 to below 20 | 465 | 0.874 | −0.0047 | [−0.0171, 0.0075] |
| 20 or more | 672 | 0.910 | −0.0132 | [−0.0263, −0.0008] |

The year-resampling interval for the overall contrast is [−0.0118, −0.0044]. For transfer it is [−0.0091, −0.0011], whereas resampling economies includes zero. This sensitivity matters when extrapolating across places. Subgroups are defined by the observed origin level and membership can change. Smaller absolute errors at low levels partly reflect scale. These comparisons alone cannot establish fairness or different treatment effects.

### 4.3 Feature removal and negative control

Removing GDP per capita increases MAE by 0.00224. Removing urban share, electricity access or population increases it by 0.00114–0.00141. Removing mobile subscriptions decreases MAE by 0.00050. These small differences describe refitted models with correlated inputs. They cannot identify economic mechanisms.

As an exploratory follow-up, we jointly shuffled the five context fields across economies within each year, preserving their contemporaneous joint distribution while disrupting their link to local history. We refitted each year for seeds 0–9. Mean MAE across shuffles was 0.6501, compared with 0.6428 for intact data. All ten shuffles performed worse. This diagnostic also disturbs longitudinal continuity and is not a formal permutation test. We kept the original full specification after inspecting results.

### 4.4 Error analysis

For St. Kitts and Nevis (KNA), the series rises from 30.12 to 62.21 in 2017 and falls to 34.85 in 2018. The full model underpredicts by 31.82 then overpredicts by 29.11. These two observations remain in the analysis. Their origin requires a source audit before attributing the changes to infrastructure expansion or reporting revisions. Across the 139 economies with complete forecast coverage, RMSE falls to 0.997. That sample can favor stable reporting environments.

## 5. Discussion and next study

The largest improvement comes from modeling growth using recent subscription history. The extra information from macroeconomic indicators amounts to about eight thousandths of a subscription per 100 people in average absolute error. A forecasting office could compare that gain with the effort of tracking releases and revisions. The experiment does not quantify a financial return or support a policy intervention.

Before submission, audit discontinuities against ITU metadata, compare calibrated diffusion curves and hierarchical panel models, and repeat the study with release-dated vintages. Freeze a protocol and evaluate a genuinely untouched future period after reporting matures. Consider a second outcome such as individual internet use to test generality. For inference, examine dependence across both places and years. Validate a specific novelty claim against recent digital-divide and forecast-comparison literature. All current analyses are exploratory, with no preregistration or independent replication claimed.

## References and provenance

1. Aravantinos, E. & Varoutas, D. (2021). [A revisit of fixed and mobile broadband diffusion in the OECD: a new classification](https://doi.org/10.1007/s11066-021-09145-z). *NETNOMICS*.
2. Hyndman, R. J. & Athanasopoulos, G. [Forecasting: Principles and Practice, 3rd edition, chapter 5](https://otexts.com/fpp3/toolbox.html). OTexts.
3. World Bank, World Development Indicators. [Fixed broadband subscriptions per 100 people](https://data.worldbank.org/indicator/IT.NET.BBND.P2), sourced from the International Telecommunication Union. See [data manifest](DATA.md) for all series and transformations.

AI assistance was used for code, experimental design and drafting. This independent project has no institutional endorsement. Verify all calculations, sources and author contributions before submitting and follow the target venue's disclosure rules.
