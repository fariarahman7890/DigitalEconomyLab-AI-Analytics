# DigitalEconomyLab — AI-driven digital economy analytics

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
