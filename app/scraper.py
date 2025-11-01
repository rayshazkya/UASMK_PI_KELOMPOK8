# scraper.py
# Scraping isi artikel motivasi dari daftar link (versi fix + retry + fallback HTML)

import aiohttp
import asyncio
from bs4 import BeautifulSoup
import csv
import time
import os
import random

# ==============================
# Fungsi scraping satu artikel
# ==============================
async def scrape_link(session, link, writer, counter, max_retries=3):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/119.0.0.0 Safari/537.36"
    }

    for attempt in range(max_retries):
        try:
            async with session.get(link, headers=headers, timeout=20) as response:
                if response.status != 200:
                    print(f"⚠️ ({response.status}) Gagal akses {link}")
                    return

                content = await response.text(errors="ignore")
                soup = BeautifulSoup(content, "html.parser")

                # ====== Ambil judul ======
                title = "No title"
                for tag in ["h1", "h2", "h3"]:
                    t = soup.find(tag)
                    if t and t.get_text(strip=True):
                        title = t.get_text(strip=True)
                        break

                # ====== Ambil tanggal ======
                date_tags = [
                    soup.find("time"),
                    soup.find("span", class_="date"),
                    soup.find("span", class_="btArticleDate"),
                    soup.find("meta", {"property": "article:published_time"}),
                ]
                date = "No date"
                for d in date_tags:
                    if d:
                        date = d.get("content", d.get_text(strip=True))
                        break

                # ====== Ambil isi artikel ======
                candidates = [
                    soup.find("article"),
                    soup.find("div", class_="post-content"),
                    soup.find("div", class_="entry-content"),
                    soup.find("div", class_="btArticleContent"),
                    soup.find("div", class_="content"),
                    soup.find("section", class_="content-area"),
                ]
                content_text = "No content"
                for c in candidates:
                    if c:
                        paragraphs = c.find_all("p")
                        if paragraphs:
                            content_text = " ".join(
                                [p.get_text(strip=True, separator=" ") for p in paragraphs]
                            )
                            break

                # Jika masih "No content", cari semua <p> umum
                if content_text == "No content":
                    paragraphs = soup.find_all("p")
                    if paragraphs:
                        content_text = " ".join(
                            [p.get_text(strip=True, separator=" ") for p in paragraphs]
                        )

                # ====== Ambil gambar ======
                image_element = (
                    soup.find("img", {"src": True})
                    or soup.find("meta", {"property": "og:image"})
                )
                image_url = (
                    image_element.get("src")
                    if image_element and image_element.has_attr("src")
                    else image_element.get("content")
                    if image_element and image_element.has_attr("content")
                    else "No image"
                )

                # ====== Simpan hasil ======
                if content_text and content_text != "No content":
                    writer.writerow([link, title, date, content_text, image_url])
                    counter["count"] += 1
                    print(f"✅ {counter['count']}. {title[:70]}...")
                else:
                    print(f"⚠️ Tidak ada konten di: {link}")
                return  # keluar kalau berhasil

        except Exception as e:
            print(f"❌ Percobaan {attempt+1} gagal: {link} -> {e}")
            await asyncio.sleep(2 + random.random())  # tunggu dulu sebelum retry

    print(f"🚫 Gagal total setelah {max_retries} percobaan: {link}")


# ==============================
# Fungsi utama scraping semua link
# ==============================
async def scrape_from_links_async(input_file, csv_file):
    start_time = time.time()

    # Pastikan folder output ada
    os.makedirs(os.path.dirname(csv_file), exist_ok=True)

    with open(input_file, "r", encoding="utf-8") as file:
        links = [line.strip() for line in file if line.strip().startswith("http")]

    async with aiohttp.ClientSession() as session:
        with open(csv_file, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile, quoting=csv.QUOTE_ALL)
            writer.writerow(["Link", "Judul", "Tanggal", "Content", "Image URL"])

            counter = {"count": 0}
            tasks = []

            for link in links:
                task = scrape_link(session, link, writer, counter)
                tasks.append(task)

            # Jalankan task secara batch agar tidak overload
            batch_size = 20
            for i in range(0, len(tasks), batch_size):
                batch = tasks[i:i + batch_size]
                await asyncio.gather(*batch)
                await asyncio.sleep(2)

    duration = time.time() - start_time
    print(f"\n✨ Scraping selesai dalam {duration:.2f} detik.")
    print(f"Total artikel tersimpan: {counter['count']}")
    print(f"Hasil disimpan di: {csv_file}")


# ==============================
# Jalankan scraping
# ==============================
def scrape():
    input_file = "dataset/raw/motivasi_link.txt"
    output_file = "dataset/raw/scraped_motivasi.csv"

    try:
        asyncio.run(scrape_from_links_async(input_file, output_file))
    except KeyboardInterrupt:
        print("\n🛑 Dihentikan manual oleh pengguna.")


if __name__ == "__main__":
    scrape()
