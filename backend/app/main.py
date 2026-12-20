from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import database_ok
from app.errors import register_error_handlers
from app.modules import admin, auth, blood, campaigns, health, impact, messaging, social

VERSION = "0.1.0"

app = FastAPI(title="KindCircle API", version=VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)

for module in (auth, social, messaging, blood, impact, health, campaigns, admin):
    app.include_router(module.router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def get_health():
    return {"status": "ok", "db": "ok" if database_ok() else "down", "version": VERSION}
