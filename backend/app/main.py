from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app.api import candidate, health, jobs
from app.db.database import Base, engine

# Import models so SQLAlchemy knows all tables before create_all.
from app import models  # noqa: F401

app = FastAPI(
    title="Career AI Agent",
    version="0.1.0",
    description="Local-first personal job matching assistant",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


app.include_router(health.router)
app.include_router(candidate.router)
app.include_router(jobs.router)


@app.get("/", include_in_schema=False)
def index():
    path = Path(__file__).parent / "static" / "index.html"
    return FileResponse(path)
