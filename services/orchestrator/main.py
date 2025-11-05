from fastapi import FastAPI
from datetime import datetime

app = FastAPI()

# Mock in-memory DB
MODELS = [
    {"id": 1, "name": "example-model", "status": "ready", "created_at": str(datetime.utcnow())}
]

@app.get("/models")
def list_models():
    return MODELS

@app.get("/models/{model_id}")
def get_model(model_id: int):
    for m in MODELS:
        if m["id"] == model_id:
            return m
    return {"error": "Model not found"}

@app.get("/")
def root():
    return {"status": "orchestrator running"}
