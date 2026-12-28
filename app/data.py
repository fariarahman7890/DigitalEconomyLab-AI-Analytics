"""Reproducible synthetic panel; no real country observations."""
import csv,random
from pathlib import Path
REGIONS=("Region A","Region B","Region C","Region D","Region E","Region F")
FEATURES=("adoption","connectivity","digital_skills","payment_access","innovation","affordability")
EDITABLE=FEATURES[1:]
def clip(x): return max(0,min(100,x))
def generate(seed=42,n_economies=60,start=2015,end=2026):
    rng=random.Random(seed);rows=[]
    for i in range(n_economies):
        region=REGIONS[i%len(REGIONS)]
        level=rng.uniform(20,80);adoption=clip(level*.6+rng.gauss(0,5))
        vals=[clip(level+rng.uniform(-15,15)) for _ in EDITABLE]
        for year in range(start,end+1):
            row={"economy":f"DEMO-{i+1:03}","region":region,"year":year,"adoption":round(adoption,4)}
            row.update({k:round(v,4) for k,v in zip(EDITABLE,vals)});rows.append(row)
            connectivity,skills,payments,innovation,affordability=vals
            # Known synthetic mechanism, not a real economic law.
            potential=.28*connectivity+.22*skills+.20*payments+.18*innovation+.12*affordability
            delta=1.1+0.15*(potential-adoption)+0.0015*skills*innovation+0.4*(i%3-1)+rng.gauss(0,1.4)
            adoption=clip(adoption+delta)
            vals=[clip(v+rng.uniform(-.3,2.5)+rng.gauss(0,.5)) for v in vals]
    return rows
def supervised(rows):
    by={(r["economy"],r["year"]):r for r in rows}
    if len(by)!=len(rows): raise ValueError("duplicate economy-year")
    pairs=[]
    for r in rows:
        nxt=by.get((r["economy"],r["year"]+1))
        if nxt is not None: pairs.append(dict(r,target=nxt["adoption"],target_year=nxt["year"]))
    return pairs
def split(pairs):
    train=[r for r in pairs if r["year"]<=2021]
    val=[r for r in pairs if 2022<=r["year"]<=2023]
    test=[r for r in pairs if r["year"]>=2024]
    if not train or not val or not test: raise ValueError("all splits must contain rows")
    assert max(r["target_year"] for r in train)<=min(r["year"] for r in val)
    assert max(r["target_year"] for r in val)<=min(r["year"] for r in test)
    return train,val,test
def write_csv(path,rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
