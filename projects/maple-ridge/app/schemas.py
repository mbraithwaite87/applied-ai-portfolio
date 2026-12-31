from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class LoanApplication(BaseModel):
    # Forbid unexpected fields and provide a worked API example
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "employment_status": "employed",
                    "annual_income": 55000.0,
                    "credit_score": 700.0,
                    "debt_to_income_pct": 25.5,
                    "home_ownership": "rent",
                    "previous_defaults": 0
                }
            ]
        }
    )

    # one field per model input, with a type, a rule (ge/gt/le/lt or Literal), and a description
    employment_status: Literal[
        "employed",
        "self-employed",
        "retired",
        "unemployed"
    ] = Field(
        ...,
        description="Employment status at the time of application."
    )

    # Income may be missing and will be imputed by the pipeline
    annual_income: float | None = Field(
        default=None,
        gt=0,
        description="Declared gross annual income in CAD."
    )

    # Credit score may be missing and will be imputed by the pipeline
    credit_score: float | None = Field(
        default=None,
        ge=300,
        le=850,
        description="Applicant's credit bureau score (300-850)."
    )

    # Debt-to-income ratio as a numeric percentage
    debt_to_income_pct: float = Field(
        ...,
        ge=0,
        description="Debt-to-income ratio in percentage points."
    )

    # Housing situation at the time of application
    home_ownership: Literal[
        "own",
        "mortgage",
        "rent"
    ] = Field(
        ...,
        description="Applicant's housing situation."
    )

    # Number of previous loan defaults
    previous_defaults: int = Field(
        ...,
        ge=0,
        description="Number of previous defaults on the applicant's credit file."
    )


class RiskResponse(BaseModel):
    # request_id, default_prediction ("high-risk" | "low-risk"), default_probability, model_version, threshold_used
    request_id: str = Field(
        ...,
        description="Unique identifier for tracing the request."
    )

    default_prediction: Literal["high-risk", "low-risk"] = Field(
        ...,
        description="Loan risk classification."
    )

    default_probability: float = Field(
        ...,
        ge=0,
        le=1,
        description="Estimated probability of loan default."
    )

    model_version: int = Field(
        ...,
        ge=1,
        description="Version of the trained model."
    )

    threshold_used: float = Field(
        ...,
        gt=0,
        lt=1,
        description="Classification threshold used for the prediction."
    )


class BatchPrediction(BaseModel):
    default_prediction: Literal["high-risk", "low-risk"]
    default_probability: float = Field(..., ge=0, le=1)


class BatchResponse(BaseModel):
    # Request_id, count, model_version, threshold_used, predictions (a list of verdict + probability)

    request_id: str = Field(
        ...,
        description="Unique identifier for tracing the batch request."
    )

    count: int = Field(
        ...,
        ge=1,
        description="Number of predictions in the batch."
    )

    model_version: int = Field(..., ge=1)

    threshold_used: float = Field(..., gt=0, lt=1)

    predictions: list[BatchPrediction] = Field(
        ...,
        description="Prediction results for each application."
    )

    # Verify the reported count matches the actual predictions
    @model_validator(mode="after")
    def validate_count(self):
        if self.count != len(self.predictions):
            raise ValueError(
                "Count must match the number of predictions."
            )

        return self

