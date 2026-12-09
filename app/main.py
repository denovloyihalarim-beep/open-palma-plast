"""Bitta servis: API + Mini App + Web admin panel + Telegram bot (polling)."""
import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import store
from .admin_api import router as admin_router
from .api import router as api_router
from .bot import run_polling
from .db import init_db
from .seed import seed

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("palma")

WEBAPP_DIR = Path(__file__).resolve().parent.parent / "webapp"
ADMIN_DIR = Path(__file__).resolve().parent.parent / "admin"
NO_CACHE = {"Cache-Control": "no-cache"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await seed()
    await store.load()
    bot_task = asyncio.create_task(run_polling())
    log.info("Open Palma Plast ishga tushdi")
    yield
    bot_task.cancel()


app = FastAPI(title="Open Palma Plast", lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.include_router(admin_router)
app.include_router(api_router)


@app.get("/health")
async def health():
    return {"ok": True}


@app.get("/")
async def index():
    return FileResponse(WEBAPP_DIR / "index.html", headers=NO_CACHE)


@app.get("/admin")
@app.get("/admin/")
async def admin_index():
    return FileResponse(ADMIN_DIR / "index.html", headers=NO_CACHE)


app.mount("/admin", StaticFiles(directory=ADMIN_DIR), name="admin")
app.mount("/", StaticFiles(directory=WEBAPP_DIR), name="webapp")
