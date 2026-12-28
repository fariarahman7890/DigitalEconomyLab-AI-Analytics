from pathlib import Path
import argparse

import pandas as pd
from threadpoolctl import threadpool_limits
from .data import load, pairs
from .models import rolling, CONTEXT
from .report import summarize
from .ablate import ablate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw",type=Path,default=Path("raw"))
    parser.add_argument("--out",type=Path,default=Path("results"))
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    panel = load(args.raw)
    x = pairs(panel)
    coverage = pd.DataFrame(index=range(2015,2025))
    coverage["reported"] = panel.groupby("year").bb.count()
    coverage["eligible"] = x.groupby("date").size()
    coverage["excluded"] = coverage.reported - coverage.eligible
    for c in CONTEXT:
        coverage[c+"_missing"] = x.groupby("date")[c].apply(lambda z: z.isna().sum())
    coverage.to_csv(args.out/"coverage.csv",index_label="year")
    with threadpool_limits(limits=1):
        for label,delay,transfer in [("main",0,False),("lagged",1,False),("transfer",0,True)]:
            p = rolling(pairs(panel,delay), transfer)
            p.to_csv(args.out/(label+".csv"),index=False,float_format="%.10g")
        ablate(x, args.out)
    summarize(args.out)


if __name__ == "__main__":
    main()
