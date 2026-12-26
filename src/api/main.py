
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
import tempfile
import sys

# Add the project root to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.cv_parser.parser import CVParser
from src.matching_engine.matcher import TalentMatcher
from src.nlp_processor.summarizer import Summarizer

app = FastAPI(title="TalentMatch NLP API", version="1.0.0")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
cv_parser = CVParser()
talent_matcher = TalentMatcher()
summarizer = Summarizer()

# Pydantic models for request/response
class JobDescription(BaseModel):
    title: str
    description: str
    requirements: Optional[str] = None

class MatchingRequest(BaseModel):
    job_description: str
    k: Optional[int] = 5

class SummarizeRequest(BaseModel):
    text: str

class MatchingResult(BaseModel):
    resume_id: int
    name: Optional[str]
    similarity_percentage: float
    explanation: str

class CVParseResult(BaseModel):
    name: Optional[str]
    contact_info: dict
    education: List[str]
    experience: List[str]
    skills: List[str]
    summary: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "TalentMatch NLP API is running"}

@app.post("/parse-cv", response_model=CVParseResult)
async def parse_cv(file: UploadFile = File(...)):
    """Parse a CV file (PDF, DOCX, or TXT) and extract structured information."""
    try:
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        # Parse the CV
        parsed_data = cv_parser.parse_cv(temp_file_path)
        
        # Generate summary
        summary = summarizer.summarize_text(parsed_data["full_text"])
        
        # Clean up temporary file
        os.unlink(temp_file_path)
        
        return CVParseResult(
            name=parsed_data["name"],
            contact_info=parsed_data["contact_info"],
            education=parsed_data["education"],
            experience=parsed_data["experience"],
            skills=parsed_data["skills"],
            summary=summary
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing CV: {str(e)}")

@app.post("/add-resume")
async def add_resume(file: UploadFile = File(...)):
    """Add a resume to the FAISS index for matching."""
    try:
        # Create a temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        # Parse the CV
        parsed_data = cv_parser.parse_cv(temp_file_path)
        
        # Add to FAISS index
        talent_matcher.add_resumes_to_index([parsed_data])
        
        # Clean up temporary file
        os.unlink(temp_file_path)
        
        return {"message": "Resume added successfully", "resume_id": parsed_data.get("id")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error adding resume: {str(e)}")

@app.post("/find-matches", response_model=List[MatchingResult])
async def find_matches(request: MatchingRequest):
    """Find matching candidates for a job description."""
    try:
        matching_candidates = talent_matcher.find_matching_candidates(
            request.job_description, 
            k=request.k
        )
        
        return [
            MatchingResult(
                resume_id=candidate["resume_id"],
                name=candidate["name"],
                similarity_percentage=candidate["similarity_percentage"],
                explanation=candidate["explanation"]
            )
            for candidate in matching_candidates
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error finding matches: {str(e)}")

@app.post("/summarize-text")
async def summarize_text(request: SummarizeRequest):
    """Summarize a given text."""
    try:
        summary = summarizer.summarize_text(request.text)
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error summarizing text: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "TalentMatch NLP API is operational"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

