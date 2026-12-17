from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from graph import app as job_graph

api = FastAPI(title="Job Post Analyzer")


class JobRequest(BaseModel):
    job_text: str


@api.post("/analyze")
def analyze_job(req: JobRequest):
    try:
        result = job_graph.invoke({"job_text": req.job_text})
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Analysis failed: {e}")
    return {**result["analysis"], "verdict": result["verdict"]}


@api.get("/health")
def health():
    return {"status": "ok"}