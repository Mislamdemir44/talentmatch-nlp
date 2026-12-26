import pandas as pd
from talentmatch_nlp.src.nlp_processor.embeddings import EmbeddingsGenerator
from talentmatch_nlp.src.nlp_processor.summarizer import Summarizer

# Initialize EmbeddingsGenerator
embeddings_generator = EmbeddingsGenerator()

# Initialize Summarizer
summarizer = Summarizer()

# Load a sample job description
job_df = pd.read_csv("talentmatch_nlp/data/job_descriptions/job-data.csv")
sample_job_description = job_df["Job Description"].iloc[0]

# Generate embeddings for the sample job description
job_embeddings = embeddings_generator.generate_embeddings([sample_job_description])
print("--- Job Description Embeddings ---")
print(job_embeddings.shape)

# Summarize the sample job description
job_summary = summarizer.summarize_text(sample_job_description)
print("\n--- Job Description Summary ---")
print(job_summary)

# Load a sample resume text (from the previous phase)
resume_df = pd.read_csv("talentmatch_nlp/data/resumes/resume-data.csv")
sample_resume_text = resume_df["text"].iloc[0]

# Generate embeddings for the sample resume
resume_embeddings = embeddings_generator.generate_embeddings([sample_resume_text])
print("\n--- Resume Embeddings ---")
print(resume_embeddings.shape)

# Summarize the sample resume
resume_summary = summarizer.summarize_text(sample_resume_text)
print("\n--- Resume Summary ---")
print(resume_summary)


