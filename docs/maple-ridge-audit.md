# Maple Ridge — Evidence and Public Release Audit

**Audit status:** Source archive received and inspected on December 30, 2026; reproduction in the pinned environment and public-release approval remain outstanding.

**Reviewed source material:** Matthew Braithwaite, *Final Project Report — Maple Ridge Loan-Risk Service* (October 29, 2026), the earlier README, and the uploaded `Braithwaite-Matthew-FP.zip` (25 files; about 3.28 MB expanded). No source files or datasets have been uploaded to GitHub.

**Evidence notation**

- **R — Reported:** Described in the submitted report or README, not independently rerun in this portfolio audit.
- **V — Source-verified:** Confirmed directly against the archived source or configuration. Functional execution is tracked separately.
- **P — Proposed:** Enhancement, not part of the established baseline.
- **B — Blocked:** Cannot verify until environmental compatibility or publication permissions are established.

## Claimed capabilities requiring source verification

| Capability | Status | Next evidence |
| --- | --- | --- |
| Python 3.10 / scikit-learn 1.7.2 environment | V (pinned only) | Reproduce in Python 3.10 with exact pinned requirements |
| FastAPI endpoints `/health`, `/version`, `/predict`, `/predict/batch` | V (source) | Rerun synthetic HTTP checks in pinned environment |
| Pydantic input validation / HTTP 422 | V (source) | Exercise negative and boundary inputs in pinned environment |
| Configurable `MAX_BATCH` / HTTP 413 | V (source) | Rerun configuration/limit demonstration |
| Unavailable model / HTTP 503 | V (source) | Rerun failure-mode tests in pinned environment |
| Model and metadata loading / feature-order checks | V (source) | Verify in pinned environment |
| Logistic regression pipeline and threshold selection | V (metadata/notebooks) | Reproduce notebooks and metrics with permitted data |
| pytest unit and API tests | V (source); B (portable execution) | 22 pass, 7 fail in mismatched Python 3.13/scikit-learn 1.8 environment; rerun on 3.10/1.7.2 |
| Postman collection | V (file present) | Rerun against pinned-runtime container |
| Docker local operation | V (Dockerfile present); R (historical demo) | Build and verify actual container |
| Privacy-conscious diagnostic logging | V (source) | Verify via runtime log assertions in pinned environment |
| GitHub Actions CI/CD | P | Design after baseline verification |
| Playwright API tests with TypeScript | P | Add only if they demonstrate a distinct contract-testing benefit |
| Cloud Run deployment | B | No evidence in the reviewed final report; do not advertise |

## Historical measurements — reported, not freshly verified

- pytest: **29 passed, 1 warning**.
- Postman: **12/12 assertions**, across four collection requests.
- Final test set: **5,000** applications, **28.20%** flagged, **49.36% precision**, **69.18% recall**, **79.52% accuracy** at threshold **0.25**.
- Local benchmark: median single-request response **14.8 ms**, p95 **30.0 ms**; around **83 requests/second** with five concurrent clients.

These belong in the interview case study only with their provenance, environment, and reproduction caveat. Do not treat local benchmark measurements as production capacity guarantees.

## Source archive findings — December 30, 2026

- ZIP integrity check passed: **25 entries**, approximately **3.28 MB uncompressed**.
- Source includes FastAPI app modules, two pytest test files, Dockerfile, pinned requirements, three notebooks, Postman collection, trained model/metadata, two CSV files, and submitted report.
- Python code passed an **AST syntax parse**; this does not prove runtime behaviour.
- The archive includes **25,375-row raw** and **25,000-row cleaned** loan-application CSV files. The raw file contains an application ID, applicant age, and financial data fields; treat both datasets as **restricted pending provenance/publication review**.
- The archive contains `.env.example` but **no real `.env` file**. The user also has a separate local `loan-risk-override.env` shown in a screenshot; do not stage or publish it.
- There is **no `.gitignore`** in the archive; create an appropriate ignore policy before initializing a public source repository.
- Initial pytest execution under the available analysis runtime (**Python 3.13.5, scikit-learn 1.8.0**) resulted in **22 passed / 7 failed / 30 warnings**. All seven failures converged on the same incompatible deserialized `SimpleImputer` attribute (`_fill_dtype`), consistent with loading the original scikit-learn **1.7.2** model artifact under an incompatible version. **Do not diagnose this as seven independent product defects.**
- Reproducing the baseline with **Python 3.10 and scikit-learn 1.7.2**, as pinned by the project, is the next verification step. No source code was changed for this test.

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

- [ ] Confirm instructor/course permission for redistribution of source, starter files, model artifacts, and datasets (rights currently unknown).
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
