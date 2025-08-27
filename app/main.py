from __future__ import annotations
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from app.core.pipeline import CICDPipeline
from app.models import TriggerResponse, StatusResponse, PipelineRun

app = FastAPI(title="DeployFlow API")

# In-memory runs; replace with DB for production
RUNS: dict[str, PipelineRun] = {}

@app.post("/pipeline/trigger", response_model=TriggerResponse)
async def trigger_pipeline():
    pipeline = CICDPipeline()
    run = pipeline.run_pipeline()
    RUNS[run.id] = run
    return TriggerResponse(run_id=run.id, status=run.status)

@app.get("/pipeline/status/{run_id}", response_model=StatusResponse)
async def get_status(run_id: str):
    run = RUNS.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return StatusResponse(run=run)

@app.get("/")
async def root():
    return {"message": "DeployFlow API alive"}

@app.get("/pipeline/runs", response_model=list[PipelineRun])
async def list_runs():
        return list(RUNS.values())

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
        rows = "".join(
                f"<tr><td>{r.id}</td><td>{r.status}</td><td>{r.start_time}</td><td>{r.end_time}</td></tr>"
                for r in RUNS.values()
        )
        html = f"""
        <html><head><title>DeployFlow Dashboard</title></head>
        <body>
            <h1>DeployFlow Pipeline Runs</h1>
            <table border=1 cellpadding=6>
                <tr><th>ID</th><th>Status</th><th>Start</th><th>End</th></tr>
                {rows}
            </table>
        </body></html>
        """
        return HTMLResponse(content=html)
