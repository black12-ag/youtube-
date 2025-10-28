from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from common.config import settings
from common.db import Base, enhanced_engine, SessionLocal
from common.s3 import ensure_bucket
from .routers import jobs, videos

app = FastAPI(title="Video AI Pipeline API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=enhanced_engine)
    ensure_bucket()


app.include_router(jobs.router, prefix="/jobs", tags=["jobs"]) 
app.include_router(videos.router, prefix="/videos", tags=["videos"]) 
