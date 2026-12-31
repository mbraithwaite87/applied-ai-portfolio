
import logging
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app import service
from app.main import app


client = TestClient(app)


# ---------------------------------------------------------
# Synthetic applicant fixtures
# ---------------------------------------------------------

@pytest.fixture
def valid_application():
    return {
        "employment_status": "employed",
        "annual_income": 55000,
        "credit_score": 700,
        "debt_to_income_pct": 25.5,
        "home_ownership": "rent",
        "previous_defaults": 0
    }


@pytest.fixture
def risky_application():
    return {
        "employment_status": "self-employed",
        "annual_income": 35000,
        "credit_score": 550,
        "debt_to_income_pct": 45.0,
        "home_ownership": "mortgage",
        "previous_defaults": 2
    }


# ---------------------------------------------------------
# Test health endpoint
# ---------------------------------------------------------

def test_health_ready():
    # Arrange
    assert service.is_ready()

    # Act
    response = client.get("/health")

    # Assert
    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ready"
    assert data["model_loaded"] is True
    assert data["model_version"] == 1
    assert data["operating_threshold"] == 0.25
    assert data["not_ready_reason"] is None


# ---------------------------------------------------------
# Test Swagger documentation
# ---------------------------------------------------------

def test_docs_available():
    # Act
    response = client.get("/docs")

    # Assert
    assert response.status_code == 200
    assert "swagger" in response.text.lower()


# ---------------------------------------------------------
# Test API version endpoint
# ---------------------------------------------------------

def test_version():
    # Act
    response = client.get("/version")

    # Assert
    assert response.status_code == 200

    data = response.json()

    assert data["api_version"] == "1.0"
    assert data["model_loaded"] is True
    assert data["model_version"] == 1


# ---------------------------------------------------------
# Test successful single prediction
# ---------------------------------------------------------

def test_predict_success(valid_application):
    # Act
    response = client.post(
        "/predict",
        json=valid_application
    )

    # Assert
    assert response.status_code == 200

    data = response.json()

    assert set(data) == {
        "request_id",
        "default_prediction",
        "default_probability",
        "model_version",
        "threshold_used"
    }

    assert data["request_id"]
    assert data["default_prediction"] == "low-risk"
    assert 0 < data["default_probability"] < 0.25
    assert data["model_version"] == 1
    assert data["threshold_used"] == 0.25


# ---------------------------------------------------------
# Test invalid credit score
# ---------------------------------------------------------

def test_predict_invalid_credit_score(valid_application):
    # Arrange
    invalid_application = valid_application.copy()
    invalid_application["credit_score"] = 851

    # Act
    response = client.post(
        "/predict",
        json=invalid_application
    )

    # Assert
    assert response.status_code == 422

    error = response.json()["detail"][0]

    assert error["loc"] == ["body", "credit_score"]
    assert error["type"] == "less_than_equal"


# ---------------------------------------------------------
# Test classification threshold override
# ---------------------------------------------------------

def test_predict_threshold_override(valid_application):
    # Act
    response = client.post(
        "/predict",
        params={"threshold": 0.01},
        json=valid_application
    )

    # Assert
    assert response.status_code == 200

    data = response.json()

    assert data["threshold_used"] == 0.01
    assert 0 < data["default_probability"] < 0.25
    assert data["default_prediction"] == "high-risk"


# ---------------------------------------------------------
# Test successful batch prediction
# ---------------------------------------------------------

def test_batch_success(valid_application, risky_application):
    # Arrange
    applications = [
        valid_application,
        risky_application
    ]

    # Act
    response = client.post(
        "/predict/batch",
        json=applications
    )

    # Assert
    assert response.status_code == 200

    data = response.json()

    assert data["request_id"]
    assert data["count"] == 2
    assert data["model_version"] == 1
    assert data["threshold_used"] == 0.25
    assert len(data["predictions"]) == 2

    assert data["predictions"][0]["default_prediction"] == "low-risk"
    assert 0 <= data["predictions"][0]["default_probability"] < 0.25
    assert data["predictions"][1]["default_prediction"] == "high-risk"
    assert 0.25 <= data["predictions"][1]["default_probability"] <= 1


