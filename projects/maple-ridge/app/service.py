import json
import logging
import os
import uuid
from pathlib import Path

import joblib
import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("loan-risk-api")

REQUIRED_METADATA = ("version", "features", "operating_threshold")


def normalize_employment(value):
    # Map every spelling found in the export to one canonical value; return None for anything else
    if not isinstance(value, str):
        return None

    normalized = value.strip().lower().replace(" ", "-")

    valid_employment = {
        "employed",
        "self-employed",
        "retired",
        "unemployed"
    }

    if normalized in valid_employment:
        return normalized

    return None


def parse_percent(value):
    # Accept a number, or a string with or without a trailing % sign; return a float, or None for empty / missing

    if value is None:
        return None

    if isinstance(value, str):
        value = value.strip()

        if value == "":
            return None

        if value.endswith("%"):
            value = value[:-1].strip()

    return float(value)


def load_env(path=".env"):
    if not Path(path).exists():
        return
    for line in open(path):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key, value)

load_env()

MODEL_PATH = Path(os.environ.get("MODEL_PATH", "models/loan_default_model_v1.joblib"))
METADATA_PATH = Path(os.environ.get("METADATA_PATH", "models/loan_default_model_v1.json"))
MAX_BATCH = int(os.environ.get("MAX_BATCH", "500"))

model = None
METADATA = {}
THRESHOLD = None
FEATURES = []
NOT_READY_REASON = "artifacts not loaded yet"


def verify_artifacts(candidate, metadata):
    # Return None when the pair is consistent, otherwise one sentence naming the problem:
    # a required metadata key is missing, or metadata["features"] differs from candidate.feature_names_in_

    # Check that all required metadata fields exist
    for key in REQUIRED_METADATA:
        if key not in metadata:
            return f"Missing required metadata key: {key}."

    # Verify the metadata features match the trained model
    if metadata["features"] != candidate.feature_names_in_.tolist():
        return "Metadata features do not match the trained model."

    return None


def load_artifacts():
    # load both files once; if a file is missing or verify_artifacts reports a problem,
    # log an ERROR, set NOT_READY_REASON, leave model as None, and RETURN (never raise)

    global model, METADATA, THRESHOLD, FEATURES, NOT_READY_REASON

    # Reset the service state before loading
    model = None
    METADATA = {}
    THRESHOLD = None
    FEATURES = []
    NOT_READY_REASON = "artifacts not loaded yet"

    try:
        # Verify both files exist
        if not MODEL_PATH.is_file():
            raise FileNotFoundError(f"Missing model file: {MODEL_PATH}")

        if not METADATA_PATH.is_file():
            raise FileNotFoundError(f"Missing metadata file: {METADATA_PATH}")

        # Load the model and metadata
        candidate = joblib.load(MODEL_PATH)

        with open(METADATA_PATH, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        # Verify the loaded artifact pair
        problem = verify_artifacts(candidate, metadata)

        if problem is not None:
            NOT_READY_REASON = problem
            logger.error("Model not ready: %s", problem)
            return

        # Prepare configuration before marking the model as ready
        threshold = float(metadata["operating_threshold"])

        if not 0 < threshold < 1:
            raise ValueError("Operating threshold must be between 0 and 1.")

        features = list(metadata["features"])

    except Exception as error:
        NOT_READY_REASON = f"Artifact loading failed: {error}"
        logger.error("Model not ready: %s", NOT_READY_REASON)
        return

    # Store the verified artifacts
    model = candidate
    METADATA = metadata
    THRESHOLD = threshold
    FEATURES = features
    NOT_READY_REASON = None

    logger.info("Model loaded successfully: version %s", METADATA["version"])


def is_ready():
    return model is not None


def status():
    # Model_loaded, model_version, operating_threshold, not_ready_reason

    return {
        "model_loaded": is_ready(),
        "model_version": METADATA.get("version"),
        "operating_threshold": THRESHOLD,
        "not_ready_reason": NOT_READY_REASON
    }


def new_request_id():
    return uuid.uuid4().hex


def _frame(records):
    # Build the DataFrame the pipeline expects (columns exactly FEATURES, in order)
    # Convert application records into a DataFrame
    df_records = pd.DataFrame(records)

    # Select the required features in the trained model's order
    df_records = df_records[FEATURES].copy()

    # Apply the same normalization rules used during training
    df_records["employment_status"] = (
        df_records["employment_status"].apply(normalize_employment)
    )

    df_records["debt_to_income_pct"] = (
        df_records["debt_to_income_pct"].apply(parse_percent)
    )

    return df_records


def predict_one(application_dict, threshold=None):
    # One predict_proba call; verdict at the threshold actually used; probability rounded to 3 decimals
    # Verify that the model is available
    if model is None:
        raise RuntimeError(NOT_READY_REASON or "Model unavailable.")

    # Use the saved threshold unless an override is provided
    threshold_used = THRESHOLD if threshold is None else float(threshold)

    # Verify the threshold is available
    if threshold_used is None:
        raise RuntimeError("Operating threshold is not loaded.")

    # Verify the threshold is within the accepted range
    if not 0 < threshold_used < 1:
        raise ValueError("Threshold must be between 0 and 1.")

    # Prepare the application for model inference
    df_input = _frame([application_dict])

    # Predict the probability of default
    probability = float(model.predict_proba(df_input)[0, 1])

    # Classify using the actual operating threshold
    verdict = "high-risk" if probability >= threshold_used else "low-risk"

    return threshold_used, {
        "default_prediction": verdict,
        "default_probability": round(probability, 3)
    }


def predict_many(application_dicts, threshold=None):
    # ONE predict_proba call for the whole list; return (threshold_used, list of verdict + probability)
    # Verify that the model is available
    if model is None:
        raise RuntimeError(NOT_READY_REASON or "Model unavailable.")

    # Use the saved threshold unless an override is provided
    threshold_used = THRESHOLD if threshold is None else float(threshold)

    # Verify the threshold is available
    if threshold_used is None:
        raise RuntimeError("Operating threshold is not loaded.")

    # Verify the threshold is within the accepted range
    if not 0 < threshold_used < 1:
        raise ValueError("Threshold must be between 0 and 1.")

    # Prepare all applications in one DataFrame
    df_input = _frame(application_dicts)

    # Make one prediction call for the entire batch
    probabilities = model.predict_proba(df_input)[:, 1]

    predictions = []

    # Build one response for each application
    for probability in probabilities:
        probability = float(probability)

        verdict = (
            "high-risk" if probability >= threshold_used
            else "low-risk"
        )

        predictions.append({
            "default_prediction": verdict,
            "default_probability": round(probability, 3)
        })

    return threshold_used, predictions