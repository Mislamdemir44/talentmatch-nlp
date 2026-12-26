
from transformers import pipeline

class Summarizer:
    def __init__(self, model_name="sshleifer/distilbart-cnn-12-6"):
        self.summarizer = pipeline("summarization", model=model_name)

    def summarize_text(self, text, max_length=150, min_length=30):
        summary = self.summarizer(text, max_length=max_length, min_length=min_length, do_sample=False, truncation=True)
        return summary[0]["summary_text"]


