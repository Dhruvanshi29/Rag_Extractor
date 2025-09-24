# main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# --- Import both routers ---
from api.rag_router import router as rag_router
from api.ingestion_router import router as ingestion_router

app = FastAPI(title="RAG System API")

# --- CORS Middleware ---
origins = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ----------------------

# --- Include both routers ---
app.include_router(rag_router, prefix="/api", tags=["RAG"])
app.include_router(ingestion_router, prefix="/api", tags=["Ingestion"])

@app.get("/")
def read_root():
    return {"message": "RAG Backend is running!"}