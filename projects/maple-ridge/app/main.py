from fastapi import FastAPI, HTTPException, Query

from app import service
from app.schemas import BatchResponse, LoanApplication, RiskResponse

API_VERSION = "1.0"

# Title, version, description
app = FastAPI(
    title="Maple Ridge — Loan Risk API Demo",
    version=API_VERSION,
    description=(
        "Educational demonstration using a synthetic machine learning model. Do not submit real applicant data or use predictions for lending decisions."
    )
)

service.load_artifacts()

# GET /health — 200 with status and service.status() when ready, 503 with the reason otherwise
@app.get(
    "/health",
    tags=["Monitoring"],
    summary="Check prediction service readiness"
)
def health():
    current_status = service.status()

    if not service.is_ready():
        raise HTTPException(
            status_code=503,
            detail=current_status["not_ready_reason"]
        )

    return {
        "status": "ready",
        **current_status
    }


# GET /version — api_version plus service.status()
@app.get(
    "/version",
    tags=["Monitoring"],
    summary="Retrieve API and model version information"
)
def version():
    return {
        "api_version": API_VERSION,
        **service.status()
    }


# POST /predict — 503 guard first; optional threshold query
# response_model=RiskResponse
@app.post(
    "/predict",
    response_model=RiskResponse,
    tags=["Predictions"],
    summary="Predict default risk for one loan application"
)
def predict(
    application: LoanApplication,
    threshold: float | None = Query(
        default=None,
        gt=0,
        lt=1,
        description="Optional classification threshold."
    )
):
    # Verify the prediction service is available
    if not service.is_ready():
        raise HTTPException(
            status_code=503,
            detail=service.status()["not_ready_reason"]
        )

    # Generate the prediction
    threshold_used, prediction = service.predict_one(
        application.model_dump(),
        threshold=threshold
    )

    # Generate a unique request identifier
    request_id = service.new_request_id()
    model_version = service.METADATA["version"]

    # Log prediction metadata without applicant information
    service.logger.info(
        "request_id=%s verdict=%s probability=%.3f threshold=%.3f model_version=%s",
        request_id,
        prediction["default_prediction"],
        prediction["default_probability"],
        threshold_used,
        model_version
    )

    # Return the validated response
    return RiskResponse(
        request_id=request_id,
        default_prediction=prediction["default_prediction"],
        default_probability=prediction["default_probability"],
        model_version=model_version,
        threshold_used=threshold_used
    )


# POST /predict/batch — 503 guard; 422 for an empty list;
# 413 above service.MAX_BATCH; one predict_proba call through
# service.predict_many; one request_id for the batch;
# response_model=BatchResponse

@app.post(
    "/predict/batch",
    response_model=BatchResponse,
    tags=["Predictions"],
    summary="Predict default risk for multiple loan applications"
)
def predict_batch(
    applications: list[LoanApplication],
    threshold: float | None = Query(
        default=None,
        gt=0,
        lt=1,
        description="Optional classification threshold."
    )
):
    # Verify the prediction service is available
    if not service.is_ready():
        raise HTTPException(
            status_code=503,
            detail=service.status()["not_ready_reason"]
        )

    # Reject an empty batch
    if not applications:
        raise HTTPException(
            status_code=422,
            detail="Batch must contain at least one application."
        )

    # Enforce the maximum batch size
    if len(applications) > service.MAX_BATCH:
        raise HTTPException(
            status_code=413,
            detail=f"Batch exceeds maximum of {service.MAX_BATCH} applications."
        )

    # Convert validated applications into dictionaries
    application_dicts = [
        application.model_dump()
        for application in applications
    ]

    # Generate predictions for the entire batch
    threshold_used, predictions = service.predict_many(
        application_dicts,
        threshold=threshold
    )

    # Generate one identifier for the batch
    request_id = service.new_request_id()
    model_version = service.METADATA["version"]

    # Log batch metadata without applicant information
    service.logger.info(
        "request_id=%s count=%d threshold=%.3f model_version=%s",
        request_id,
        len(predictions),
        threshold_used,
        model_version
    )

    # Return the validated batch response
    return BatchResponse(
        request_id=request_id,
        count=len(predictions),
        model_version=model_version,
        threshold_used=threshold_used,
        predictions=predictions
    )