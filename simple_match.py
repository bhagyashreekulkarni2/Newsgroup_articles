import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load the Excel file
df = pd.read_excel("talk.politics.mideast_cleaned.xlsx", engine="openpyxl")

# Combine subject and body for semantic search
df['text'] = df['subject'].fillna('') + " " + df['body'].fillna('')

# Initialize TF-IDF vectorizer
vectorizer = TfidfVectorizer(stop_words='english')
tfidf_matrix = vectorizer.fit_transform(df['text'])

def answer_question(question, top_n=1):
    # Transform the question into TF-IDF vector
    question_vec = vectorizer.transform([question])
    # Compute cosine similarity
    similarities = cosine_similarity(question_vec, tfidf_matrix).flatten()
    # Get top matching index
    top_indices = similarities.argsort()[-top_n:][::-1]
    
    # Prepare answers
    answers = []
    for idx in top_indices:
        subject = df.iloc[idx]['subject']
        body = df.iloc[idx]['body']
        # Simple summarization: take first 2-3 sentences
        summary = '. '.join(body.split('. ')[:3]).strip()
        answers.append((subject, summary))
    
    return answers

# Example usage
question = "What happened in Khojaly?"
results = answer_question(question)

# Print the most relevant answer
for subject, summary in results:
    print(f"Subject: {subject}\nSummary: {summary}\n")
