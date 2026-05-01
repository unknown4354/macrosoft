from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.ingestion import IngestionService
from app.models.schemas import IngestResponse

router = APIRouter(prefix="/api/ingest", tags=["Ingestion"])


@router.post("/file", response_model=IngestResponse)
async def ingest_file(file: UploadFile = File(...)):
    ingestion = IngestionService()
    content = await file.read()
    filename = file.filename or "unknown"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    try:
        if ext == "pdf":
            result = ingestion.ingest_pdf(content, filename)
        elif ext in ("docx", "doc"):
            result = ingestion.ingest_document(content, filename)
        elif ext in ("png", "jpg", "jpeg", "gif", "bmp", "webp"):
            result = ingestion.ingest_image(content, filename)
        elif ext in ("wav", "mp3", "flac", "ogg", "m4a"):
            result = ingestion.ingest_audio(content, filename)
        elif ext in ("txt", "md", "csv"):
            text = content.decode("utf-8", errors="ignore")
            result = ingestion.ingest_text(text, filename)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported file type: .{ext}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return IngestResponse(
        message=f"Successfully ingested {filename}",
        document_id=result["doc_id"],
        modality=result["modality"],
        chunks_created=result["chunks_created"],
    )


@router.post("/text", response_model=IngestResponse)
async def ingest_text(text: str = Form(...), source: str = Form(default="direct_input")):
    ingestion = IngestionService()
    result = ingestion.ingest_text(text, source)
    return IngestResponse(
        message=f"Successfully ingested text from {source}",
        document_id=result["doc_id"],
        modality=result["modality"],
        chunks_created=result["chunks_created"],
    )
