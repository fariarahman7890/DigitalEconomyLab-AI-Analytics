# DigitalEconomyLab · Forecasting fixed broadband subscriptions

**How much do economic indicators improve a forecast once recent broadband growth is known?**

[Research draft](paper/STUDY.md) · [Data and attribution](paper/DATA.md) · [Results](results/metrics.csv) · [Paired comparisons](results/contrasts.csv) · [Replication workflow](.github/workflows/empirical.yml)

Across 1,803 annual forecasts for 204 economies and territories in 2015–2024, gradient boosting reduced mean absolute error by **29.3% against persistence** and **1.2% against history-only boosting**. The smaller gain becomes uncertain when transferring to economies withheld from fitting.

![Annual forecast errors and the paired effect of adding economic indicators](results/performance.svg)

The study measures how well AI forecasts a digital infrastructure indicator. It cannot identify the causal impact of AI adoption on economic growth. The results are exploratory. The independent project and draft were developed with AI assistance and have no university endorsement.

## Reproduce the empirical study

Use Python 3.12 in a fresh virtual environment from the repository root.

```sh
python -m venv .venv
# Linux or macOS
source .venv/bin/activate
# Windows PowerShell equivalent: .venv\Scripts\Activate.ps1
python -m pip install -r research/requirements.txt
python -m unittest research.test_study -v
python -m research.run --out replicated
```

The first run downloads six checksum-verified series to raw/. A complete cache allows offline reruns. Use --raw PATH for another cache. The replicated/ folder keeps new outputs separate from the published results. Run `python -m research.report` to regenerate summary tables and the figure directly from the three published prediction files. The feature ablations require a full run.

| Research step | Code | Evidence |
|---|---|---|
| Calendar alignment | [data.py](research/data.py) | [Coverage](results/coverage.csv) |
| Fit seven approaches | [models.py](research/models.py) | [Predictions](results/main.csv) |
| Delay inputs and hold out economies | [run.py](research/run.py) | [Metrics](results/metrics.csv) |
| Remove or shuffle features | [ablate.py](research/ablate.py) | [Ablations](results/ablation.csv) |
| Estimate uncertainty | [report.py](research/report.py) | [Intervals](results/contrasts.csv) |

---

# Original synthetic dashboard

The dashboard below continues to use fictional data. Its API, scenario simulator and examples are separate from the empirical results above.

Research-style independent software portfolio project inspired by Subrina Rahman Faria's participation in the May 2025 Tsinghua University Global Programme on Innovation & Entrepreneurship. **Not a Tsinghua course deliverable, university-affiliated research, real-country analysis or endorsed software.**

## Research question

Can supervised models improve next-year digital adoption forecasts over simple persistence in a transparently generated fictional panel? How sensitive are forecasts to hypothetical changes in connectivity, skills, payment access, innovation and affordability?

- 60 fictional economies across six abstract regions; 720 annual observations (2015–2026).
- Persistence baseline, standardized Ridge regression, histogram gradient boosting.
- Chronological train/validation/test splits; model selection on validation MAE only.
- Held-out MAE, RMSE, bias, regional breakdown, paired clustered bootstrap interval and descriptive residual band.
- FastAPI research dashboard, bounded scenario simulator, downloadable JSON/CSV evaluation outputs.

## Architecture

Seeded panel → next-year supervised pairs → chronological split → train-only preprocessing/model fitting → validation selection → held-out results → dashboard and scenario sensitivity.

## Reproduce

    python -m venv .venv
    # Activate virtual environment
    pip install -r requirements.txt
    python -m app --output output
    python -m unittest discover -s tests -v
    uvicorn app.api:app --reload

Open http://localhost:8000 and http://localhost:8000/docs. The CLI writes the full generated panel, held-out predictions, metrics and sample scenario. See actual generated results under examples/. To run a container:

    docker build -t digitaleconomylab .
    docker run --rm -p 8000:8000 digitaleconomylab

## Scope and limitations

The data-generating process intentionally introduces feature/target associations. Results only show recovery of structure in a synthetic world; no actual country rankings, economic forecasts, market advice, causal effects or university-backed claims. Scenario changes modify model inputs but are not interventions; they extrapolate to an unobserved period. Bootstrap and residual bands are descriptive and do not guarantee uncertainty coverage after distribution shift. The same economies appear in each chronological split; no unseen-economy validation is claimed. The demo API has no authentication; run locally.

See [experimental protocol](docs/EXPERIMENT.md) and [provenance](docs/PROVENANCE.md). Portfolio owner: Subrina Rahman Faria. Newly developed with AI assistance after the programme.

