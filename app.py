"""FastAPI application. Run: uvicorn app:app --reload."""
import os
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from engine import KnowledgeBase, query
from agents import Workflow
app=FastAPI(title="Enterprise Multi-Agent Knowledge Platform",version="1.0.0")
kb=KnowledgeBase(os.environ.get("KNOWLEDGE_DB","knowledge.sqlite3"))
class Document(BaseModel):
    name:str=Field(min_length=1,max_length=200)
    text:str=Field(min_length=1,max_length=500000)
class Question(BaseModel):
    question:str=Field(min_length=2,max_length=1000)
    limit:int=Field(default=5,ge=1,le=20)
@app.get("/health")
def health(): return {"status":"ok","llm_configured":bool(os.environ.get("OPENAI_API_KEY"))}
@app.get("/documents")
def documents(): return kb.documents()
@app.post("/documents")
def ingest(doc:Document):
    try: return {"name":doc.name,"chunks":kb.ingest(doc.name,doc.text)}
    except ValueError as e: raise HTTPException(400,str(e))
@app.delete("/documents/{name}")
def delete(name:str): return {"deleted_chunks":kb.delete(name)}
@app.post("/ask")
def ask(q:Question):
    try: return Workflow(kb).run(q.question)
    except (OSError,ValueError,KeyError) as e: raise HTTPException(502,"Answer generation failed; check model configuration or retry") from e

@app.post("/documents/pdf")
async def ingest_pdf(request:Request, name:str):
    from io import BytesIO
    from pypdf import PdfReader
    raw=await request.body()
    if not raw or len(raw)>10_000_000: raise HTTPException(413,"PDF size must be 1 byte to 10 MB")
    try:
        reader=PdfReader(BytesIO(raw))
        if len(reader.pages)>200: raise ValueError("PDF exceeds 200 pages")
        text="\n".join((page.extract_text() or "") for page in reader.pages)
        if not text.strip(): raise ValueError("No extractable text; OCR is not included")
        return {"name":name,"chunks":kb.ingest(name,text)}
    except Exception as e: raise HTTPException(400,"Unable to extract PDF text; use a text-based PDF") from e
