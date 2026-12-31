# Verification Evidence and Provenance

## Public synthetic demonstration

- **Date checked:** December 30, 2026 (America/Toronto).
- **Environment:** Python 3.13.5, scikit-learn 1.8.0, FastAPI 0.128.2, Pydantic 2.13.5. This is the analysis environment, **not** the Docker-pinned Python 3.10 / scikit-learn 1.7.2 environment.
- **Synthetic model:** Generated deterministically from `scripts/build_demo_model.py`, using only randomly generated features and labels.
- **pytest:** 29 passed, 0 failed in the above environment.
- **In-process TestClient smoke results:** `GET /health` = 200, `POST /predict` valid = 200, invalid credit score = 422, batch = 200, oversized batch = 413.
- **Docker/cloud:** NOT run or verified by this environment. A CI workflow is defined, but check the actual GitHub Actions run before citing it as passing.

The demonstration produces different probability values from the originally trained course model. They are **not comparable** as model-quality metrics.

## Original academic project (historical report, not rerun)

- The course report documents 29 passing pytest tests, 12/12 Postman assertions, and local Docker operation.
- It reports a 5,000-record held-out final test set with 28.20% flagged at threshold 0.25, 49.36% precision, 69.18% recall, and 79.52% accuracy.
- These metrics refer solely to the **original course-trained model**, whose datasets and model artifact are not published here. They must not be attributed to the public synthetic model.

## Open verification actions

- [ ] Confirm Python 3.10/scikit-learn 1.7.2 CI run is green.
- [ ] Complete a real Docker build and API smoke test in the target deployment environment.
- [ ] Verify no sensitive inputs or secrets are leaked through logs, deployment diagnostics, or tracked files.
- [ ] Validate external hosting after deployment and capture the URL only once confirmed.
