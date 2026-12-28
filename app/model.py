"""Time-aware model comparison, held-out metrics, clustered resampling."""
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import HistGradientBoostingRegressor
from app.data import FEATURES,EDITABLE,generate,supervised,split
def matrix(rows): return np.array([[r[k] for k in FEATURES] for r in rows],dtype=float)
def targets(rows): return np.array([r["target"] for r in rows],dtype=float)
def metrics(y,p):
    err=np.array(p)-np.array(y)
    return {"mae":float(np.mean(np.abs(err))),"rmse":float(np.sqrt(np.mean(err**2))),"bias":float(np.mean(err)),"n":len(y)}
def predict(model,rows):
    x=matrix(rows)
    return np.clip(x[:,0] if model is None else model.predict(x),0,100)
def clustered_difference(rows,y,p,baseline,seed=42,draws=1000):
    ids=np.array([r["economy"] for r in rows]);unique=np.unique(ids)
    diff=np.abs(y-baseline)-np.abs(y-p)
    per=[diff[ids==i] for i in unique]
    rng=np.random.default_rng(seed)
    sampled=[float(np.concatenate([per[i] for i in rng.integers(0,len(per),len(per))]).mean()) for _ in range(draws)]
    return {"difference":float(diff.mean()),"lower":float(np.quantile(sampled,.025)),"upper":float(np.quantile(sampled,.975)),"draws":draws,"unit":"synthetic economy"}
class Lab:
    def __init__(self,seed=42):
        self.seed=seed;self.rows=generate(seed);self.train,self.val,self.test=split(supervised(self.rows))
        self.models={"persistence":None,"ridge":make_pipeline(StandardScaler(),Ridge(alpha=4.0)),
          "hist_gradient_boosting":HistGradientBoostingRegressor(max_iter=120,max_leaf_nodes=12,l2_regularization=2.0,random_state=seed)}
        for model in self.models.values():
            if model is not None: model.fit(matrix(self.train),targets(self.train))
        self.validation={name:metrics(targets(self.val),predict(model,self.val)) for name,model in self.models.items()}
        self.selected=min(self.validation,key=lambda k:self.validation[k]["mae"])
        y=targets(self.test)
        self.test_metrics={name:metrics(y,predict(model,self.test)) for name,model in self.models.items()}
        pred=predict(self.models[self.selected],self.test);b=predict(None,self.test)
        self.residual_radius=float(np.quantile(np.abs(targets(self.val)-predict(self.models[self.selected],self.val)),.9))
        self.metrics_by_region={}
        for region in sorted({r["region"] for r in self.test}):
            ix=[i for i,r in enumerate(self.test) if r["region"]==region]
            self.metrics_by_region[region]=metrics(y[ix],pred[ix])
        self.evidence={"scope":"fictional panel; not real economic predictions","seed":seed,"observations":len(self.rows),"economies":len({r["economy"] for r in self.rows}),
             "features":list(FEATURES),"split":{key:{"n":len(val),"feature_years":[min(r["year"] for r in val),max(r["year"] for r in val)],"target_years":[min(r["target_year"] for r in val),max(r["target_year"] for r in val)]} for key,val in [("train",self.train),("validation",self.val),("test",self.test)]},
             "selection":"lowest validation MAE; no test-based tuning","selected":self.selected,"validation":self.validation,"test":self.test_metrics,"test_by_region":self.metrics_by_region,
             "paired_mae_improvement_over_persistence":clustered_difference(self.test,y,pred,b,seed),"validation_residual_90th_percentile":self.residual_radius,
             "empirical_test_band_coverage":float(np.mean(np.abs(y-pred)<=self.residual_radius))}
        self.predictions=[{"economy":r["economy"],"region":r["region"],"feature_year":r["year"],"target_year":r["target_year"],"actual":float(t),"prediction":float(z),"persistence":float(q)} for r,t,z,q in zip(self.test,y,pred,b)]
    def scenario(self,economy,changes):
        latest=next((r for r in self.rows if r["economy"]==economy and r["year"]==2026),None)
        if latest is None: raise ValueError("Unknown fictional economy")
        if any(k not in EDITABLE for k in changes):raise ValueError("Unsupported scenario feature")
        revised=dict(latest)
        for k,v in changes.items():
            if not -30<=v<=30: raise ValueError("Scenario change outside allowed range")
            revised[k]=max(0,min(100,latest[k]+v))
        model=self.models[self.selected];base=float(predict(model,[latest])[0]);alt=float(predict(model,[revised])[0])
        # Residual band is descriptive and not guaranteed under shift.
        return {"economy":economy,"feature_year":2026,"target_year":2027,"model":self.selected,"baseline":base,"scenario":alt,"delta":alt-base,
          "illustrative_band":[max(0,alt-self.residual_radius),min(100,alt+self.residual_radius)],"baseline_features":{k:latest[k] for k in FEATURES},"scenario_features":{k:revised[k] for k in FEATURES},
          "interpretation":"Noncausal model sensitivity on fictional inputs; out-of-period extrapolation."}
