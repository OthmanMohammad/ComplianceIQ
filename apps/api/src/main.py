"""
ComplianceIQ - Simple FastAPI Backend
Let's move fast and build things!
"""

import os
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Initialize FastAPI app
app = FastAPI(
    title="ComplianceIQ API",
    description="AI-powered compliance analysis platform",
    version="0.1.0",
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple config
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Simple models
class DocumentResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size: int
    upload_time: str

class AnalysisRequest(BaseModel):
    document_id: str
    frameworks: List[str] = ["GDPR"]

class AnalysisResponse(BaseModel):
    document_id: str
    frameworks: List[str]
    compliance_score: float
    gaps_found: List[str]
    recommendations: List[str]

# Routes
@app.get("/")
async def root():
    return {"message": "ComplianceIQ API", "version": "0.1.0", "docs": "/docs"}

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.post("/documents/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    # Validate file
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(400, f"File type {file_extension} not supported")
    
    # Read and validate size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(413, "File too large")
    
    # Save file
    timestamp = int(time.time())
    safe_filename = f"{timestamp}_{file.filename}"
    file_path = UPLOAD_DIR / safe_filename
    
    with open(file_path, "wb") as f:
        f.write(content)
    
    return DocumentResponse(
        id=str(timestamp),
        filename=file.filename,
        file_type=file_extension,
        file_size=len(content),
        upload_time=datetime.utcnow().isoformat()
    )

@app.get("/documents")
async def list_documents():
    documents = []
    for file_path in UPLOAD_DIR.glob("*"):
        if file_path.is_file():
            timestamp = file_path.name.split('_')[0]
            original_name = '_'.join(file_path.name.split('_')[1:])
            stat = file_path.stat()
            
            documents.append({
                "id": timestamp,
                "filename": original_name,
                "file_type": file_path.suffix,
                "file_size": stat.st_size,
                "upload_time": datetime.fromtimestamp(stat.st_mtime).isoformat()
            })
    
    return {"documents": documents, "total": len(documents)}

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_document(request: AnalysisRequest):
    # Check document exists
    matching_files = list(UPLOAD_DIR.glob(f"{request.document_id}_*"))
    if not matching_files:
        raise HTTPException(404, "Document not found")
    
    # Mock analysis (replace with real AI later)
    import asyncio
    await asyncio.sleep(1)  # Simulate processing
    
    return AnalysisResponse(
        document_id=request.document_id,
        frameworks=request.frameworks,
        compliance_score=75.5,
        gaps_found=[
            "Missing data subject rights section",
            "Unclear data retention policies",
            "No mention of lawful basis for processing"
        ],
        recommendations=[
            "Add comprehensive data subject rights section",
            "Define clear data retention periods",
            "Specify lawful basis for each type of data processing"
        ]
    )

@app.get("/frameworks")
async def list_frameworks():
    return {
        "frameworks": [
            {"id": "GDPR", "name": "General Data Protection Regulation", "status": "active"},
            {"id": "CCPA", "name": "California Consumer Privacy Act", "status": "coming_soon"},
            {"id": "HIPAA", "name": "Health Insurance Portability and Accountability Act", "status": "coming_soon"}
        ]
    }

# Run server
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)