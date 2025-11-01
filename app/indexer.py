# indexer.py
# Membuat indeks TF-IDF untuk dokumen artikel motivasi

import os
import pandas as pd
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer

# ==============================
# Path File
# ==============================
INPUT_FILE = "dataset/processed/tokenized_motivasi.csv"
OUTPUT_DIR = "index"
TFIDF_MATRIX_FILE = os.path.join(OUTPUT_DIR, "tfidf_matrix.pkl")
VECTORIZER_FILE = os.path.join(OUTPUT_DIR, "vectorizer.pkl")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==============================
# Baca dataset hasil tokenisasi
# ==============================
print(f"📖 Membaca file: {INPUT_FILE}")
df = pd.read_csv(INPUT_FILE)
df.fillna("", inplace=True)

# Gabungkan judul + konten untuk diindeks
df["combined"] = df["Judul_Cleaned"].astype(str) + " " + df["Content_Cleaned"].astype(str)

# ==============================
# Bangun model TF-IDF
# ==============================
print("⚙️ Membuat index TF-IDF...")
vectorizer = TfidfVectorizer()
tfidf_matrix = vectorizer.fit_transform(df["combined"])

# Simpan hasil model dan matriks
with open(TFIDF_MATRIX_FILE, "wb") as f:
    pickle.dump(tfidf_matrix, f)

with open(VECTORIZER_FILE, "wb") as f:
    pickle.dump(vectorizer, f)

print("✅ TF-IDF indexing selesai!")
print(f"💾 Model disimpan di: {OUTPUT_DIR}/")
