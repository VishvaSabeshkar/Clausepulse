from fastapi import FastAPI

from api.settings import get_settings

get_settings()  # load settings on startup, fail fast if missing or weak

app = FastAPI(title="ClausePulse API")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
