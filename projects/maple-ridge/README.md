# Maple Ridge Loan-Risk API — Public Demonstration

**Python · FastAPI · Pydantic · scikit-learn · pytest · Docker**

A decision-support API originally created for the Vanier College AI Model Deployment course. It accepts a synthetic loan applicant, validates six inputs, and returns a default-risk probability and classification. It **does not approve, deny, or recommend real loan decisions**.

> **Important provenance notice:** The publicly runnable model is an independently generated, deterministic **synthetic demonstration model**, not the original submitted course model. The original course dataset, model artifact, and notebooks are intentionally excluded while redistribution permissions are reviewed. Published demo predictions are not the October 2026 course evaluation results and have no real-world financial validity. **Never submit real applicant data to a public demonstration.**

## API contract

| Route | Purpose | Main response status |
| --- | --- | --- |
| `GET /health` | Model readiness | 200 ready / 503 unavailable |
| `GET /version` | API and model version | 200 |
| `POST /predict` | One applicant | 200 valid / 422 invalid / 503 unavailable |
| `POST /predict/batch` | List of applicants | 200 valid / 422 empty or invalid / 413 over capacity / 503 unavailable |

**Required fields**: `employment_status` (employed, self-employed, retired, unemployed), `debt_to_income_pct` (number >= 0), `home_ownership` (rent, mortgage, own), `previous_defaults` (integer >= 0). **Nullable**: `annual_income` (when present > 0), `credit_score` (when present 300–850). Extra fields are rejected.

### Synthetic request example

```json
{
  "employment_status": "employed",
  "annual_income": 55000,
  "credit_score": 700,
  "debt_to_income_pct": 25.5,
  "home_ownership": "rent",
  "previous_defaults": 0
}
```

Example commands after starting the server:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
$body = '{"employment_status":"employed","annual_income":55000,"credit_score":700,"debt_to_income_pct":25.5,"home_ownership":"rent","previous_defaults":0}'
Invoke-RestMethod -Uri http://127.0.0.1:8000/predict -Method Post -ContentType 'application/json' -Body $body
```

## Docker (recommended)

From this project's folder:

```powershell
docker build -t maple-ridge-demo .
docker run --rm -p 8000:8000 maple-ridge-demo
```

The image generates its synthetic scikit-learn model at **build time** using the same dependency versions as the runtime. Open `http://localhost:8000/docs` for the interactive Swagger API. Model readiness is checked at `/health`.

## Python local development

Requires **Python 3.10** and the pinned versions in `requirements.txt`.

```powershell
py -3.10 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python scripts/build_demo_model.py
python -m pytest tests -v
python -m uvicorn app.main:app --reload
```

Model generation must be rerun in the chosen Python/scikit-learn environment. Joblib artifacts are not guaranteed to load across scikit-learn versions. Never load untrusted serialized model files.

## Architecture

`POST /predict` → **FastAPI routes** (`app/main.py`) → **Pydantic contract** (`app/schemas.py`) → **inference service** (`app/service.py`) → **scikit-learn pipeline** (generated model).

- The service loads and verifies model/metadata on startup.
- Prediction responses include `request_id`, classification, rounded probability, model version, and threshold.
- Batch requests make one vectorized inference call.
- Diagnostic logging uses request IDs and model outputs; applicant input fields should not be logged.
- The classification threshold of 0.25 is a **demo setting** copied from the course design, not a calibrated business threshold for the synthetic model.

For an architecture diagram, see [docs/architecture.md](docs/architecture.md). For a five-minute rehearsal, see [docs/interview-demo.md](docs/interview-demo.md).

## Testing and quality

Run `python -m pytest tests -v` after generating the model. Tests cover endpoint status, response contracts, boundary rejection, model unavailability, batch enforcement, and logging privacy. CI builds the synthetic artifact from scratch before running pytest. Assertions referencing the exact historical course-model probabilities have been adapted to verify demo-model contracts and relative risk outcomes.

See [verification evidence](docs/qa-evidence.md) and the [synthetic Postman collection](postman/maple-ridge-synthetic.postman_collection.json).

**Portfolio context:** The original 2026 coursework documented a separate model with evaluated precision/recall and 29 passing tests. Those numbers **do not apply** to the independently generated demonstration model. The public repo keeps the authentic service architecture while protecting unavailable publication rights.

## Deployment

The Maple Ridge synthetic demonstration is hosted on Render as a Dockerized FastAPI web service.

- [Interactive API documentation](https://maple-ridge-loan-risk-demo.onrender.com/docs)
- [Application health](https://maple-ridge-loan-risk-demo.onrender.com/health)
- [Version information](https://maple-ridge-loan-risk-demo.onrender.com/version)

Infrastructure configuration is maintained in `render.yaml`.
Deployments are manually controlled following code review and successful CI verification.

The free hosting instance may suspend after inactivity.
Allow approximately one minute for the initial request.

## Limitations

Educational synthetic model, no lending validation, fairness audit, calibration, monitoring, authentication, or rate limiting. Open internet access is suitable only for demonstration with synthetic inputs. Do not use the API for real financial decisions.
