# ResumeRank

ResumeRank scores resumes against a job description using BM25. It is a small ranking engine for recruiting workflows.

## Quick start

```bash
python -m app.server --port 5173
```

Open http://localhost:5173

## API

- POST `/api/rank` `{ "job_text": "", "top_k": 3 }`
- POST `/api/seed`

