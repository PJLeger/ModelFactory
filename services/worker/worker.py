import os, time, json, redis, io, traceback, requests
from minio import Minio
from openai import OpenAI

def log(msg): print(msg, flush=True)

# =========================================================
# 🧩 Setup
# =========================================================
REDIS_HOST = os.getenv("REDIS_HOST", "redis")
MINIO_HOST = os.getenv("MINIO_HOST", "minio:9000")
OPENAI_KEY = os.getenv("OPENAI_API_KEY", "sk-your-key-here")

# Redis
try:
    redis_client = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)
    redis_client.ping()
    log("✅ Connected to Redis")
except Exception as e:
    log(f"❌ Redis connection failed: {e}")
    raise

# MinIO
try:
    minio_client = Minio(MINIO_HOST, access_key="minioadmin", secret_key="minioadmin123", secure=False)
    bucket = "model-blueprints"
    if not minio_client.bucket_exists(bucket):
        minio_client.make_bucket(bucket)
        log(f"🪣 Created bucket: {bucket}")
    else:
        log(f"🪣 Bucket exists: {bucket}")
except Exception as e:
    log(f"❌ MinIO init failed: {e}")
    raise

# OpenAI client
client = None
if OPENAI_KEY and OPENAI_KEY.startswith("sk-"):
    try:
        client = OpenAI(api_key=OPENAI_KEY)
        log("✅ OpenAI API initialized")
    except Exception as e:
        log(f"⚠️ OpenAI init failed: {e}")
else:
    log("⚠️ No valid OpenAI key found. Running in simulation mode.")

# =========================================================
# 🧠 Worker Loop
# =========================================================
log("🚀 Worker started, waiting for blueprints...")

while True:
    try:
        job = redis_client.blpop("blueprint_queue", timeout=10)
        if not job:
            continue

        _, payload = job
        log(f"📥 Received job: {repr(payload)}")

        try:
            data = json.loads(payload)
        except Exception as e:
            log(f"⚠️ Invalid JSON in job queue: {repr(payload)}")
            continue

        model_id = data.get("id")
        scope = data.get("scope")
        description = data.get("description")

        if not model_id or not scope:
            log("⚠️ Missing model_id or scope, skipping job")
            continue

        log(f"🧠 Building AI model for '{scope}'...")

        # =========================================================
        # 🤖 Generate Model Spec via OpenAI (or fallback)
        # =========================================================
        try:
            if client:
                prompt = f'''
                You are an AI system architect. 
                Generate a structured model specification for an AI that focuses on:
                Scope: {scope}
                Description: {description}
                Include:
                - Model type
                - Inputs / outputs
                - Example prompt
                - Evaluation criteria
                - Suggested architecture (summary)
                '''
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.6,
                )
                content = response.choices[0].message.content
            else:
                content = f"""
                MODEL: {scope}
                TYPE: Transformer
                INPUTS: Text
                OUTPUTS: Generated text
                EXAMPLE PROMPT: 'Build a {scope} assistant that can handle {description}'
                NOTES: Generated in simulation mode.
                """

            # =========================================================
            # 📦 Store result in MinIO
            # =========================================================
            result = {
                "model_id": model_id,
                "scope": scope,
                "description": description,
                "status": "built",
                "generated_at": time.time(),
                "output": content.strip(),
            }

            raw = json.dumps(result, indent=2).encode("utf-8")
            minio_client.put_object(
                bucket, f"{model_id}.json",
                io.BytesIO(raw), length=len(raw),
                content_type="application/json"
            )
            log(f"✅ Model {model_id} saved to MinIO")

            # =========================================================
            # 🔔 Notify orchestrator
            # =========================================================
            try:
                requests.post(
                    "http://orchestrator:8000/notify",
                    json={"model_id": model_id, "status": "ready"},
                    timeout=5
                )
                log(f"📡 Notified orchestrator for {model_id}")
            except Exception as e:
                log(f"⚠️ Could not notify orchestrator: {e}")

        except Exception as e:
            log(f"❌ Error building model: {traceback.format_exc()}")

    except Exception as e:
        log("❌ Worker loop error:\n" + traceback.format_exc())
        time.sleep(3)
