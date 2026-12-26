import pandas as pd
import os
import sys

# Add the project root to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.matching_engine.matcher import TalentMatcher
from src.cv_parser.parser import CVParser

# Initialize TalentMatcher
talent_matcher = TalentMatcher()

# Initialize CVParser
cv_parser = CVParser()

# Load resume data
resume_df = pd.read_csv(os.path.join("data", "resumes", "resume-data.csv"))

# Fill NaN values in 'text' column with empty strings
resume_df['text'] = resume_df['text'].fillna('')

# Prepare resume data for indexing
resumes_for_indexing = []
for index, row in resume_df.iterrows():
    # Assuming 'text' column contains the resume content
    resume_text = row["text"]
    
    # Create a temporary file for parsing
    temp_resume_path = os.path.join("data", "resumes", f"temp_resume_{index}.txt")
    with open(temp_resume_path, "w", encoding="utf-8") as f:
        f.write(resume_text)
    
    # Parse the resume to get structured data and skills
    parsed_cv = cv_parser.parse_cv(temp_resume_path)
    
    # Add a unique ID for each resume
    parsed_cv["id"] = index
    resumes_for_indexing.append(parsed_cv)
    
    # Clean up temporary file
    os.remove(temp_resume_path)

# Add resumes to the FAISS index
talent_matcher.add_resumes_to_index(resumes_for_indexing)
print(f"Added {len(resumes_for_indexing)} resumes to the FAISS index.")

# Load a sample job description
job_df = pd.read_csv(os.path.join("data", "job_descriptions", "job-data.csv"))
sample_job_description = job_df["Job Description"].iloc[0]

print(f"\nSearching for candidates matching job description:\n{sample_job_description[:200]}...")

# Find matching candidates
matching_candidates = talent_matcher.find_matching_candidates(sample_job_description, k=3)

print("\n--- Matching Candidates ---")
for candidate in matching_candidates:
    print(f'Resume ID: {candidate["resume_id"]}')
    print(f'Name: {candidate["name"]}')
    print(f'Similarity: {candidate["similarity_percentage"]:.2f}%')
    print(f'Explanation: {candidate["explanation"]}')
    print("---------------------------")


