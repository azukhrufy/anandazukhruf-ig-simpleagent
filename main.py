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
USERNAME_IG = os.getenv("USERNAME_IG")

llmContent = ChatGroq(temperature=0.7, groq_api_key=GROQ_API_KEY, model_name="meta-llama/llama-4-scout-17b-16e-instruct")
llmScout = ChatGroq(temperature=0.7, groq_api_key=GROQ_API_KEY, model_name="llama-3.3-70b-versatile")

# # === 2. AGENTS & TASKS ===
# scout = Agent(
#     role='Tech Scout',
#     goal='Cari topik Fullstack/AI.',
#     backstory='Pakar teknologi.',
#     llm=llmScout,          # WAJIB ADA
#     allow_delegation=False # Tambahkan ini untuk mencegah agen mencoba memanggil agen lain (yang mungkin butuh OpenAI)
# )

# # writer = Agent(role='Content Creator', goal='Buat JSON carousel teknis.', backstory='Senior Dev.', llm=llm)
# writer = Agent(
#     role='Tech Thought Leader & Marketing Specialist',
#     goal='Membuat konten tech yang provokatif, edukatif, dan viral.',
#     backstory="""Anda adalah seorang Senior Engineer yang bosan dengan konten tutorial membosankan. 
#     Anda ahli dalam teknik 'Copywriting Provokatif' yang digunakan oleh kreator besar. 
#     Gaya bahasa Anda tajam, to-the-point, namun tetap memberikan nilai teknis yang sangat tinggi.""",
#     llm=llmScout,
#     verbose=True,
#     allow_delegation=False
# )

# === AGENTS UPDATE ===

scout = Agent(
    role='Quarter-Life Productivity Scout',
    goal='Mencari tren sistem kerja dan gaya hidup produktif untuk usia 20-30an (70% Lifestyle, 30% Tech/Dev).',
    backstory="""Anda adalah trend-spotter yang paham keresahan anak muda umur 20-30an: 
    ingin bebas finansial, produktif tanpa burnout, dan membangun personal brand. 
    Boleh ambil sumber dari buku self help, blog produktivitas, kreator Instagram/TikTok, dan tren teknologi terbaru.
    70% fokus Anda adalah produktivitas, manajemen waktu, dan pengembangan diri untuk audiens. 
    30% fokus Anda adalah tools otomasi dan AI workflow yang bisa memangkas waktu kerja manual bagi mereka yang tech-savvy.""",
    llm=llmContent,
    allow_delegation=False,
    verbose=True
)

writer = Agent(
    role='Performance & Growth Strategist',
    goal='Mengubah riset produktivitas menjadi carousel yang estetis, provokatif, dan "save-able" bagi profesional muda.',
    backstory="""Anda ahli dalam psikologi audiens umur 20-30an.
    Sudah banyak baca buku self-help, produktivitas, dan mengikuti kreator top di Instagram/TikTok yang membahas gaya hidup high-performance.
    Anda tidak hanya memberi tips, tapi membangun 'Sistem'. 
    Gaya bahasa Anda adalah 'Older Sibling' yang tegas: to-the-point, menggunakan diksi yang modern (seperti: Burnout, Deep Work, Systems, Automation), 
    dan sangat fokus pada pesan 'Stop Trading Time for Money'. 
    Anda menggabungkan estetika kreator dengan logika berpikir developer.""",
    llm=llmContent,
    allow_delegation=False,
    verbose=True
)

# t1 = Task(description="Cari satu topik Full-Stack spesifik. Satu baris judul saja.", expected_output='Judul topik.', agent=scout)

# t2 = Task(
#     description="""Susun 7 sampai 10 slide carousel teknis dengan alur storytelling yang menarik dalam JSON.
    
#     ATURAN COPYWRITING (WAJIB):
#     - Slide 1: Gunakan HOOK provokatif yang memancing klik (Pattern Interrupt).
#     - Slide 2-7 atau 2-10: Penjelasan teknis yang mengalir dengan judul yang bikin penasaran.
    
#     ATURAN CAPTION (PENTING):
#     - Buat caption minimal 250 karakter.
#     - Isi caption harus merangkum isi carousel dengan gaya bahasa 'storytelling' yang edukatif.
#     - Jelaskan 'Why' (mengapa topik ini penting) dan 'How' (bagaimana cara kerjanya).
#     - Akhiri dengan Call to Action (CTA) seperti "Save post ini biar nggak lupa!" atau "Komen di bawah pendapatmu!".
#     - Tambahkan maksimal 5 hashtag relevan di bagian akhir (Contoh: #webdev #javascript #codingindonesia dll).

