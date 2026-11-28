from fastapi import FastAPI

from api.settings import get_settings

# Fail fast: refuse to start without valid secrets.
get_settings()

app = FastAPI(title="ClausePulse API")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
