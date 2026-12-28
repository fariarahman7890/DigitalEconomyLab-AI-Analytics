"""Construct calendar-aligned WDI forecast pairs from a versioned mirror."""
import hashlib
from pathlib import Path
from urllib.request import urlopen

import numpy as np
import pandas as pd

PIN = "4ebec5a2273f531ba238a34dbe440394dc5a6c4b"
SOURCE = f"https://raw.githubusercontent.com/datasets/world-development-indicators/{PIN}/indicators"
FIELDS = dict(zip("it.net.bbnd.p2 it.cel.sets.p2 ny.gdp.pcap.cd sp.urb.totl.in.zs eg.elc.accs.zs sp.pop.totl".split(),
                  "bb mobile income urban electricity population".split()))
AGGREGATES = set("""
AFE AFW ARB CEB CSS EAP EAR EAS ECA ECS EMU EUU HIC HPC IBD IBT IDA IDB IDX
LAC LCN LDC LIC LMC LMY LTE MEA MIC MNA NAC OED OSS PRE PSS PST SAS SSA SSF SST
TEA TEC TLA TMN TSA TSS UMC WLD
""".split())


def load(folder=Path("raw")):
    folder.mkdir(exist_ok=True, parents=True)
    hashes = {name: sha for sha, name in
              (s.split() for s in Path(__file__).with_name("checksums.txt").read_text().splitlines())}
    parts = []
    for code, name in FIELDS.items():
        path = folder / (code + ".csv")
        if not path.exists():
            with urlopen(f"{SOURCE}/{code}/data.csv", timeout=90) as response:
                raw = response.read()
            if hashlib.sha256(raw).hexdigest() != hashes[path.name]:
                raise ValueError(f"Unexpected download for {code}")
            path.write_bytes(raw)
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path.name]:
            raise ValueError(f"Invalid snapshot for {code}")
        frame = pd.read_csv(path).rename(columns={"Country Code":"iso", "Year":"year"})
        series = frame.set_index(["iso","year"], verify_integrity=True)["Value"]
        parts.append(series.rename(name))
    panel = pd.concat(parts, axis=1).reset_index()
    return panel[~panel.iso.isin(AGGREGATES) & panel.year.between(2000,2024)].copy()


def pairs(panel, delay=0):
    # Join on years explicitly: the previous available row can be several years old.
    x = panel[["iso","year","bb"]].dropna().copy()
    for shift, key in [(1,"prev"), (2,"older"), (-1,"target")]:
        lag = panel[["iso","year","bb"]].rename(columns={"bb":key})
        lag["year"] += shift
        x = x.merge(lag, on=["iso","year"], how="left", validate="one_to_one")
    context = panel.drop(columns="bb").copy()
    context["year"] += delay
    x = x.merge(context, on=["iso","year"], how="left", validate="one_to_one")
    x = x.dropna(subset=["prev","older","target"]).copy()
    x["delta"] = x.bb - x.prev
    x["trend"] = (x.bb - x.older)/2
    x["income"] = np.log1p(x.income)
    x["population"] = np.log1p(x.population)
    x["date"] = x.year + 1
    return x.sort_values(["date","iso"]).reset_index(drop=True)
