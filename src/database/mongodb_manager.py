
from pymongo import MongoClient
from gridfs import GridFS
import os
from datetime import datetime
from typing import Optional, Dict, Any, List

class MongoDBManager:
    def __init__(self, connection_string: str = "mongodb://localhost:27017/", database_name: str = "talentmatch_nlp"):
        self.client = MongoClient(connection_string)
        self.db = self.client[database_name]
        self.fs = GridFS(self.db)
        
        # Collections
        self.resumes_collection = self.db.resumes
        self.job_descriptions_collection = self.db.job_descriptions
        self.matches_collection = self.db.matches
        self.users_collection = self.db.users

    def store_resume(self, resume_data: Dict[str, Any], file_content: bytes = None, filename: str = None) -> str:
        """Store resume data and optionally the file content."""
        resume_doc = {
            "name": resume_data.get("name"),
            "contact_info": resume_data.get("contact_info"),
            "education": resume_data.get("education"),
            "experience": resume_data.get("experience"),
            "skills": resume_data.get("skills"),
            "full_text": resume_data.get("full_text"),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Store file content in GridFS if provided
        if file_content and filename:
            file_id = self.fs.put(file_content, filename=filename)
            resume_doc["file_id"] = file_id
        
        result = self.resumes_collection.insert_one(resume_doc)
        return str(result.inserted_id)

    def get_resume(self, resume_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve resume data by ID."""
        from bson import ObjectId
        try:
            resume = self.resumes_collection.find_one({"_id": ObjectId(resume_id)})
            if resume:
                resume["_id"] = str(resume["_id"])
            return resume
        except Exception:
            return None

    def get_resume_file(self, file_id: str) -> Optional[bytes]:
        """Retrieve resume file content from GridFS."""
        from bson import ObjectId
        try:
            file_data = self.fs.get(ObjectId(file_id))
            return file_data.read()
        except Exception:
            return None

    def store_job_description(self, job_data: Dict[str, Any]) -> str:
        """Store job description data."""
        job_doc = {
            "title": job_data.get("title"),
            "description": job_data.get("description"),
            "requirements": job_data.get("requirements"),
            "company": job_data.get("company"),
            "location": job_data.get("location"),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        result = self.job_descriptions_collection.insert_one(job_doc)
        return str(result.inserted_id)

    def get_job_description(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve job description by ID."""
        from bson import ObjectId
        try:
            job = self.job_descriptions_collection.find_one({"_id": ObjectId(job_id)})
            if job:
                job["_id"] = str(job["_id"])
            return job
        except Exception:
            return None

    def store_match_result(self, job_id: str, resume_id: str, similarity_score: float, explanation: str) -> str:
        """Store matching result."""
        match_doc = {
            "job_id": job_id,
            "resume_id": resume_id,
            "similarity_score": similarity_score,
            "explanation": explanation,
            "created_at": datetime.utcnow()
        }
        
        result = self.matches_collection.insert_one(match_doc)
        return str(result.inserted_id)

    def get_matches_for_job(self, job_id: str) -> List[Dict[str, Any]]:
        """Get all matches for a specific job."""
        matches = list(self.matches_collection.find({"job_id": job_id}).sort("similarity_score", -1))
        for match in matches:
            match["_id"] = str(match["_id"])
        return matches

    def get_all_resumes(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all resumes with optional limit."""
        resumes = list(self.resumes_collection.find().limit(limit))
        for resume in resumes:
            resume["_id"] = str(resume["_id"])
        return resumes

    def get_all_job_descriptions(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all job descriptions with optional limit."""
        jobs = list(self.job_descriptions_collection.find().limit(limit))
        for job in jobs:
            job["_id"] = str(job["_id"])
        return jobs

    def update_resume(self, resume_id: str, update_data: Dict[str, Any]) -> bool:
        """Update resume data."""
        from bson import ObjectId
        try:
            update_data["updated_at"] = datetime.utcnow()
            result = self.resumes_collection.update_one(
                {"_id": ObjectId(resume_id)}, 
                {"$set": update_data}
            )
            return result.modified_count > 0
        except Exception:
            return False

    def delete_resume(self, resume_id: str) -> bool:
        """Delete resume and associated file."""
        from bson import ObjectId
        try:
            resume = self.get_resume(resume_id)
            if resume and "file_id" in resume:
                self.fs.delete(ObjectId(resume["file_id"]))
            
            result = self.resumes_collection.delete_one({"_id": ObjectId(resume_id)})
            return result.deleted_count > 0
        except Exception:
            return False

    def close_connection(self):
        """Close MongoDB connection."""
        self.client.close()

