# Experimental protocol

## Data
Six fictional regions, ten economies per region, 12 annual snapshots per economy. The generator uses a fixed pseudorandom seed. Scores are unitless indices from 0 to 100, not measured national statistics. A synthetic next-year adoption mechanism combines lagged adoption, weighted digital indicators, a skills–innovation interaction and stochastic perturbations.

## Time protocol
Feature years 2015–2021 train (420 pairs), 2022–2023 validation (120 pairs), 2024–2025 test (120 pairs). Target years are each feature year plus one. The data has no duplicate economy-year. No future-year observations or target columns are supplied to predictors. Ridge statistics are fitted on training only. The validation set chooses one model by MAE; the held-out results compare all pre-specified candidates descriptively.

## Metrics and uncertainty
MAE, RMSE and mean signed error are index points. A paired bootstrap resamples entire fictional economies rather than individual records, respecting within-economy correlation; estimates the test MAE difference between persistence and selected model. The descriptive scenario band uses the 90th percentile absolute validation residual; test empirical coverage is reported, with no formal out-of-distribution guarantee. No causal or real-world inference.

## Scenario
Forecasts for 2027 extrapolate one step from synthetic 2026 inputs. Bounded feature changes are clamped to the 0–100 domain, and the same fitted model evaluates unchanged and adjusted covariates. Differences are model sensitivity, not policy effect. No change to target labels or training occurs.

## Reproducibility
The command-line runner exports full panel and predictions plus metrics and scenario. Tests verify deterministic generation, feature bounds, temporal split, model selection, subgroup counts, scenario constraints and API responses. Actual test metrics vary slightly by dependency and hardware.
