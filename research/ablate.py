"""Context ablations and a year-preserving negative control."""
import numpy as np
import pandas as pd
from .models import CONTEXT, fit_year


def permute(x, seed):
    rng = np.random.default_rng(seed)
    z = x.copy()
    for indices in z.groupby("date").groups.values():
        z.loc[indices,CONTEXT] = x.loc[rng.permutation(indices),CONTEXT].to_numpy()
    return z


def ablate(x, out):
    rows = []
    for case in ["full",*CONTEXT,*range(10)]:
        z = permute(x,case) if isinstance(case,int) else x
        cols = [c for c in CONTEXT if c!=case]
        label = f"shuffle_{case}" if isinstance(case,int) else ("full" if case=="full" else "omit_"+case)
        predictions = []
        for date in range(2015,2025):
            test = z[z.date==date]
            predictions.append(fit_year(z[z.date<date],test,context=cols,full_only=True))
        err = abs(pd.concat(predictions)-z.loc[z.date>=2015,"target"])
        rows.append(dict(variant=label,mae=err.mean(),change=err.mean()-rows[0]["mae"] if rows else 0))
    pd.DataFrame(rows).to_csv(out/"ablation.csv",index=False,float_format="%.8f")
