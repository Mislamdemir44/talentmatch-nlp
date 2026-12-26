import os
import sys

# Add the project root to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database.mongodb_manager import MongoDBManager

# Test MongoDB connection and basic operations
def test_mongodb():
    # Initialize MongoDB manager
    # Note: This assumes MongoDB is running locally. For Windows users, they would need to install and start MongoDB.
    try:
        db_manager = MongoDBManager()
        print("✓ MongoDB connection established")
        
        # Test storing a sample resume
        sample_resume = {
            "name": "John Doe",
            "contact_info": {"email": ["john.doe@example.com"], "phone": ["123-456-7890"]},
            "education": ["Bachelor's in Computer Science"],
            "experience": ["Software Developer at Tech Corp"],
            "skills": ["Python", "JavaScript", "SQL"],
            "full_text": "John Doe is a software developer with experience in Python and JavaScript..."
        }
        
        resume_id = db_manager.store_resume(sample_resume)
        print(f"✓ Sample resume stored with ID: {resume_id}")
        
        # Test retrieving the resume
        retrieved_resume = db_manager.get_resume(resume_id)
        if retrieved_resume:
            print(f"✓ Resume retrieved: {retrieved_resume['name']}")
        
        # Test storing a sample job description
        sample_job = {
            "title": "Senior Python Developer",
            "description": "We are looking for a senior Python developer with experience in web development...",
            "requirements": "5+ years of Python experience, knowledge of Django/Flask",
            "company": "Tech Solutions Inc",
            "location": "Remote"
        }
        
        job_id = db_manager.store_job_description(sample_job)
        print(f"✓ Sample job description stored with ID: {job_id}")
        
        # Test storing a match result
        match_id = db_manager.store_match_result(job_id, resume_id, 85.5, "Strong match: Python skills align well")
        print(f"✓ Match result stored with ID: {match_id}")
        
        # Test getting matches for the job
        matches = db_manager.get_matches_for_job(job_id)
        print(f"✓ Found {len(matches)} matches for the job")
        
        # Test getting all resumes
        all_resumes = db_manager.get_all_resumes(limit=10)
        print(f"✓ Retrieved {len(all_resumes)} resumes from database")
        
        # Close connection
        db_manager.close_connection()
        print("✓ MongoDB connection closed")
        
        return True
        
    except Exception as e:
        print(f"✗ MongoDB test failed: {str(e)}")
        print("Note: Make sure MongoDB is installed and running on your system.")
        print("For Windows users: Install MongoDB Community Server and start the service.")
        return False

if __name__ == "__main__":
    print("Testing MongoDB integration...")
    test_mongodb()

