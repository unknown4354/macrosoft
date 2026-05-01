# Multi-Modal Graph RAG System

A production-style Multi-Modal Retrieval Augmented Generation (RAG) system with Knowledge Graph capabilities. Built for the Deep Learning & Computer Vision course (23CI62) at Ramaiah Institute of Technology, Bangalore.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Frontend (React)                  │
│  ┌──────────┐  ┌──────────┐  ┌───────────────────┐  │
│  │  Ingest  │  │  Query   │  │ Knowledge Graph   │  │
│  │  Upload  │  │Interface │  │   Visualizer      │  │
│  └──────────┘  └──────────┘  └───────────────────┘  │
└─────────────────────┬───────────────────────────────┘
                      │ REST API
┌─────────────────────┴───────────────────────────────┐
│                  Backend (FastAPI)                    │
│                                                      │
│  ┌────────────┐  ┌────────────┐  ┌──────────────┐   │
│  │ Ingestion  │  │ Embedding  │  │   Retriever  │   │
│  │ Pipeline   │  │  Service   │  │  + Reranker  │   │
│  │ PDF/IMG/   │  │ SentTrans  │  │              │   │
│  │ Audio/Text │  │ CLIP       │  │              │   │
│  └──────┬─────┘  └──────┬─────┘  └──────┬───────┘   │
│         │               │               │           │
│  ┌──────┴───────────────┴───────────────┴────────┐  │
│  │              ChromaDB (Vector Store)           │  │
│  └───────────────────────────────────────────────┘  │
│  ┌───────────────────┐  ┌────────────────────────┐  │
│  │  Knowledge Graph  │  │   LLM Service          │  │
│  │  (NetworkX)       │  │   (OpenAI GPT-4o-mini) │  │
│  └───────────────────┘  └────────────────────────┘  │
└─────────────────────────────────────────────────────┘
```

## Supported Modalities

| Modality | Formats | Embedding Model |
|----------|---------|-----------------|
| Text | TXT, MD, CSV | all-MiniLM-L6-v2 |
| PDF | PDF | all-MiniLM-L6-v2 |
| Documents | DOCX | all-MiniLM-L6-v2 |
| Images | PNG, JPG, GIF, WebP | CLIP ViT-B/32 |
| Audio | WAV, MP3, FLAC, OGG | MFCC + Librosa |

## Quick Start

### Using Docker (Recommended)

```bash
# Clone the repository
git clone <repo-url>
cd Macrosoft

# Set up environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY (optional - works without it)

# Build and run
docker-compose up --build

# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/ingest/file` | Upload and ingest a file |
| POST | `/api/ingest/text` | Ingest raw text |
| POST | `/api/query/` | Query the knowledge base |
| GET | `/api/knowledge-graph` | Get knowledge graph data |
| GET | `/api/health` | System health check |

## RAG Pipeline

1. **Ingestion** - Documents are uploaded and processed based on modality
2. **Chunking** - Text is split into overlapping chunks (512 tokens, 50 overlap)
3. **Embedding** - Chunks are embedded using modality-specific models
4. **Storage** - Embeddings stored in ChromaDB collections per modality
5. **Knowledge Graph** - Entities extracted and relationships built (NetworkX)
6. **Query Processing** - User query embedded and matched across modalities
7. **Retrieval** - Top-K similar documents retrieved from vector store
8. **Reranking** - Results reranked using keyword overlap scoring
9. **KG Augmentation** - Knowledge graph provides additional context
10. **Generation** - LLM synthesizes answer from retrieved context

## Tech Stack

- **Frontend:** React 19, Vite, Axios, react-dropzone
- **Backend:** Python 3.11, FastAPI, Uvicorn
- **Vector DB:** ChromaDB
- **Embeddings:** Sentence-Transformers, CLIP, Librosa
- **Knowledge Graph:** NetworkX
- **LLM:** OpenAI GPT-4o-mini (with fallback mode)
- **Containerization:** Docker, Docker Compose

## Team

- Department of CSE (AI & ML), Ramaiah Institute of Technology, Bangalore
- Course: Deep Learning & Computer Vision (23CI62)
- Year: 2026
