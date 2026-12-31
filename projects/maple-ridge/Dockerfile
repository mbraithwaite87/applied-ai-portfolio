FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY app/ ./app/
COPY scripts/ ./scripts/
RUN python scripts/build_demo_model.py
ENV MODEL_PATH=models/loan_default_model_v1.joblib \
    METADATA_PATH=models/loan_default_model_v1.json \
    MAX_BATCH=500
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
