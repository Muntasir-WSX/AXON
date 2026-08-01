import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CACHE_DIR = "db"
CACHE_FILE = os.path.join(CACHE_DIR, "student_reviews_cache.pkl")
CSV_FILE = "iiuc_data.csv"

def load_and_cache_data():
    if not os.path.exists(CSV_FILE):
        return None, None
    df = pd.read_csv(CSV_FILE)
    df['combined_text'] = df['title'].fillna('') + " " + df['content'].fillna('')
    documents = df['combined_text'].tolist()
    vectorizer = TfidfVectorizer()
    doc_vectors = vectorizer.fit_transform(documents)
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(CACHE_FILE, "wb") as f:
        pickle.dump((vectorizer, doc_vectors, df), f)
        
    return vectorizer, doc_vectors, df

def search_data(query, top_k=2):
    if not os.path.exists(CACHE_FILE):
        res = load_and_cache_data()
        if res[0] is None:
            return "No data found in CSV."
        vectorizer, doc_vectors, df = res
    else:
        with open(CACHE_FILE, "rb") as f:
            vectorizer, doc_vectors, df = f.load() if hasattr(f, 'load') else pickle.load(f)
    query_vector = vectorizer.transform([query])
    similarity = cosine_similarity(query_vector, doc_vectors).flatten()
    
   
    top_indices = similarity.argsort()[-top_k:][::-1]
    
    relevant_texts = []
    for idx in top_indices:
        if similarity[idx] > 0.05: 
            row = df.iloc[idx]
            relevant_texts.append(f"Title: {row['title']}\nContent: {row['content']}")
            
    if not relevant_texts:
        return "No relevant information found."
        
    return "\n---\n".join(relevant_texts)