"""Generate a reproducible synthetic ML artifact for the public demonstration.

This intentionally does NOT use or reproduce the original course dataset or model.
Predictions are illustrative and MUST NOT be used to make lending decisions.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "models"
FEATURES = ["employment_status", "annual_income", "credit_score", "debt_to_income_pct", "home_ownership", "previous_defaults"]


def generate_model():
    rng = np.random.default_rng(42)
    count = 6000
    employment = rng.choice(["employed", "self-employed", "retired", "unemployed"],count,p=[.64,.14,.12,.10])
    ownership = rng.choice(["rent", "mortgage", "own"],count,p=[.43,.40,.17])
    income = np.clip(rng.normal(58000,24000,count),12000,160000)
    score = np.clip(rng.normal(660,80,count),300,850)
    dti = np.clip(rng.normal(31,13,count),0,95)
    previous = rng.choice([0,1,2,3],count,p=[.81,.13,.05,.01])
    logits = (-1.6 + .85*(630-score)/60 + .55*(dti-30)/15 + 1.2*previous
              + .35*(employment=="self-employed") + .65*(employment=="unemployed")
              + .35*(50000-income)/30000)
    probabilities = 1/(1+np.exp(-logits))
    labels = rng.binomial(1,probabilities)
    records = pd.DataFrame({"employment_status":employment,"annual_income":income,"credit_score":score,
                            "debt_to_income_pct":dti,"home_ownership":ownership,"previous_defaults":previous}, columns=FEATURES)
    numbers=["annual_income","credit_score","debt_to_income_pct","previous_defaults"]
    categories=["employment_status","home_ownership"]
    transform = ColumnTransformer([
        ("numeric",Pipeline([("imputer",SimpleImputer(strategy="median")),("standardize",StandardScaler())]),numbers),
        ("categorical",OneHotEncoder(handle_unknown="ignore"),categories)
    ])
    model = Pipeline([("preprocess",transform), ("classifier",LogisticRegression(max_iter=1000,random_state=42))])
    model.fit(records,labels)
    OUTPUT.mkdir(parents=True,exist_ok=True)
    joblib.dump(model,OUTPUT/"loan_default_model_v1.joblib")
    metadata={"version":1,"features":FEATURES,"operating_threshold":0.25,
              "sklearn_version":sklearn.__version__,"dataset":"synthetic demonstration data, random_state=42",
              "intended_use":"educational API demonstration only; not validated for credit decisions",
              "note":"This is not the original Vanier course model and has no production validation metrics."}
    (OUTPUT/"loan_default_model_v1.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    print("Created synthetic demonstration model with scikit-learn",sklearn.__version__)


if __name__=="__main__":
    generate_model()