# ---------------------------------------------------------
# Test empty batch rejection
# ---------------------------------------------------------

def test_batch_empty():
    # Act
    response = client.post(
        "/predict/batch",
        json=[]
    )

    # Assert
    assert response.status_code == 422

    assert response.json()["detail"] == (
        "Batch must contain at least one application."
    )


# ---------------------------------------------------------
# Test maximum batch capacity
# ---------------------------------------------------------

def test_batch_too_large(
    monkeypatch,
    valid_application,
    risky_application
):
    # Arrange: Temporarily allow only one application
    monkeypatch.setattr(service, "MAX_BATCH", 1)

    applications = [
        valid_application,
        risky_application
    ]

    # Act
    response = client.post(
        "/predict/batch",
        json=applications
    )

    # Assert
    assert response.status_code == 413

    assert response.json()["detail"] == (
        "Batch exceeds maximum of 1 applications."
    )


# ---------------------------------------------------------
# Verify one model inference call for a batch
# ---------------------------------------------------------

def test_batch_single_inference_call(
    monkeypatch,
    valid_application,
    risky_application
):
    # Arrange: Track calls to the trained model
    assert service.model is not None

    prediction_spy = Mock(
        wraps=service.model.predict_proba
    )

    monkeypatch.setattr(
        service.model,
        "predict_proba",
        prediction_spy
    )

    applications = [
        valid_application,
        risky_application
    ]

    # Act
    response = client.post(
        "/predict/batch",
        json=applications
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["count"] == 2
    assert prediction_spy.call_count == 1


# ---------------------------------------------------------
# Test service unavailable (HTTP 503)
# ---------------------------------------------------------

def test_model_unavailable(monkeypatch, valid_application):
    # Arrange: Simulate a model outage
    monkeypatch.setattr(service, "model", None)

    monkeypatch.setattr(
        service,
        "NOT_READY_REASON",
        "Simulated model outage"
    )

    # Act
    health_response = client.get("/health")

    predict_response = client.post(
        "/predict",
        json=valid_application
    )

    batch_response = client.post(
        "/predict/batch",
        json=[valid_application]
    )

    # Assert
    assert health_response.status_code == 503
    assert predict_response.status_code == 503
    assert batch_response.status_code == 503

    assert predict_response.json()["detail"] == (
        "Simulated model outage"
    )


# ---------------------------------------------------------
# Test prediction logging privacy
# ---------------------------------------------------------

def test_prediction_logging_privacy(
    caplog,
    valid_application
):
    # Arrange
    caplog.clear()

    # Act
    with caplog.at_level(
        logging.INFO,
        logger="loan-risk-api"
    ):
        response = client.post(
            "/predict",
            json=valid_application
        )

    # Assert
    assert response.status_code == 200

    request_id = response.json()["request_id"]

    # Find prediction log entries
    prediction_logs = [
        record.getMessage()
        for record in caplog.records
        if record.name == "loan-risk-api"
        and "request_id=" in record.getMessage()
    ]

    # Exactly one prediction log line
    assert len(prediction_logs) == 1

    log_message = prediction_logs[0]

    # Verify required operational information
    assert request_id in log_message
    assert "verdict=low-risk" in log_message
    assert f"probability={response.json()['default_probability']:.3f}" in log_message
    assert "threshold=0.250" in log_message
    assert "model_version=1" in log_message

    # Exclude the generated ID from privacy comparisons
    log_without_id = log_message.replace(request_id, "")

    # Applicant information must not appear in logs
    sensitive_values = [
        "55000",
        "700",
        "25.5",
        "employed",
        "rent"
    ]

    for value in sensitive_values:
        assert value not in log_without_id
