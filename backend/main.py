from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pypdf
import docx
import io

from utils.chunking import chunk_text
from utils.embeddings import store_chunks_in_faiss, search_similar_chunks
from utils.rag_pipeline import generate_answer

app = FastAPI(title="Context-Aware FAQ System")

# Setup CORS to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AskRequest(BaseModel):
    question: str

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(('.pdf', '.txt', '.docx')):
        raise HTTPException(status_code=400, detail="Only PDF, TXT, and DOCX files are supported.")
        
    try:
        content = await file.read()
        text = ""
        
        if file.filename.endswith('.pdf'):
            # Extract text from PDF
            pdf_reader = pypdf.PdfReader(io.BytesIO(content))
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        elif file.filename.endswith('.docx'):
            # Extract text from DOCX
            doc = docx.Document(io.BytesIO(content))
            for para in doc.paragraphs:
                text += para.text + "\n"
        else:
            # Extract text from TXT
            text = content.decode('utf-8')
            
        if not text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text from the file or file is empty.")
            
        # 1. Chunking
        # Using 250 words per chunk with 50 words overlap
        chunks = chunk_text(text, chunk_size_words=250, overlap_words=50)
        
        # 2. Generate embeddings and store in Vector DB (FAISS)
        store_chunks_in_faiss(chunks)
        
        return {
            "message": "Document uploaded and processed successfully",
            "filename": file.filename,
            "chunks_processed": len(chunks)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.post("/ask")
async def ask_question(request: AskRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
        
    # 1. Retrieve top relevant chunks from FAISS
    relevant_chunks = search_similar_chunks(question, top_k=5)
    
    if not relevant_chunks:
        return {
            "answer": "Please upload a document first or no relevant context found.",
            "source_chunks": []
        }
        
    # 2. Generate answer using LLM
    result = generate_answer(question, relevant_chunks)
    
    return {
        "answer": result["answer"],
        "source_chunks": relevant_chunks,
        "api_failed": result.get("api_failed", False)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
