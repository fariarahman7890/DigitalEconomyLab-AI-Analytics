import argparse,json
from pathlib import Path
from app.model import Lab
from app.data import write_csv
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",default="output");p.add_argument("--seed",type=int,default=42);a=p.parse_args()
    root=Path(a.output);root.mkdir(parents=True,exist_ok=True);lab=Lab(a.seed)
    write_csv(root/"panel.csv",lab.rows);write_csv(root/"test_predictions.csv",lab.predictions)
    (root/"metrics.json").write_text(json.dumps(lab.evidence,indent=2)+chr(10))
    (root/"scenario.json").write_text(json.dumps(lab.scenario("DEMO-001",{"digital_skills":10,"innovation":5}),indent=2)+chr(10))
    print(json.dumps({"selected":lab.selected,"test":lab.test_metrics},indent=2))
if __name__=="__main__":main()
