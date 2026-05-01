from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routers import ingest, query, knowledge
from app.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-Modal Retrieval Augmented Generation with Knowledge Graph",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

app.include_router(ingest.router)
app.include_router(query.router)
app.include_router(knowledge.router)


@app.get("/")
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "ingest_file": "POST /api/ingest/file",
            "ingest_text": "POST /api/ingest/text",
            "query": "POST /api/query/",
            "knowledge_graph": "GET /api/knowledge-graph",
            "health": "GET /api/health",
        },
    }
