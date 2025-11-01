# crawler.py
# Crawling artikel motivasi & pengembangan diri dari beberapa situs blog Indonesia

import aiohttp
import asyncio
from bs4 import BeautifulSoup
import time
import os

# ==============================
# Fungsi: ambil semua link artikel di satu halaman
# ==============================
async def fetch_page(session, url, scraped_urls, max_links):
    try:
        async with session.get(url, timeout=10) as response:
            if response.status != 200:
                print(f"⚠️ Gagal mengakses {url} (status {response.status})")
                return []

            content = await response.text()
            soup = BeautifulSoup(content, 'html.parser')

            # Ambil semua link <a>
            articles = soup.find_all('a', href=True)
            new_urls = []

            for link in articles:
                href = link['href']

                # Filter link relevan
                if any(x in href for x in ['motivasi', 'inspirasi', 'artikel', 'post', 'pengembangan-diri']):
                    if href not in scraped_urls and len(scraped_urls) < max_links:
                        scraped_urls.add(href)
                        new_urls.append(href)

            return new_urls

    except Exception as e:
        print(f"❌ Error saat mengakses {url}: {e}")
        return []


# ==============================
# Fungsi: ambil banyak halaman dari satu situs
# ==============================
async def get_links_for_category(session, base_url, max_links, output_file):
    page_num = 1
    scraped_urls = set()
    total_links = 0

    # Buat folder output kalau belum ada
    if os.path.dirname(output_file):
        os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'a', encoding='utf-8') as file:
        start_time = time.time()

        while total_links < max_links:
            url = f"{base_url}/page/{page_num}/"
            print(f"\n🌐 Mengambil halaman {page_num}: {url}")
            urls = await fetch_page(session, url, scraped_urls, max_links)

            if not urls:
                print(f"Tidak ada artikel ditemukan di halaman {page_num}. Menghentikan pencarian.")
                break

            for article_url in urls:
                if total_links >= max_links:
                    break
                file.write(article_url + '\n')
                total_links += 1
                print(f"✅ {total_links}. {article_url}")

            print(f"Halaman {page_num} selesai.")
            page_num += 1
            await asyncio.sleep(1)

        duration = time.time() - start_time
        print(f"\n✅ Total {total_links} link tersimpan di {output_file}. Waktu: {duration:.2f} detik.\n")


# ==============================
# Fungsi utama (multi-website)
# ==============================
async def main():
    base_urls = [
        # 🔹 Blog motivasi & inspirasi
        "https://www.motivasihidup.com",
        "https://rumahmotivasi.com/artikel",
        "https://jendelainspirasi.com/category/motivasi",
        "https://satupersen.net/blog/tag/kesehatan-mental",
        "https://blog.skillacademy.com/tag/pengembangan-diri?utm_source=chatgpt.com",
        "https://blog.angsamerah.com/pengembangan-diri-self-development",
        "https://ulasanjujur.com/category/pengembangan-diri",
        "https://www.ilmanakbar.com/category/inspirasi-pengembangan-diri",
        "https://komerce.id/blog/category/motivasi/",
        "https://yprindonesia.wordpress.com/tag/pengembangan-diri/",
        "https://www.muhammadnoer.com/category/personal/",
        "https://www.hrexcellency.com/blog/tips-motivasi/",
        "https://myedusolve.com/blog",
        "https://rudizhaomotivasi.wordpress.com/",
        "https://mymotivasi.com/",
        "https://www.brainacademy.id/blog/kata-kata-motivasi-bijak",
        "https://www.inspirasiindonesia.com/articles-blog.html",
        "https://myedusolve.com/blog",
        "https://pijarpsikologi.org/blog/curhat-hidup-saya-terasa-hampa-dan-tidak-punya-tujuan",
        "https://www.kelasbersama.id/blog/tag/pengembangan-diri/",
        "https://ens-stan.com/blog/category/motivasi?page=2"
    ]

    # ambil 50–100 link per situs
    max_links_per_site = 100
    output_file = "dataset/raw/motivasi_link.txt"

    async with aiohttp.ClientSession() as session:
        for base_url in base_urls:
            print(f"\n🚀 Mulai crawling dari {base_url}")
            await get_links_for_category(session, base_url, max_links_per_site, output_file)

    print("✨ Proses crawling selesai untuk semua situs!")


# ==============================
# Jalankan program
# ==============================
if __name__ == "__main__":
    asyncio.run(main())
