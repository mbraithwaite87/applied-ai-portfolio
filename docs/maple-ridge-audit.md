# Maple Ridge — Evidence and Public Release Audit

**Audit status:** Evidence review started; source-level verification **not yet performed**.

**Reviewed source material:** Matthew Braithwaite, *Final Project Report — Maple Ridge Loan-Risk Service* (October 29, 2026), and the earlier project README.

**Evidence notation**

- **R — Reported:** Described in the submitted report or README, not independently rerun in this portfolio audit.
- **V — Verified:** Confirmed against source, reproducible execution, or retained artifact. Nothing is V yet.
- **P — Proposed:** Enhancement, not part of the established baseline.
- **B — Blocked:** Cannot verify without original project files or permissions.

## Claimed capabilities requiring source verification

| Capability | Status | Next evidence |
| --- | --- | --- |
| Python 3.10 / scikit-learn 1.7.2 environment | R | Inspect pinned dependencies and reproduce local install |
| FastAPI endpoints `/health`, `/version`, `/predict`, `/predict/batch` | R | Inspect routes, run synthetic HTTP requests |
| Pydantic input validation / HTTP 422 | R | Inspect schemas, run invalid and boundary requests |
| Configurable `MAX_BATCH` / HTTP 413 | R | Inspect code and run batch-limit demonstration |
| Unavailable model / HTTP 503 | R | Inspect startup behaviour; test missing or mismatched artifacts |
| Model and metadata loading / feature-order checks | R | Inspect service and artifacts |
| Logistic regression pipeline and threshold selection | R | Reproduce notebooks and metrics with permitted data |
| pytest unit and API tests | R | Run suite and inspect assertion quality |
| Postman collection | R | Inspect exported collection and rerun |
| Docker local operation | R | Build image and verify logs/readiness |
| Privacy-conscious diagnostic logging | R | Inspect code and verify no applicant fields in logs |
| GitHub Actions CI/CD | P | Design after baseline verification |
| Playwright API tests with TypeScript | P | Add only if they demonstrate a distinct contract-testing benefit |
| Cloud Run deployment | B | No evidence in the reviewed final report; do not advertise |

## Historical measurements — reported, not freshly verified

- pytest: **29 passed, 1 warning**.
- Postman: **12/12 assertions**, across four collection requests.
- Final test set: **5,000** applications, **28.20%** flagged, **49.36% precision**, **69.18% recall**, **79.52% accuracy** at threshold **0.25**.
- Local benchmark: median single-request response **14.8 ms**, p95 **30.0 ms**; around **83 requests/second** with five concurrent clients.

These belong in the interview case study only with their provenance, environment, and reproduction caveat. Do not treat local benchmark measurements as production capacity guarantees.

## High-priority QA review cases

- Required fields omitted, extra fields provided, invalid enumerations and types.
- Numeric boundaries: negative income, nullable fields, credit score limits, debt-to-income percent interpretation, and previous-default count.
- Empty and oversized batches; mixed-validity batch data; one inference invocation per batch where supported by source.
- Model missing, corrupt metadata, feature-order mismatch, invalid configuration.
- Deterministic prediction result shape and type; probability range; threshold behaviour, including near-boundary cases.
- Privacy: no raw applicant financial data or identifying information in logs; request ID suitable for correlation.
- Security: dependencies, container build context, .env patterns, Git history, data and artifact provenance.
- Regression selection based on requirement → component → test dependencies.

## Publication checklist (blocking)

- [ ] Confirm instructor/course permission for redistribution of source, starter files, model artifacts, and datasets.
- [ ] Exclude original applicant-level records unless explicitly permitted; use synthetic examples.
- [ ] Inspect notebooks, notebook outputs, screenshots, and reports for sensitive records and absolute local paths.
- [ ] Check all current and historical tracked files for secrets, keys, personal data, and private configuration.
- [ ] Confirm `.gitignore` / `.dockerignore` exclusions and no accidentally staged artifacts.
- [ ] Review licenses and third-party provenance; do not publish artifacts merely because they were submitted for grading.
- [ ] Run application and test suites from a clean checkout before changing project architecture.
- [ ] Capture actual, dated verification evidence and document any remaining limitations.

## Interview demonstration outline (to rehearse after verification)

1. **0:00–0:45** — Business problem, human-in-the-loop loan review, architecture.
2. **0:45–1:30** — Start Docker and show `GET /health` and `/docs`.
3. **1:30–2:30** — Valid synthetic single prediction and request ID.
4. **2:30–3:30** — Invalid request (422) and batch cap (413) or an equivalent reliably reproducible edge case.
5. **3:30–4:30** — Run automated tests; show Postman/CI evidence where verified.
6. **4:30–5:00** — Explain threshold trade-off, privacy approach, limitations, and future improvements.

**Demo failure plan:** Have validated screenshots, recorded outputs, and a self-contained API contract/test artifact available if Docker networking, environment setup, or live CI access fails.
