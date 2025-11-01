# preprocessing.py
# Tahap preprocessing teks artikel motivasi

import os
import re
import csv
import pandas as pd

# ==============================
# 1️⃣ Baca file hasil scraping
# ==============================
RAW_PATH = "dataset/raw/scraped_motivasi.csv"
OUTPUT_DIR = "dataset/processed"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "preprocessed_motivasi.csv")
STOPWORD_FILE = "dataset/raw/stopword.txt"  # tempatkan stopword di sini

os.makedirs(OUTPUT_DIR, exist_ok=True)

try:
    data = pd.read_csv(RAW_PATH, quoting=csv.QUOTE_ALL, encoding="utf-8")
    print(f"✅ Berhasil membaca file: {RAW_PATH}")
except FileNotFoundError:
    print(f"❌ File tidak ditemukan: {RAW_PATH}")
    exit()

# ==============================
# 2️⃣ Fungsi cleaning dasar
# ==============================
def clean_text(text):
    if isinstance(text, str):
        text = re.sub(r"http\S+", "", text)  # hapus URL
        text = re.sub(r"[^\w\s]", " ", text)  # hapus tanda baca
        text = re.sub(r"\d+", "", text)  # hapus angka
        text = re.sub(r"\s+", " ", text).strip()  # hapus spasi berlebih
        return text
    return ""

data["Judul_Cleaned"] = data["Judul"].apply(clean_text)
data["Content_Cleaned"] = data["Content"].apply(clean_text)
print("🧹 Tahap 1: Menghapus tanda baca, angka, dan spasi berlebih selesai.")

# ==============================
# 3️⃣ Hapus stopwords
# ==============================
try:
    with open(STOPWORD_FILE, "r", encoding="utf-8") as f:
        stopwords = set(f.read().splitlines())
    print(f"✅ Stopword berhasil dimuat ({len(stopwords)} kata).")
except FileNotFoundError:
    print(f"⚠️ File stopword tidak ditemukan: {STOPWORD_FILE}")
    stopwords = set()

def remove_stopwords(text):
    if isinstance(text, str):
        words = text.split()
        filtered = [word for word in words if word.lower() not in stopwords]
        return " ".join(filtered)
    return ""

data["Judul_Cleaned"] = data["Judul_Cleaned"].apply(remove_stopwords)
data["Content_Cleaned"] = data["Content_Cleaned"].apply(remove_stopwords)
print("🚫 Tahap 2: Stopword removal selesai.")

# ==============================
# 4️⃣ Case folding (huruf kecil semua)
# ==============================
data["Judul_Cleaned"] = data["Judul_Cleaned"].str.lower()
data["Content_Cleaned"] = data["Content_Cleaned"].str.lower()
print("🔠 Tahap 3: Case folding selesai.")

# ==============================
# 5️⃣ Simpan hasil
# ==============================
data.to_csv(OUTPUT_PATH, index=False, quoting=csv.QUOTE_ALL, encoding="utf-8")
print(f"💾 File hasil preprocessing disimpan di: {OUTPUT_PATH}")
print("✨ Preprocessing selesai tanpa error!")
