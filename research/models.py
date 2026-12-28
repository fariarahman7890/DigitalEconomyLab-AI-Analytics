"""Expanding windows with an inner, historical blend selection period."""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HISTORY = ["bb","delta","trend"]
CONTEXT = ["income","mobile","urban","electricity","population"]
MODELS = ["last","drift","momentum","ridge","history","full","blend"]


def fit_year(train, test, seed=17, context=None, full_only=False):
    if train.date.max() >= test.date.min() or train.empty:
        raise ValueError("Training must precede evaluation")
    y = train.target - train.bb
    out = test[["iso","date","target","bb"]].copy()
    out["last"] = test.bb
    out["drift"] = test.bb + test.trend
    out["momentum"] = test.bb + test.delta
    for name in (["full"] if full_only else ["ridge","history","full"]):
        cols = HISTORY if name == "history" else HISTORY + (CONTEXT if context is None else context)
        if name == "ridge":
            estimator = make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                      StandardScaler(), Ridge(alpha=10))
        else:
            estimator = HistGradientBoostingRegressor(
                loss="absolute_error", max_iter=80, max_leaf_nodes=9, learning_rate=.06,
                min_samples_leaf=25, l2_regularization=1., early_stopping=False,
                random_state=seed)
        estimator.fit(train[cols], y)
        out[name] = test.bb + estimator.predict(test[cols])
    if full_only:
        return out.full.clip(lower=0)
    out[MODELS[:-1]] = out[MODELS[:-1]].clip(lower=0)
    return out


def rolling(x, transfer=False):
    output = []
    # Country folds stay fixed across time. Local history remains available at prediction.
    codes = sorted(x.iso.unique())
    groups = np.array_split(np.random.default_rng(19).permutation(codes),5) if transfer else [codes]
    for group in groups:
        held = x.iso.isin(group)
        source = x[~held] if transfer else x
        prior = []
        for date in range(2012,2025):
            train = source[source.date < date]
            current = source[source.date == date]
            if transfer:
                if date >= 2015:
                    forecast = fit_year(train, x[held & (x.date==date)])
            else:
                forecast = fit_year(train,current)
            if date >= 2015:
                valid = pd.concat(prior[-3:])
                grid = np.linspace(0,1,21)
                loss = [abs(valid.target-(a*valid.full+(1-a)*valid.drift)).mean() for a in grid]
                a = grid[np.argmin(loss)]
                forecast["weight"] = a
                forecast["blend"] = a*forecast.full + (1-a)*forecast.drift
                output.append(forecast)
            if date < 2024:
                prior.append(fit_year(train,current) if transfer else forecast)
    return pd.concat(output).sort_values(["date","iso"]).reset_index(drop=True)
