import os
import pandas as pd
from src.cv_parser.parser import CVParser

# Initialize CVParser
cv_parser = CVParser()

# Load the resume dataset
resume_df = pd.read_csv("data/resumes/resume-data.csv")

# Take a sample resume (assuming 'Resume_str' column contains the resume text)
sample_resume_text = resume_df["text"].iloc[0]

# Save the sample resume to a temporary text file for parsing
temp_resume_path = "data/resumes/temp_resume.txt"
with open(temp_resume_path, 'w', encoding='utf-8') as f:
    f.write(sample_resume_text)

# Parse the sample resume
parsed_data = cv_parser.parse_cv(temp_resume_path)

# Print the extracted information
print("--- Parsed CV Data ---")
print(f"Name: {parsed_data['name']}")
print(f"Contact Info: {parsed_data['contact_info']}")
print(f"Education: {parsed_data['education']}")
print(f"Experience: {parsed_data['experience']}")
print(f"Skills: {parsed_data['skills']}")

# Clean up temporary file
os.remove(temp_resume_path)


