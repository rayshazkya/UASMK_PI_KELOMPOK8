# app/app.py
# ==========================================================
# Mesin Pencari Artikel Motivasi (Cosine & Jaccard Similarity)
# ==========================================================

from flask import Flask, render_template, request
import pandas as pd
import re
import ast
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

app = Flask(__name__)

# ==========================
# 1️⃣ Load Dataset & Resources
# ==========================
print("📖 Memuat dataset dan resource...")

df = pd.read_csv("dataset/processed/preprocessed_motivasi.csv")
df.fillna("", inplace=True)

# Gabungkan kolom judul dan konten
df["combined"] = df["Judul_Cleaned"].astype(str) + " " + df["Content_Cleaned"].astype(str)

# Load stopword list
with open("dataset/raw/stopword.txt", "r", encoding="utf-8") as file:
    stopwords = set(file.read().splitlines())

# Inisialisasi stemmer
factory = StemmerFactory()
stemmer = factory.create_stemmer()


# ==========================
# 2️⃣ Preprocessing & Stemming
# ==========================
def preprocess_text(text):
    """Membersihkan teks: lowercase, hapus angka, tanda baca, dan stopword"""
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\d+", " ", text)
    tokens = text.split()
    tokens = [t for t in tokens if t not in stopwords]
    return " ".join(tokens)


def stem_query(query):
    """Stemming query pakai Sastrawi"""
    return stemmer.stem(query)


# ==========================
# 3️⃣ COSINE SIMILARITY
# ==========================
def search_cosine(query, top_n=10):
    query = preprocess_text(query)
    query = stem_query(query)

    vectorizer = TfidfVectorizer()
    vectors = vectorizer.fit_transform([query] + df["combined"].tolist())
    cosine_sim = cosine_similarity(vectors[0:1], vectors[1:]).flatten()

    results = []
    for i, score in enumerate(cosine_sim):
        if score > 0:
            results.append({
                "title": df.loc[i, "Judul"],
                "link": df.loc[i, "Link"],
                "date": df.loc[i, "Tanggal"],
                "content": df.loc[i, "Content"][:200] + "...",
                "image": df.loc[i, "Image URL"] if "Image URL" in df.columns else "",
                "score": round(score, 4)
            })

    return sorted(results, key=lambda x: x["score"], reverse=True)[:top_n]


# ==========================
# 4️⃣ JACCARD SIMILARITY
# ==========================
def search_jaccard(query, top_n=10):
    processed_query = preprocess_text(query)
    query_tokens = set(processed_query.split())

    results = []
    for i, row in df.iterrows():
        doc = row["combined"]

        # Tangani data yang tersimpan sebagai list string
        if isinstance(doc, str) and doc.startswith("[") and doc.endswith("]"):
            try:
                tokens = ast.literal_eval(doc)
                doc_tokens = set(tokens)
            except:
                doc_tokens = set(preprocess_text(doc).split())
        else:
            doc_tokens = set(preprocess_text(doc).split())

        intersection = len(query_tokens & doc_tokens)
        union = len(query_tokens | doc_tokens)
        jaccard_score = intersection / union if union != 0 else 0

        if jaccard_score > 0:
            results.append({
                "title": row["Judul"],
                "link": row["Link"],
                "date": row["Tanggal"],
                "content": row["Content"][:200] + "...",
                "image": row["Image URL"] if "Image URL" in row else "",
                "score": round(jaccard_score, 4)
            })

    return sorted(results, key=lambda x: x["score"], reverse=True)[:top_n]


# ==========================
# 5️⃣ ROUTES FLASK
# ==========================
@app.route('/')
def home():
    """Menampilkan artikel terbaru"""
    latest_articles = df.sort_values(by="Tanggal", ascending=False).head(5)
    articles_dict = latest_articles.to_dict(orient="records")
    return render_template("index.html", latest_articles=articles_dict)


@app.route('/search', methods=['GET', 'POST'])
def search():
    """Menampilkan hasil pencarian"""
    query = request.form.get("query", "")
    algorithm = request.form.get("algorithm", "cosine")

    if not query:
        return render_template("results.html", query="", results=[], algorithm=algorithm)

    if algorithm == "cosine":
        results = search_cosine(query, top_n=20)
    else:
        results = search_jaccard(query, top_n=20)

    return render_template("results.html", query=query, results=results, algorithm=algorithm)


# ==========================
# 6️⃣ JALANKAN APP
# ==========================
if __name__ == "__main__":
    print("🚀 Aplikasi mesin pencari berjalan di http://127.0.0.1:5000")
    app.run(debug=True)
