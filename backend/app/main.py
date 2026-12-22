import importlib
import pkgutil

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import modules
from app.config import settings
from app.db import database_ok
from app.errors import register_error_handlers

VERSION = "0.1.0"

app = FastAPI(title="KindCircle API", version=VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)
register_error_handlers(app)

# Every `router` in any file under app/modules/ is served, so a new file needs no edit here.
_seen: set[int] = set()
for info in pkgutil.walk_packages(modules.__path__, "app.modules."):
    router = getattr(importlib.import_module(info.name), "router", None)
    if isinstance(router, APIRouter) and id(router) not in _seen:
        _seen.add(id(router))
        app.include_router(router, prefix="/api/v1")


@app.get("/health", tags=["system"])
def get_health():
    return {"status": "ok", "db": "ok" if database_ok() else "down", "version": VERSION}
