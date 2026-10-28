# TruthLens AI

TruthLens verifies candidate statements in a pasted AI response against curated source passages. With a LangSearch API key, unresolved claims also trigger live web searches for source text. It returns source excerpts, an NLI verdict for each statement, an evidence based score, and a response with contradicted statements removed.

## Stack

- Vinext / React / TypeScript / Tailwind for the interface
- Express / TypeScript for analysis orchestration and report endpoints
- MongoDB for report storage
- FastAPI / sentence-transformers / DeBERTa NLI for retrieval and verdicts
- Optional LangSearch Web Search API for live evidence on unresolved claims
- Optional UQLM `LongTextQA` consistency scoring when an original question, OpenAI key, and optional Python dependencies are available

## Run locally

Requires Node.js 22.13+, Python 3.11+, and MongoDB. In PowerShell, from this folder:

```powershell
npm install
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r ml_service\requirements.txt
```

Start four terminals:

```powershell
mongod --dbpath .local-data\mongo --port 27017 --bind_ip 127.0.0.1
.venv\Scripts\python.exe -m uvicorn ml_service.app:app --host 127.0.0.1 --port 8000
npm run dev:api
npm run dev
```

To enable live retrieval, create an API key in the [LangSearch dashboard](https://langsearch.com/). Copy `.env.example` to `.env` in the **project root**, then edit `.env` and set `LANGSEARCH_API_KEY`:

```powershell
Copy-Item .env.example .env
# Edit .env: LANGSEARCH_API_KEY=your-key
.venv\Scripts\python.exe -m uvicorn ml_service.app:app --host 127.0.0.1 --port 8000
```

The Python service loads `.env` at startup; environment variables already set in the terminal take precedence. Restart that service after changing the file. `.env` is ignored by Git, while `.env.example` contains no secrets and is tracked. The key stays on the Python server; never put it in browser code or a `NEXT_PUBLIC_` variable. When enabled, unresolved claim text (and short original questions when helpful for context) is sent to LangSearch. Avoid submitting confidential material unless that transfer is acceptable. Without the key, curated-source verification still works and reports explicitly say live search was not configured. The `/health` endpoint exposes `webSearchConfigured` without revealing the key.

Create `.local-data\mongo` before starting MongoDB. Open the URL printed by `npm run dev` (normally `http://localhost:3000`). The first analysis downloads the embedding and NLI models and can take longer than later runs. Reports are saved in MongoDB and listed at `/reports`, where you can search loaded reports, filter those needing review, and reopen them. `/report/report-001` remains an illustrative UI demo.

For a separate frontend deployment, set `TRUTHLENS_API_URL` to the publicly reachable Express API URL. The API accepts `MONGODB_URI`, `ML_SERVICE_URL`, `TRUTHLENS_API_PORT`, and `CLIENT_ORIGINS`. If the API URL is missing in production, analysis returns an explicit service-unavailable error.

## Optional UQLM

Install `ml_service/requirements-uqlm.txt` and set `OPENAI_API_KEY` in the FastAPI environment. Analyses with an original question then request a UQLM consistency score. `TRUTHLENS_UQLM_MODEL` can select the LangChain OpenAI model. The consistency score is shown separately: agreement among model generations does **not** prove factual correctness and never changes the source based verdict. If UQLM is unavailable, the evidence report still completes.

## Verification scope

Statement extraction uses sentence boundaries and semicolons, and converts tab-separated table rows into checkable statements while skipping headings and column labels. Compound sentences may contain more than one factual claim; this baseline does not yet atomize them. An analysis accepts up to 20 statements and rejects longer inputs instead of silently skipping any. General mode checks curated passages and searches the web for unresolved claims. Research / Academic uses local research papers and limits web search to selected scholarly domains. Uploaded Sources is disabled until ingestion exists.

The report shows **supported share** as `supported claims / all extracted claims × 100`. For example, 4 supported out of 6 claims displays 67%, even when 2 remain unresolved. Unresolved claims are counted in the denominator but remain labeled `uncertain`; they are not treated as contradicted. When no claim has a decisive verdict, the percentage is unavailable. This is **not** a calibrated probability that the whole answer is true. NLI can make mistakes. A low retrieval match or ambiguous/conflicting evidence yields `uncertain`. The local corpus covers BERT, Transformer, FEVER, and a few India Meteorological Department seasonal facts. For unresolved claims, LangSearch returns up to five pages per claim with up to 3,000 characters of text per page; the verifier chunks and ranks that text before NLI. Searches run with up to four concurrent requests. A failed search does not turn uncertainty into contradiction, and the report records the number of failed searches. Live page text can be incomplete or unreliable; review linked sources before relying on a verdict. Some indexed passages are concise summaries of linked source material; use the source link for full context. IMD national season definitions can differ from regional or informal usage. The rewritten response preserves supported statements, labels uncertain ones `[Unverified]`, and removes contradicted ones; it does not generate new factual text.

## Checks

```powershell
npm run typecheck
npm run lint
npm run test:server
.venv\Scripts\python.exe -m unittest ml_service.test_verification
npm run build
```

## Next phase

Add source-quality ranking and independent corroboration, stronger atomic claim extraction, citation checking, calibration/evaluation against labeled data, asynchronous jobs for larger inputs, user accounts and user-specific report history, and deployed API/ML infrastructure. The current UQLM adapter needs a configured model account for live validation.
