
import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load extracted PDF information
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHUNKS_FILE = os.path.join(BASE_DIR, "pdf_chunks.json")

with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

if not chunks:
    raise ValueError("No PDF text found. Check pdf_chunks.json")

# Prepare document text
documents = [item["text"] for item in chunks]

# Create search model
vectorizer = TfidfVectorizer(
    analyzer="char",
    ngram_range=(2, 5)
)

document_vectors = vectorizer.fit_transform(documents)


def search_pdf(question):

    question_vector = vectorizer.transform([question])

    scores = cosine_similarity(
        question_vector,
        document_vectors
    )[0]

    best_index = scores.argmax()

    result = chunks[best_index]

    return {
        "text": result["text"],
        "filename": result["filename"],
        "page": result["page"],
        "score": round(float(scores[best_index]), 3)
    }


# Test the search system
if __name__ == "__main__":

    question = input("Ask a question about the college PDF: ")

    result = search_pdf(question)

    print("\nRelevant information:")
    print(result["text"])

    print("\nSource:", result["filename"])
    print("Page:", result["page"])
    print("Match score:", result["score"])