#     ATURAN KODE (SLIDE 4 & 5):
#     - Gunakan snippet koding yang "Mobile-First".
#     - MAKSIMAL 40 karakter per baris. Jika lebih, potong barisnya.
#     - MAKSIMAL 10 baris kode per slide.
#     - DILARANG menulis komentar di samping kode (misal: `code // komentar`). Letakkan komentar di baris atasnya saja.
#     - Buang Import Library yang tidak perlu. Fokus pada inti kode, bukan setup yang bertele-tele.
#     - Fokus pada LOGIKA INTI, buang boilerplate yang tidak perlu.
#     - Kelompokan kode dalam fungsi atau blok yang jelas, jangan buat satu blok kode panjang yang sulit dicerna.
#     - Contoh kasus dalam kode harus sederhana, tidak rumit, dan penjelasan yang ringkas.
#     - Jika blok terlalu panjang, pecah menjadi dua slide (4 & 5) dengan alur yang jelas (misal: Slide 4 untuk setup, Slide 5 untuk logika utama).
    
#     ATURAN FORMAT:
#     - OUTPUT JSON: {"slides": [{"title": "Judul Hook", "content": "Isi detail"}], "caption": "Isi caption panjang + hashtags"}""",
#     expected_output='JSON murni dengan judul hook dan caption deskriptif yang kaya hashtag.',
#     agent=writer,
#     context=[t1]
# )

t1 = Task(
    description="""Cari satu topik produktivitas yang spesifik untuk audiens umur 20-30 tahun dengan pembagian:
    
    RASIO TOPIK (WAJIB):
    - 70% Peluang: High-Performance Lifestyle & Personal Development Workflow. 
      (Contoh: Teknik Deep Work agar tidak burnout, Sistem Batching Konten 1 minggu dalam 3 jam, Teknik yang dibahas di buku seperti Atomic Habits dan The Pragmatic Programmer, Digital Minimalism, Membangun Personal Brand sambil kerja kantoran dan Lain Lain).
    - 30% Peluang: Developer Efficiency & Automation. 
      (Contoh: Otomasi dokumentasi dengan AI, Setup terminal untuk kecepatan 2x lipat, Git workflow yang anti-ribet, Penggunaan AI Agent untuk riset kode).
    
    KRITERIA: Topik harus menjawab masalah 'Quarter-Life Crisis' seperti: kewalahan dengan informasi, kurang fokus, atau ingin membangun sistem yang bekerja untuk mereka (bukan sebaliknya).""",
    expected_output='Satu judul topik yang tajam dan alasan mengapa ini relevan untuk umur 20-30an.',
    agent=scout
)

t2 = Task(
    description="""Susun 7-9 slide carousel JSON berdasarkan topik dengan alur storytelling yang menarik dari Scout.
    Gunakan gaya bahasa 'Performance Coach' yang tegas namun suportif.

    ATURAN COPYWRITING (WAJIB):
    - Slide 1: Gunakan HOOK provokatif yang memancing klik (Pattern Interrupt).
    - Slide 2-7 atau 2-10: Penjelasan teknis yang mengalir dengan judul yang bikin penasaran.
    
    ATURAN CAPTION (PENTING):
    - Buat caption minimal 250 karakter.
    - Isi caption harus merangkum isi carousel dengan gaya bahasa 'storytelling' yang edukatif.
    - Jelaskan 'Why' (mengapa topik ini penting) dan 'How' (bagaimana cara kerjanya).
    - Akhiri dengan Call to Action (CTA) seperti "Save post ini biar nggak lupa!" atau "Komen di bawah pendapatmu!".
    - Tambahkan maksimal 5 hashtag relevan di bagian akhir (Contoh: #produktif #genz #codingindonesia dll).
    
    STRUKTUR STORYTELLING (PENTING):
    - Slide 1: Hook Provokatif (Gunakan 'Pattern Interrupt' yang menyentil ego/keresahan audiens 20-30an).
    - Slide 2: Identifikasi Masalah (Mengapa cara lama bikin mereka burnout/stuck).
    - Slide 3: Framework Solusi (Berikan nama unik untuk sistem Anda, misal: 'The 3-3-3 Method' 'Async System' atau Metode yang bersumber dari Buku Self Help).
    - Slide 4 & 5: Step-by-Step / Code Implementation (Berikan tutorial praktis).
    - Slide 6: Tool AI/Produktivitas pendukung untuk eksekusi lebih cepat.
    - Slide 7: Kesimpulan & CTA (Ajak audiens untuk 'Save' karena ini adalah investasi jangka panjang).

    ATURAN TEKNIS:
    - Hanya Slide 1 yang mengisi 'illustration_category' dengan nama ilustrasi deskriptif (Camel Case).
    - Slide 2-9 biarkan 'illustration_category' kosong atau strip.
    - Gunakan kutip satu (') di dalam konten agar JSON tidak rusak.
    - DILARANG menulis teks apapun di luar JSON.

    ATURAN ILLUSTRATION (WAJIB):
    - Masukkan 'illustration_category' HANYA pada Slide 1.
    - Pilih slug yang paling relevan dengan visualisasi topik:
    * [brainstorming] -> Untuk ide, strategi, atau kreatif.
    * [programming] / [tinkering] -> Untuk tutorial, koding, atau teknis.
    * [proud_self] -> Untuk tips kepercayaan diri atau personal growth.
    * [projections] -> HANYA jika membahas data, grafik, atau masa depan.
    * [notebook] / [setup_analytics] -> Untuk manajemen tugas atau evaluasi.
    * [mobile_development] -> Jika bahas aplikasi atau sosmed.
    * [server] / [cloud_hosting] -> Untuk backend atau sistem otomasi.
    * [podcast] / [playlist] -> Untuk audio, konten, atau fokus.

    ATURAN FORMAT:
    - OUTPUT JSON: {"slides": [{"title": "Judul", "content": "Isi", "illustration_category": "name"}], "caption": "..."}
    """,
    expected_output='Murni JSON dengan Nama ilustrasi unDraw yang valid.',
    agent=writer,
    context=[t1]
)

