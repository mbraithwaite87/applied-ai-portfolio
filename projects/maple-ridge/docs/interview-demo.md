# Maple Ridge — Five-minute Interview Demonstration

**Target:** Senior QA Automation Developer / Applied AI Developer interviews. **Audience warning:** Synthetic requests and synthetic demo model only; not a credit decision system.

### Preparation

1. From `projects/maple-ridge`, run `docker build -t maple-ridge-demo .` and `docker run --rm -p 8000:8000 maple-ridge-demo`.
2. Open `http://localhost:8000/docs` and `http://localhost:8000/health`.
3. Open a separate terminal for `python -m pytest tests -v` (requires the model built locally with `python scripts/build_demo_model.py`).
4. Keep this runbook and the architecture diagram accessible if the live demo fails.

### Run of show

| Time | Action | What it proves |
| --- | --- | --- |
| 0:00–0:45 | State the business problem; explain human review only and synthetic data limitation. | Requirements and risk awareness |
| 0:45–1:30 | Show `/health`, `/version`, `/docs`. | Observability, API contract, readiness |
| 1:30–2:20 | Submit a valid **synthetic** applicant to `/predict`; point out `request_id` and threshold. | Model integration, Pydantic response schema |
| 2:20–3:20 | Change `credit_score` to 851 and show HTTP 422; demonstrate too-large batch HTTP 413 if time. | Negative, boundary and configuration tests |
| 3:20–4:20 | Show pytest results and GitHub Actions run. | Repeatable unit/API regression evidence |
| 4:20–5:00 | Discuss trade-offs: leakage prevention, threshold selection in original academic project, dependency pinning, limitations. | Engineering judgment and honest evidence |

### Synthetic applicant payload

```json
{"employment_status":"employed","annual_income":55000,"credit_score":700,"debt_to_income_pct":25.5,"home_ownership":"rent","previous_defaults":0}
```

### Interview questions to anticipate

- Why did you use FastAPI/Pydantic and separate service layers?
- Why does an invalid field return 422 rather than 400?
- Why is a batch of 501 rejected with 413 when MAX_BATCH is 500?
- How did you prevent test data leakage between training and evaluation in the **original academic project**?
- What is the difference between the academic model's evaluated threshold and this synthetic demo's illustrative threshold?
- How do you diagnose a regression caused by scikit-learn serialization mismatch?
- How do you verify logging never includes applicant input fields?
- Which automated checks should run on each pull request, and why?
- Which improvements would be necessary before handling real lending data?

### Failure fallback

If Docker or hosting is unavailable, walk through the recorded test results, OpenAPI schemas, source layout, and deterministic synthetic model generator. Do not claim an external endpoint is live unless you successfully access it.
