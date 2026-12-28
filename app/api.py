from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI,HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
from app.model import Lab
@asynccontextmanager
async def lifespan(app):
    app.state.lab=Lab()
    yield
app=FastAPI(title="DigitalEconomyLab | Synthetic Forecasting",version="1.0",lifespan=lifespan)
class Scenario(BaseModel):
    economy:str=Field(min_length=1,max_length=20)
    connectivity:float=Field(default=0,ge=-30,le=30)
    digital_skills:float=Field(default=0,ge=-30,le=30)
    payment_access:float=Field(default=0,ge=-30,le=30)
    innovation:float=Field(default=0,ge=-30,le=30)
    affordability:float=Field(default=0,ge=-30,le=30)
@app.get("/")
def index():return FileResponse(Path(__file__).with_name("index.html"))
@app.get("/health")
def health():return {"status":"ok","mode":"synthetic research"}
@app.get("/results")
def results():return app.state.lab.evidence
@app.get("/economies")
def economies():return [{"id":r["economy"],"region":r["region"],"adoption":r["adoption"]} for r in app.state.lab.rows if r["year"]==2026]
@app.get("/predictions")
def predictions():return app.state.lab.predictions
@app.post("/scenario")
def scenario(req:Scenario):
    data=req.model_dump();economy=data.pop("economy")
    try:return app.state.lab.scenario(economy,data)
    except ValueError as exc:raise HTTPException(400,str(exc))
