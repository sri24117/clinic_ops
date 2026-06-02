from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .app.config import FRONTEND
from .app.database import init_db
from .app.routes.auth import router as auth_router
from .app.routes.api import router as api_router
from .app.routes.webhooks import router as webhook_router


init_db()

app = FastAPI(
    title="Jyutrix Clinic MVP",
    description="Demo-mode WhatsApp AI receptionist for general clinics.",
    version="0.2.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(api_router)
app.include_router(webhook_router)
app.mount("/static", StaticFiles(directory=FRONTEND), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND / "index.html")
