# 🚀 AI Tech Carousel Generator
```mermaid
graph TD
    %% Define Styles
    classDef logic fill:#f9f,stroke:#333,stroke-width:2px;
    classDef cloud fill:#bbf,stroke:#333,stroke-width:2px;
    classDef asset fill:#dfd,stroke:#333,stroke-width:2px;

    subgraph GitHub_Actions [GitHub Actions Environment]
        A[Schedule Cron / Manual] --> B{Run main.py}
        B -- Failed (Max 3x) --> C[Retry Action]
        C --> B
    end

    subgraph AI_Orchestration [CrewAI & LLM]
        B -- Success --> D[Scout Agent: Find Tech Topic]
        D --> E[Writer Agent: Generate Content JSON]
        E -- Validation --> F{JSON Valid?}
        F -- No --> B
    end

    subgraph Visual_Rendering [Playwright Rendering]
        F -- Yes --> G[Load template.html]
        G --> H[Inject Base64 Data]
        H --> I[Prism.js: Syntax Highlighting]
        I --> J[Take Screenshots 1080x1080]
    end

    subgraph Delivery [Telegram API]
        J --> K[Upload Photo Album]
        K --> L[Post Caption & Hashtags]
    end

    %% Final Result
    L --> M((Success on Instagram/Telegram))

    %% Assign Classes
    class B,F logic;
    class A,C,K cloud;
    class G,J,L asset;
```

Automasi pembuatan konten Instagram Carousel menggunakan **CrewAI**, **Playwright**, dan **Groq Cloud**.

## ✨ Fitur
- 🤖 **Auto-Content**: Mencari tren teknologi dan menulis materi secara otomatis.
- 🎨 **VS Code Look**: Slide koding dengan background hitam dan syntax highlighting.
- 🔗 **Telegram Integration**: Hasil langsung dikirim ke chat bot Telegram Anda.
- 🛡️ **Secure**: Menggunakan environment variables untuk melindungi API Key.

## 🛠️ Cara Instalasi
1. Clone repository: `git clone https://github.com/username/repo-name.git`
2. Install dependencies: `pip install -r requirements.txt`
3. Install browser Playwright: `playwright install chromium`
4. Setup `.env` berdasarkan `.env.example`.
5. Jalankan: `python main.py`
