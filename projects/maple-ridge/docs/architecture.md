# Maple Ridge — API Architecture

The public deployment uses a **synthetic** model generated during the Docker build. The original Vanier project model and source datasets are not included.

```mermaid
flowchart TD
    A[Swagger UI or Postman client] --> B[FastAPI routes: app/main.py]
    B --> C[Pydantic request schemas: app/schemas.py]
    C --> D[Inference service: app/service.py]
    D --> E[Scikit-learn preprocessing + logistic regression]
    F[Deterministic synthetic model builder] --> G[Joblib model and JSON metadata]
    G --> D
    D --> H[Risk response: request ID, label, probability, threshold]
    D --> I[Privacy-conscious diagnostic logging]
    B --> J[Health and version endpoints]
```

## Design decisions

- **Model serving separate from HTTP routing.** `app/main.py` owns endpoint contracts; `app/service.py` owns artifact loading, preprocessing and predictions.
- **Schema-first validation.** Pydantic rejects invalid categories, out-of-range credit scores, and unexpected fields with HTTP 422.
- **Batch inference.** The batch endpoint applies a configured cap and invokes the model once on a dataframe, rather than looping through individual calls.
- **Availability checks.** A failed artifact load yields HTTP 503, not a silent fallback.
- **Auditability without applicant payloads.** Request identifiers are recorded alongside model outputs and timing-related diagnostic context; no applicant fields are intentionally logged.
- **Honest model provenance.** The synthetic demonstration has no validated real lending utility. The historical model measurements remain attributed to the original coursework.

## Engineering limitations

No authentication, rate limiting, production monitoring, calibration audit, legal fairness review, or live lending integration. Do not submit real personal/financial records to public demo endpoints.
