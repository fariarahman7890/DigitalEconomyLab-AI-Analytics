"""Reconstruct all comparison tables from the published prediction ledgers."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from .models import MODELS


def interval(p, baseline, cluster, draws=5000):
    # Resample complete clusters, keeping a common denominator for paired losses.
    diff = abs(p.full-p.target) - abs(p[baseline]-p.target)
    grouped = diff.groupby(p[cluster]).agg(["sum","size"]).to_numpy()
    rng = np.random.default_rng(2026)
    sums = grouped[rng.integers(len(grouped),size=(draws,len(grouped)))].sum(axis=1)
    return np.quantile(sums[:,0]/sums[:,1],[.025,.975])


def summarize(out):
    main, delayed, transfer = [pd.read_csv(out/(name+".csv"))
                               for name in ("main","lagged","transfer")]
    for p in [main, delayed, transfer]:
        if p.duplicated(["iso","date"]).any() or not np.isfinite(p[MODELS+["target"]]).all().all():
            raise ValueError("Duplicate or nonfinite forecast")
        pd.testing.assert_frame_equal(p[["iso","date","target"]],main[["iso","date","target"]])
    groups = {"main":main, "delayed":delayed, "transfer":transfer,
              "balanced":main[main.groupby("iso").date.transform("size")==10],
              "below5":main[main.bb<5], "5to20":main[(main.bb>=5)&(main.bb<20)],
              "20plus":main[main.bb>=20]}
    rows, contrasts = [], []
    for key,p in groups.items():
        for name in MODELS:
            e = p[name]-p.target
            rows.append(dict(sample=key,model=name,n=len(p),economies=p.iso.nunique(),
                             mae=e.abs().mean(),rmse=np.sqrt((e**2).mean()),bias=e.mean(),
                             macro_mae=e.abs().groupby(p.iso).mean().mean(),
                             p90=e.abs().quantile(.90)))
        for base in ["last","drift","history","blend"]:
            d = abs(p.full-p.target)-abs(p[base]-p.target)
            lo,hi = interval(p,base,"iso")
            yl,yh = interval(p,base,"date")
            contrasts.append(dict(sample=key,baseline=base,difference=d.mean(),
                                  economy_low=lo,economy_high=hi,year_low=yl,year_high=yh,
                                  years_better=int((d.groupby(p.date).mean()<0).sum())))
    pd.DataFrame(rows).to_csv(out/"metrics.csv",index=False,float_format="%.7f")
    pd.DataFrame(contrasts).to_csv(out/"contrasts.csv",index=False,float_format="%.7f")
    annual = main[MODELS].sub(main.target,axis=0).abs().groupby(main.date).mean()
    annual.to_csv(out/"annual.csv",float_format="%.7f")
    main.assign(error=main.full-main.target).sort_values("error",key=abs,ascending=False).head(20).to_csv(
        out/"largest_errors.csv",index=False,float_format="%.7g")
    matplotlib.rcParams.update({"svg.fonttype":"none","svg.hashsalt":"broadband","font.size":10})
    fig,axes = plt.subplots(1,2,figsize=(11,4.4),layout="constrained")
    for name,label,color in zip(["last","drift","history","full"],
                               ["Persistence","Drift","History GB","Full GB"],
                               ["#8995a7","#d47524","#56489d","#007971"]):
        axes[0].plot(annual.index,annual[name],label=label,color=color,marker="o",ms=4)
    axes[0].legend(ncol=2,frameon=False,fontsize=9)
    axes[0].set(title="Annual forecast error",ylabel="MAE · subscriptions per 100 people",
                xlabel="Target year",ylim=(0,annual.max().max()*1.25))
    axes[0].set_xticks(range(2015,2025,2))
    axes[1].axvline(0,color="#8894a3",lw=1)
    for j,c in enumerate([c for c in contrasts if c["baseline"]=="history"]):
        axes[1].plot([c["economy_low"],c["economy_high"]],[j,j],color="#007971",lw=2)
        axes[1].scatter(c["difference"],j,color="#132f4d",zorder=3)
    axes[1].set_yticks(range(7),["All","Delayed","Transfer","Balanced","Below 5","5 to <20","20 or more"])
    axes[1].invert_yaxis()
    axes[1].set(title="Does context improve the forecast?",xlabel="Full − history MAE · 95% economy bootstrap")
    for ax in axes:
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",alpha=.18)
    fig.savefig(out/"performance.svg",metadata={"Date":None})
    plt.close(fig)


if __name__=="__main__":
    summarize(Path("results"))
