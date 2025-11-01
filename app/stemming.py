# stemming.py
# Melakukan stemming pada teks artikel motivasi menggunakan Sastrawi

import pandas as pd
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
import csv
import time
import os

# ==============================
# Path file input dan output
# ==============================
INPUT_FILE = "dataset/processed/preprocessed_motivasi.csv"
OUTPUT_FILE = "dataset/processed/stemmed_motivasi.csv"

# ==============================
# Baca dataset hasil preprocessing
# ==============================
try:
    data = pd.read_csv(INPUT_FILE, quoting=csv.QUOTE_ALL, encoding="utf-8")
    print(f"✅ Berhasil membaca file: {INPUT_FILE}")
except FileNotFoundError:
    print(f"❌ File tidak ditemukan: {INPUT_FILE}")
    exit()

# ==============================
# Siapkan stemmer
# ==============================
factory = StemmerFactory()
stemmer = factory.create_stemmer()

# ==============================
# Fungsi stemming
# ==============================
def apply_stemming(column_data):
    return column_data.apply(lambda x: stemmer.stem(x) if isinstance(x, str) else x)

# ==============================
# Proses stemming
# ==============================
start_time = time.time()

data["Judul_Cleaned"] = apply_stemming(data["Judul_Cleaned"].astype(str))
print("🧠 Stemming kolom Judul selesai.")

data["Content_Cleaned"] = apply_stemming(data["Content_Cleaned"].astype(str))
print("🧠 Stemming kolom Content selesai.")

# ==============================
# Simpan hasil
# ==============================
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
data.to_csv(OUTPUT_FILE, index=False, quoting=csv.QUOTE_ALL, encoding="utf-8")

elapsed = time.time() - start_time
print(f"✨ Stemming selesai dalam {elapsed:.2f} detik.")
print(f"💾 File hasil disimpan di: {OUTPUT_FILE}")
