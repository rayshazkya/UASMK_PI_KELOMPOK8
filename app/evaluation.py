# app/evaluation.py
# ==============================================
# Evaluasi Kinerja Algoritma IR (Cosine & Jaccard)
# ==============================================

import math
from statistics import mean

# ===============================
# Contoh struktur hasil pencarian
# ===============================
# Format hasil pencarian dari sistem kamu (manual diisi)
# misalnya kamu sudah tahu dokumen mana yang relevan untuk query tertentu

# Contoh data uji: Query dan indeks dokumen relevan
ground_truth = {
    "motivasi belajar": {1, 3, 5, 7},
    "percaya diri": {2, 4, 8},
    "kesehatan mental": {10, 11, 12},
    "semangat kerja": {6, 9, 13}
}

# Contoh hasil sistem (misalnya 10 teratas dari app.py)
# Isi dengan index dokumen hasil search_cosine / search_jaccard
cosine_results = {
    "motivasi belajar": [1, 3, 4, 6, 7, 9, 10, 11, 12, 13],
    "percaya diri": [2, 5, 7, 8, 9, 10],
    "kesehatan mental": [10, 11, 12, 13, 15, 17],
    "semangat kerja": [5, 6, 7, 8, 9, 13]
}

jaccard_results = {
    "motivasi belajar": [1, 2, 3, 7, 8, 9],
    "percaya diri": [2, 3, 8, 10, 12],
    "kesehatan mental": [10, 12, 13, 15],
    "semangat kerja": [5, 6, 7, 9, 11, 13]
}


# ===============================
# Fungsi Evaluasi
# ===============================
def precision(retrieved, relevant):
    retrieved_set = set(retrieved)
    if len(retrieved_set) == 0:
        return 0.0
    return len(retrieved_set & relevant) / len(retrieved_set)


def recall(retrieved, relevant):
    if len(relevant) == 0:
        return 0.0
    return len(set(retrieved) & relevant) / len(relevant)


def f1_score(prec, rec):
    if prec + rec == 0:
        return 0.0
    return 2 * (prec * rec) / (prec + rec)


def average_precision(retrieved, relevant):
    """Menghitung Average Precision (AP) untuk 1 query"""
    hits = 0
    sum_prec = 0
    for i, doc in enumerate(retrieved, start=1):
        if doc in relevant:
            hits += 1
            sum_prec += hits / i
    if hits == 0:
        return 0.0
    return sum_prec / len(relevant)


def evaluate_system(results, ground_truth):
    """Evaluasi sistem IR terhadap query uji"""
    metrics = {"precision": [], "recall": [], "f1": [], "map": []}

    for query, relevant_docs in ground_truth.items():
        retrieved_docs = results.get(query, [])
        prec = precision(retrieved_docs, relevant_docs)
        rec = recall(retrieved_docs, relevant_docs)
        f1 = f1_score(prec, rec)
        ap = average_precision(retrieved_docs, relevant_docs)

        metrics["precision"].append(prec)
        metrics["recall"].append(rec)
        metrics["f1"].append(f1)
        metrics["map"].append(ap)

        print(f"\n📘 Query: '{query}'")
        print(f"   Precision: {prec:.3f}")
        print(f"   Recall   : {rec:.3f}")
        print(f"   F1-score : {f1:.3f}")
        print(f"   Avg Prec : {ap:.3f}")

    print("\n🔹 Rata-rata Sistem:")
    print(f"   Precision: {mean(metrics['precision']):.3f}")
    print(f"   Recall   : {mean(metrics['recall']):.3f}")
    print(f"   F1-score : {mean(metrics['f1']):.3f}")
    print(f"   MAP      : {mean(metrics['map']):.3f}")
    return metrics


# ===============================
# Jalankan Evaluasi
# ===============================
if __name__ == "__main__":
    print("🔍 Evaluasi Algoritma COSINE SIMILARITY")
    evaluate_system(cosine_results, ground_truth)

    print("\n=====================================\n")

    print("🔍 Evaluasi Algoritma JACCARD SIMILARITY")
    evaluate_system(jaccard_results, ground_truth)
