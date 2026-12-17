# Job Post Analyzer (n8n + LangGraph)

Paste a job description and get back the company, role, required skills, a match score against my skill set, missing skills, and a verdict.

## How it works
- **n8n** receives the job text through a webhook and calls the Python service.
- **LangGraph** runs a small graph: analyze (Gemini) -> route by score -> strong / moderate / weak verdict.
- **FastAPI** exposes the graph as `POST /analyze`.

## Run it
1. `python -m venv .venv` then `.venv\Scripts\activate`
2. `pip install -r requirements.txt`
3. `set GOOGLE_API_KEY=your_key`
4. `uvicorn server:api --port 8000`
5. Import `n8n-workflow/Job Post Analyzer.json` into n8n and run the webhook test.
6. In n8n, click **Execute workflow**, then send a test job post:
   `curl -X POST "http://localhost:5678/webhook-test/analyze-job" -H "Content-Type: application/json" -d @job.json`

## Notes
- My skill list is hardcoded in the prompt in `graph.py`. Edit it to match your own skills.
- In the n8n HTTP Request node, use `http://127.0.0.1:8000/analyze` (not `localhost`), because n8n can resolve `localhost` to IPv6.

## Stack
Python, LangGraph, FastAPI, Google Gemini, n8n