# t2 = Task(
#     description="""Susun 7-9 slide carousel JSON berdasarkan topik dari Scout.
    
#     STRUKTUR STORYTELLING:
#     - Slide 1: Hook Provokatif.
#     - Slide 2: Masalah sistem lama.
#     - Slide 3: Framework Baru.
#     - Slide 4 & 5: WORKFLOW (Gunakan kode/SOP).
#     - Slide 6: Tool AI pendukung.
#     - Slide 7: CTA.

#     ATURAN TEKNIS (PENTING):
#     - DILARANG menulis teks apapun di luar JSON. Mulai dengan '{' dan akhiri dengan '}'.
#     - Masukkan 'illustration_category' ke dalam tiap objek slide. Pilih dari: [productivity, workflow, creative, coding, ai_tools].
#     - Gunakan kutip satu (') untuk konten di dalam string agar tidak merusak JSON.

#     ATURAN FORMAT:
#     - OUTPUT JSON: {"slides": [{"title": "Judul Hook", "content": "Isi detail"}], "caption": "Isi caption panjang + hashtags"}
#     """,
#     expected_output='Murni JSON tanpa teks tambahan.',
#     agent=writer,
#     context=[t1]
# )

# === 3. FUNCTIONS ===
def extract_clean_json(raw_str):
    """Mengambil hanya bagian JSON dari output AI."""
    match = re.search(r'(\{.*\})', raw_str, re.DOTALL)
    return match.group(1) if match else raw_str

def render_slides(slides_data):
    files = []
    total = len(slides_data)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # UBAH TINGGI (HEIGHT) DI SINI MENJADI 1440
        page = browser.new_page(viewport={'width': 1080, 'height': 1440})
        
        with open("template.html", "r", encoding="utf-8") as f:
            tmpl_str = f.read()

        for i, s in enumerate(slides_data):
            content_val = s.get('content', '')
            # Tambahkan ini di dalam loop for render_slides
            illustration = s.get('illustration_category', 'productivity')
            
            # KUNCI: Ubah konten menjadi Base64 agar karakter koding tidak merusak JS
            content_b64 = base64.b64encode(content_val.encode('utf-8')).decode('utf-8')
            
            html = tmpl_str.replace("{title}", str(s.get('title', '')))
            html = html.replace("{content_b64}", content_b64) # Gunakan placeholder baru
            html = html.replace("{slide_num}", str(i+1))
            html = html.replace("{total_slides}", str(total))
            # Anda bisa mengirimkan variabel ini ke template.html
            html = html.replace("{illustration_category}", illustration)
            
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

# === 5. RUNNER ===
if __name__ == "__main__":
    crew = Crew(agents=[scout, writer], tasks=[t1, t2], process=Process.sequential)
    try:
        print("🤖 Memulai proses CrewAI...")
        result = crew.kickoff()
        res_str = str(result).strip()
        
        # Bersihkan & Load JSON
        clean_json_str = extract_clean_json(res_str)
        data = json.loads(clean_json_str, strict=False)
        
        if 'slides' in data:
            print(f"📸 Merendering {len(data['slides'])} slide...")
            imgs = render_slides(data['slides'])
            
            send_telegram(imgs, data.get('caption', ''))
            
            # Cleanup
            for f in imgs: 
                if os.path.exists(f): os.remove(f)
            print("🏁 Selesai!")
        else:
            print("❌ Key 'slides' tidak ditemukan dalam JSON.")
            
    except json.JSONDecodeError as je:
        print(f"❌ JSON Error: {je.msg}")
        print(f"Output mentah: {res_str[:300]}")
    except Exception as e:
        print(f"❌ Error Runner: {e}")