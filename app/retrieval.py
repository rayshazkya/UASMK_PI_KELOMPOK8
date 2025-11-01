# retrieval.py
# Melakukan pencarian artikel motivasi berdasarkan query pengguna

import re
import pickle
import pandas as pd
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from sklearn.metrics.pairwise import cosine_similarity

# ==============================
# Load data dan model
# ==============================
DATA_FILE = "dataset/processed/tokenized_motivasi.csv"
TFIDF_MATRIX_FILE = "index/tfidf_matrix.pkl"
VECTORIZER_FILE = "index/vectorizer.pkl"
STOPWORD_FILE = "dataset/raw/stopword.txt"

print("📖 Memuat dataset dan index...")
df = pd.read_csv(DATA_FILE)
df.fillna("", inplace=True)
df["combined"] = df["Judul_Cleaned"].astype(str) + " " + df["Content_Cleaned"].astype(str)

with open(TFIDF_MATRIX_FILE, "rb") as f:
    tfidf_matrix = pickle.load(f)

with open(VECTORIZER_FILE, "rb") as f:
    vectorizer = pickle.load(f)

with open(STOPWORD_FILE, "r", encoding="utf-8") as f:
    stopwords = set(f.read().splitlines())

# ==============================
# Setup Stemmer
# ==============================
factory = StemmerFactory()
stemmer = factory.create_stemmer()

# ==============================
# Fungsi Preprocessing Query
# ==============================
def preprocess_text(text):
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\d+", "", text)
    tokens = [t for t in text.split() if t not in stopwords]
    stemmed = " ".join([stemmer.stem(t) for t in tokens])
    return stemmed

# ==============================
# Cosine Similarity
# ==============================
def search_cosine(query, top_n=10):
    processed_query = preprocess_text(query)
    query_vec = vectorizer.transform([processed_query])
    cosine_sim = cosine_similarity(query_vec, tfidf_matrix).flatten()

    results = sorted(
        [
            {
                "title": df.loc[i, "Judul"],
                "link": df.loc[i, "Link"],
                "date": df.loc[i, "Tanggal"],
                "score": cosine_sim[i],
                "content": df.loc[i, "Content"][:200] + "...",
            }
            for i in range(len(df))
        ],
        key=lambda x: x["score"],
        reverse=True,
    )
    return [r for r in results if r["score"] > 0][:top_n]

# ==============================
# Jaccard Similarity (FIXED)
# ==============================
import ast  # untuk parsing list string

def search_jaccard(query, top_n=10):
    processed_query = preprocess_text(query)
    query_tokens = set(processed_query.split())
    results = []

    for i, row in df.iterrows():
        doc_data = row["combined"]

        # Jika token disimpan sebagai list string di CSV, ubah ke list Python
        if isinstance(doc_data, str) and doc_data.startswith("[") and doc_data.endswith("]"):
            try:
                tokens = ast.literal_eval(doc_data)  # ubah dari string list ke list Python
                doc_tokens = set(tokens)
            except:
                doc_tokens = set(doc_data.split())
        else:
            doc_tokens = set(doc_data.split())

        # Hitung Jaccard Similarity
        intersection = len(query_tokens & doc_tokens)
        union = len(query_tokens | doc_tokens)
        score = intersection / union if union != 0 else 0

        if score > 0:
            results.append({
                "title": row["Judul"],
                "link": row["Link"],
                "date": row["Tanggal"],
                "score": score,
                "content": row["Content"][:200] + "...",
            })

    return sorted(results, key=lambda x: x["score"], reverse=True)[:top_n]

# ==============================
# Demo di terminal
# ==============================
if __name__ == "__main__":
    query = input("Masukkan kata kunci pencarian: ")
    print("\n🔹 Hasil COSINE SIMILARITY:")
    for res in search_cosine(query):
        print(f"- {res['title']} ({res['score']:.4f})")

    print("\n🔹 Hasil JACCARD SIMILARITY:")
    for res in search_jaccard(query):
        print(f"- {res['title']} ({res['score']:.4f})")
