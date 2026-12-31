
import pytest

from app import service


# ---------------------------------------------------------
# Test employment status normalization
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "value, expected",
    [
        ("Employed", "employed"),
        ("EMPLOYED", "employed"),
        ("Self Employed", "self-employed"),
        ("Self-Employed", "self-employed"),
        ("RETIRED", "retired"),
        (" unemployed ", "unemployed"),
        ("student", None),
        (None, None)
    ]
)
def test_normalize_employment(value, expected):
    # Act
    result = service.normalize_employment(value)

    # Assert
    assert result == expected


# ---------------------------------------------------------
# Test percentage parsing
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "value, expected",
    [
        (39.7, 39.7),
        ("39.7%", 39.7),
        (" 39.7% ", 39.7),
        (None, None),
        ("", None)
    ]
)
def test_parse_percent(value, expected):
    # Act
    result = service.parse_percent(value)

    # Assert
    assert result == expected


# ---------------------------------------------------------
# Synthetic applicant fixtures
# ---------------------------------------------------------

@pytest.fixture
def safe_applicant():
    return {
        "employment_status": "employed",
        "annual_income": 55000,
        "credit_score": 700,
        "debt_to_income_pct": 25.5,
        "home_ownership": "rent",
        "previous_defaults": 0
    }


@pytest.fixture
def risky_applicant():
    return {
        "employment_status": "self-employed",
        "annual_income": 35000,
        "credit_score": 550,
        "debt_to_income_pct": 45.0,
        "home_ownership": "mortgage",
        "previous_defaults": 2
    }


@pytest.fixture
def borderline_applicant():
    return {
        "employment_status": "employed",
        "annual_income": 48000,
        "credit_score": 640,
        "debt_to_income_pct": 32.0,
        "home_ownership": "rent",
        "previous_defaults": 1
    }


# ---------------------------------------------------------
# Test single prediction and response structure
# ---------------------------------------------------------

def test_predict_one(
    safe_applicant,
    risky_applicant,
    borderline_applicant
):
    # Arrange: Load the trained model
    service.load_artifacts()
    assert service.is_ready()

    applicants = [
        safe_applicant,
        risky_applicant,
        borderline_applicant
    ]

    # Act and Assert: Verify all three predictions
    for applicant in applicants:
        threshold, prediction = service.predict_one(applicant)

        assert threshold == 0.25

        assert set(prediction) == {
            "default_prediction",
            "default_probability"
        }

        assert prediction["default_prediction"] in [
            "high-risk",
            "low-risk"
        ]

        assert 0 <= prediction["default_probability"] <= 1

    # Verify previously established reference predictions
    safe_threshold, safe_prediction = service.predict_one(
        safe_applicant
    )

    risky_threshold, risky_prediction = service.predict_one(
        risky_applicant
    )

    assert safe_prediction["default_prediction"] == "low-risk"
    assert 0 < safe_prediction["default_probability"] < 0.25

    assert risky_prediction["default_prediction"] == "high-risk"
    assert 0.25 <= risky_prediction["default_probability"] <= 1


# ---------------------------------------------------------
# Test classification threshold override
# ---------------------------------------------------------

def test_predict_one_threshold_override(safe_applicant):
    # Arrange
    service.load_artifacts()
    assert service.is_ready()

    # Act: Override the operating threshold
    threshold, prediction = service.predict_one(
        safe_applicant,
        threshold=0.01
    )

    # Assert
    assert threshold == 0.01
    assert prediction["default_prediction"] == "high-risk"
    assert 0 < prediction["default_probability"] < 0.25


# ---------------------------------------------------------
# Test valid model and metadata artifacts
# ---------------------------------------------------------

def test_verify_artifacts_valid():
    # Arrange
    service.load_artifacts()
    assert service.is_ready()

    # Act
    result = service.verify_artifacts(
        service.model,
        service.METADATA
    )

    # Assert
    assert result is None


# ---------------------------------------------------------
# Test metadata with incorrect feature order
# ---------------------------------------------------------

def test_verify_artifacts_invalid_features():
    # Arrange
    service.load_artifacts()
    assert service.is_ready()

    # Create invalid metadata without modifying the original
    invalid_metadata = service.METADATA.copy()

    invalid_metadata["features"] = list(
        reversed(service.METADATA["features"])
    )

    # Act
    result = service.verify_artifacts(
        service.model,
        invalid_metadata
    )

    # Assert
    assert result is not None