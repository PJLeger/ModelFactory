from fastapi import FastAPI
from pydantic import BaseModel
import time, threading

app = FastAPI()

models_db = {}

class ModelRequest(BaseModel):
    name: str
    description: str | None = None

def worker():
    while True:
        for id, m in models_db.items():
            if m["status"] == "new":
                m["status"] = "processing"
                time.sleep(3)  # simulate model training
                m["status"] = "completed"
        time.sleep(1)

threading.Thread(target=worker, daemon=True).start()

@app.post("/models")
def create_model(req: ModelRequest):
    import uuid, time
    id = uuid.uuid4().hex[:8]
    models_db[id] = {
        "id": id,
        "name": req.name,
        "description": req.description,
        "status": "new",
        "created_at": time.time(),
    }
    return models_db[id]

@app.get("/models")
def list_models():
    return {"models": list(models_db.values())}

@app.get("/models/{model_id}")
def get_model(model_id: str):
    return models_db.get(model_id, {"error": "not found"})
