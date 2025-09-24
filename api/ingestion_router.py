# api/ingestion_router.py

import os
import shutil
import traceback
import time
from typing import List

from fastapi import APIRouter, File, HTTPException, UploadFile
from services.chunking_service import chunk_content
from services.document_parser import parse_document
from services.embedding_service import embedding_service
from services.vector_db_service import vector_db_service

router = APIRouter()

UPLOAD_DIRECTORY = "./uploaded_files"
MAX_FILES = 100
ALLOWED_EXTENSIONS = {".pdf", ".docx"}

os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)

@router.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    if len(files) > MAX_FILES:
        raise HTTPException(
            status_code=400, detail=f"Cannot upload more than {MAX_FILES} files at a time."
        )

    processed_files_info = []
    
    for file in files:
        try:
            start_time = time.time()
            print(f"\n--- Starting processing for {file.filename} ---")

            print("Step 1/5: Validating and saving file...")
            _, ext = os.path.splitext(file.filename)
            if ext.lower() not in ALLOWED_EXTENSIONS:
                print(f"Skipping invalid file type: {file.filename}")
                continue
            
            file_path = os.path.join(UPLOAD_DIRECTORY, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            print("Step 1 Complete.")

            print("Step 2/5: Parsing document (this may take a moment for OCR)...")
            parsed_blocks = parse_document(file_path)
            if not parsed_blocks:
                print(f"Warning: Could not parse any content from {file.filename}.")
                continue
            print(f"Step 2 Complete. Found {len(parsed_blocks)} content blocks.")

            print("Step 3/5: Chunking content...")
            chunks = chunk_content(parsed_blocks)
            print(f"Step 3 Complete. Created {len(chunks)} chunks.")

            print("Step 4/5: Generating embeddings (this is the slowest step)...")
            embeddings = embedding_service.embed_chunks(chunks)
            print("Step 4 Complete.")

            print("Step 5/5: Storing in vector database...")
            vector_db_service.add_documents(chunks, embeddings, file.filename)
            print("Step 5 Complete.")
            
            end_time = time.time()
            processed_files_info.append({
                "filename": file.filename,
                "chunk_count": len(chunks),
                "stored_in_db": True,
                "processing_time": round(end_time - start_time, 2)
            })
            print(f"--- Finished processing {file.filename} in {round(end_time - start_time, 2)} seconds ---")

        except Exception as e:
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"An error occurred while processing {file.filename}: {e}")
        
        finally:
            file.file.close()

    if not processed_files_info:
        raise HTTPException(status_code=400, detail="No valid files were successfully processed.")

    return {
        "message": f"Successfully processed and stored {len(processed_files_info)} file(s).",
        "files": processed_files_info
    }