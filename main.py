import os
# Matikan pengumpulan data anonim CrewAI (seringkali memicu pengecekan API)
os.environ["OTEL_SDK_DISABLED"] = "true"
# Beritahu CrewAI untuk tidak mencari kunci OpenAI secara default
os.environ["OPENAI_API_KEY"] = "na"
import json
import ast
import requests
import base64 # Tambahkan di bagian paling atas
import re
from dotenv import load_dotenv # Tambahkan ini
from crewai import Agent, Task, Crew, Process
from langchain_groq import ChatGroq
from playwright.sync_api import sync_playwright


# === 1. LOAD CONFIGURATION ===
load_dotenv() # Mengambil data dari file .env

# === 1. KONFIGURASI ===
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
USERNAME_IG = "@anandazukhruf"

llmScout = ChatGroq(temperature=0.7, groq_api_key=GROQ_API_KEY, model_name="meta-llama/llama-4-scout-17b-16e-instruct")
# llmContent = ChatGroq(temperature=0.7, groq_api_key=GROQ_API_KEY, model_name="llama-3.3-70b-versatile")

# === 2. AGENTS & TASKS ===
scout = Agent(
    role='Tech Scout',
    goal='Cari topik Fullstack/AI.',
    backstory='Pakar teknologi.',
    llm=llmScout,          # WAJIB ADA
    allow_delegation=False # Tambahkan ini untuk mencegah agen mencoba memanggil agen lain (yang mungkin butuh OpenAI)
)

# writer = Agent(role='Content Creator', goal='Buat JSON carousel teknis.', backstory='Senior Dev.', llm=llm)
writer = Agent(
    role='Tech Thought Leader & Marketing Specialist',
    goal='Membuat konten tech yang provokatif, edukatif, dan viral.',
    backstory="""Anda adalah seorang Senior Engineer yang bosan dengan konten tutorial membosankan. 
    Anda ahli dalam teknik 'Copywriting Provokatif' yang digunakan oleh kreator besar. 
    Gaya bahasa Anda tajam, to-the-point, namun tetap memberikan nilai teknis yang sangat tinggi.""",
    llm=llmScout,
    verbose=True,
    allow_delegation=False
)

t1 = Task(description="Cari satu topik Full-Stack spesifik. Satu baris judul saja.", expected_output='Judul topik.', agent=scout)

# t2 = Task(
#     description="""Buat 7 slide carousel. 
#     Wajib JSON murni: {"slides": [{"title": "...", "content": "..."}], "caption": "..."}.
#     Slide 4 & 5 HARUS berisi kode panjang dengan format Markdown ```javascript.""",
#     expected_output='JSON murni.',
#     agent=writer,
#     context=[t1]
# )

# t2 = Task(
#     description="""Susun 7 slide carousel teknis dalam JSON.
    
#     ATURAN COPYWRITING (WAJIB):
#     - DILARANG menggunakan judul klise seperti 'Pengenalan', 'Definisi', atau 'Kesimpulan'.
#     - Gunakan teknik HOOK: Slide 1 harus provokatif (Misal: 'Stop pakai Redux!', 'Kenapa React Query merusak kodinganmu?').
#     - Slide 2-7 harus berupa sub-hook yang bikin penasaran (Misal: 'Masalah yang kita abaikan', 'Satu baris kode ajaib', 'Hasil akhirnya?').
    
#     ATURAN FORMAT:
#     - Slide 4 & 5 WAJIB berisi snippet kode praktis berformat Markdown.
#     - OUTPUT JSON: {"slides": [{"title": "Judul Hook", "content": "Isi detail"}], "caption": "..."}""",
#     expected_output='JSON murni dengan judul hook provokatif.',
#     agent=writer,
#     context=[t1]
# )

t2 = Task(
    description="""Susun 7 sampai 10 slide carousel teknis dengan alur storytelling yang menarik dalam JSON.
    
    ATURAN COPYWRITING (WAJIB):
    - Slide 1: Gunakan HOOK provokatif yang memancing klik (Pattern Interrupt).
    - Slide 2-7 atau 2-10: Penjelasan teknis yang mengalir dengan judul yang bikin penasaran.
    
    ATURAN CAPTION (PENTING):
    - Buat caption minimal 250 karakter.
    - Isi caption harus merangkum isi carousel dengan gaya bahasa 'storytelling' yang edukatif.
    - Jelaskan 'Why' (mengapa topik ini penting) dan 'How' (bagaimana cara kerjanya).
    - Akhiri dengan Call to Action (CTA) seperti "Save post ini biar nggak lupa!" atau "Komen di bawah pendapatmu!".
    - Tambahkan maksimal 5 hashtag relevan di bagian akhir (Contoh: #webdev #javascript #codingindonesia dll).

    ATURAN KODE (SLIDE 4 & 5):
    - Gunakan snippet koding yang "Mobile-First".
    - MAKSIMAL 40 karakter per baris. Jika lebih, potong barisnya.
    - MAKSIMAL 10 baris kode per slide.
    - DILARANG menulis komentar di samping kode (misal: `code // komentar`). Letakkan komentar di baris atasnya saja.
    - Buang Import Library yang tidak perlu. Fokus pada inti kode, bukan setup yang bertele-tele.
    - Fokus pada LOGIKA INTI, buang boilerplate yang tidak perlu.
    - Kelompokan kode dalam fungsi atau blok yang jelas, jangan buat satu blok kode panjang yang sulit dicerna.
    - Contoh kasus dalam kode harus sederhana, tidak rumit, dan penjelasan yang ringkas.
    - Jika blok terlalu panjang, pecah menjadi dua slide (4 & 5) dengan alur yang jelas (misal: Slide 4 untuk setup, Slide 5 untuk logika utama).
    
    ATURAN FORMAT:
    - OUTPUT JSON: {"slides": [{"title": "Judul Hook", "content": "Isi detail"}], "caption": "Isi caption panjang + hashtags"}""",
    expected_output='JSON murni dengan judul hook dan caption deskriptif yang kaya hashtag.',
    agent=writer,
    context=[t1]
)

