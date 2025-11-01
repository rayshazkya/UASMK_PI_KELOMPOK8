# tokenisasi.py
# Melakukan tokenisasi sederhana pada teks artikel motivasi

import pandas as pd
import csv
import os

# ==============================
# Path file input dan output
# ==============================
INPUT_FILE = "dataset/processed/stemmed_motivasi.csv"
OUTPUT_FILE = "dataset/processed/tokenized_motivasi.csv"

# ==============================
# Baca dataset hasil stemming
# ==============================
try:
    data = pd.read_csv(INPUT_FILE, quoting=csv.QUOTE_ALL, encoding="utf-8")
    print(f"✅ Berhasil membaca file: {INPUT_FILE}")
except FileNotFoundError:
    print(f"❌ File tidak ditemukan: {INPUT_FILE}")
    exit()

# ==============================
# Fungsi tokenisasi sederhana
# ==============================
def apply_tokenization(column_data):
    return column_data.apply(lambda x: x.split() if isinstance(x, str) else x)

# ==============================
# Proses tokenisasi
# ==============================
data["Judul_Cleaned"] = apply_tokenization(data["Judul_Cleaned"])
data["Content_Cleaned"] = apply_tokenization(data["Content_Cleaned"])

# ==============================
# Simpan hasil tokenisasi
# ==============================
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
data.to_csv(OUTPUT_FILE, index=False, quoting=csv.QUOTE_ALL, encoding="utf-8")

print(f"✨ Tokenisasi selesai dan hasilnya disimpan di: {OUTPUT_FILE}")
