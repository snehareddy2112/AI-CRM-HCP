import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.db import Base, engine
from app.api.routes import router as interactions_router
from app.api.chat import router as chat_router

app = FastAPI(
    title="AI CRM HCP API",
    version="1.0.0",
    description="Backend API for Healthcare Professional AI-First CRM Interaction Logging",
)

# Automatically create database tables
Base.metadata.create_all(bind=engine)

# Dynamic CORS setup for local & production deployments
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "AI CRM HCP Backend Running 🚀",
        "status": "online",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/db-test")
def db_test():
    try:
        with engine.connect():
            return {"database": "Connected Successfully ✅"}
    except Exception as e:
        return {"error": str(e)}


app.include_router(interactions_router)
app.include_router(chat_router)