# === 3. FUNCTIONS ===
def render_slides(slides_data):
    files = []
    total = len(slides_data)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1080, 'height': 1080})
        
        with open("template.html", "r", encoding="utf-8") as f:
            tmpl_str = f.read()

        for i, s in enumerate(slides_data):
            content_val = s.get('content', '')
            
            # KUNCI: Ubah konten menjadi Base64 agar karakter koding tidak merusak JS
            content_b64 = base64.b64encode(content_val.encode('utf-8')).decode('utf-8')
            
            html = tmpl_str.replace("{title}", str(s.get('title', '')))
            html = html.replace("{content_b64}", content_b64) # Gunakan placeholder baru
            html = html.replace("{slide_num}", str(i+1))
            html = html.replace("{total_slides}", str(total))
            
            page.set_content(html, wait_until='networkidle')
            
            # Tunggu sampai elemen benar-benar terisi
            try:
                page.wait_for_selector("#content-box.rendered", timeout=12000)
            except:
                print(f"⚠️ Slide {i+1} sangat berat, memaksakan pemotretan...")
                page.wait_for_timeout(3000)

            page.wait_for_timeout(1000) # Jeda untuk pewarnaan Prism
            
            path = f"slide_{i+1}.png"
            page.screenshot(path=path)
            files.append(path)
            print(f"✅ Slide {i+1} Rendered")
            
        browser.close()
    return files

# def send_telegram(files, caption):
#     # MEMBERSIHKAN TOKEN SECARA AGRESIF
#     # Menghapus spasi, tanda kurung siku, dan karakter pemformatan lainnya
#     clean_token = re.sub(r'[\[\]\(\)\s]', '', str(TELEGRAM_TOKEN))
    
#     # Menghapus teks sisa jika token Anda terbawa link seperti [https://...]
#     if "bot" in clean_token:
#         clean_token = clean_token.split("bot")[-1]
    
#     url = f"https://api.telegram.org/bot{clean_token}/sendMediaGroup"
    
#     media = []
#     for i, f in enumerate(files):
#         media.append({
#             'type': 'photo', 
#             'media': f'attach://{f}', 
#             'caption': caption if i == 0 else ""
#         })
    
#     files_dict = {f: open(f, 'rb') for f in files}
#     try:
#         print(f"📤 Mencoba mengirim ke: {url}") # Untuk cek apakah URL sudah bersih
#         response = requests.post(url, data={'chat_id': TELEGRAM_CHAT_ID, 'media': json.dumps(media)}, files=files_dict)
#         response.raise_for_status()
#         print("🚀 Berhasil dikirim ke Telegram!")
#     except Exception as e:
#         print(f"❌ Gagal kirim Telegram: {e}")
#     finally:
#         for f in files_dict.values(): f.close()

def send_telegram(files, caption):
    # Membersihkan token (sudah bagus)
    clean_token = re.sub(r'[\[\]\(\)\s]', '', str(TELEGRAM_TOKEN))
    if "bot" in clean_token:
        clean_token = clean_token.split("bot")[-1]
    
    url = f"https://api.telegram.org/bot{clean_token}/sendMediaGroup"
    
    media = []
    for i, f in enumerate(files):
        media.append({
            'type': 'photo', 
            'media': f'attach://{f}', 
            'caption': caption if i == 0 else "",
            'parse_mode': 'Markdown' # Tambahkan ini agar teks tebal/hashtag rapi
        })
    
    # Gunakan context manager untuk membuka file agar otomatis tertutup
    files_dict = {f: open(f, 'rb') for f in files}
    try:
        print(f"📤 Mengirim ke Telegram...")
        response = requests.post(
            url, 
            data={'chat_id': TELEGRAM_CHAT_ID, 'media': json.dumps(media)}, 
            files=files_dict,
            timeout=120 # Beri timeout lebih lama karena upload 7 gambar berat
        )
        response.raise_for_status()
        print("🚀 Berhasil dikirim ke Telegram!")
    except Exception as e:
        print(f"❌ Gagal kirim Telegram: {e}")
        if response := getattr(e, 'response', None):
            print(f"Response Error: {response.text}")
    finally:
        for f in files_dict.values(): f.close()

# === 4. RUNNER ===
if __name__ == "__main__":
    crew = Crew(agents=[scout, writer], tasks=[t1, t2], process=Process.sequential)
    try:
        result = crew.kickoff()
        res_str = str(result).strip()
        
        # json_match = re.search(r'(\{.*\})', res_str, re.DOTALL)
        json_match = re.search(r'(\{.*\})', res_str, re.DOTALL)
        if json_match:
            res_str = json_match.group(1)
        
        data = json.loads(res_str, strict=False)
        
        imgs = render_slides(data['slides'])
        send_telegram(imgs, data.get('caption', ''))
        
        for f in imgs: 
            if os.path.exists(f): os.remove(f)
        print("🏁 Selesai!")
    except Exception as e:
        print(f"❌ Error Runner: {e}")