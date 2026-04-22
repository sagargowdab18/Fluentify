# Fluentify — AI English Learning Assistant

Fluentify is a hybrid Artificial Intelligence application that helps users improve their spoken and written English through real-time conversation, interview practice, and grammar correction. 

It uses a unique Dual-AI backend:
1. **Classical ML (Local):** A scikit-learn intent classifier rapidly intercepts simple traffic to save API costs.
2. **Generative NLP (Cloud):** A large language model (like Llama-3 via Groq) handles complex conversations, evaluates grammar syntax, and scores interview responses using strictly formatted JSON generation.
3. **Voice UI:** Native browser Web Speech API integrated with server-side OpenAI Whisper fallbacks.

---

## 🛠️ Installation & Setup

If you want to run this project on your own machine, follow these steps:

### 1. Clone the repository
```bash
git clone https://github.com/sagargowdab18/Fluentify.git
cd Fluentify
```

### 2. Create a Virtual Environment
It is highly recommended to install the dependencies in an isolated space.
```bash
# On Windows
python -m venv venv
.\venv\Scripts\activate

# On Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
You need to create your own configuration file since keys are hidden from GitHub!
1. In the root directory, create a new file named exactly: `.env`
2. Open it and paste the following template:

```ini
# Free API Provider (Groq)
OPENAI_API_KEY=your_free_groq_api_key_here
OPENAI_BASE_URL=https://api.groq.com/openai/v1
OPENAI_MODEL=llama-3.1-8b-instant
WHISPER_MODEL=whisper-large-v3

# Thresholds & Timeouts
CONFIDENCE_THRESHOLD=0.75
MAX_HISTORY_TURNS=10
SESSION_TIMEOUT_MINUTES=60
FLASK_DEBUG=true
FLASK_PORT=5000
SECRET_KEY=fluentify-local-dev-key
```
3. Go to [Groq Console](https://console.groq.com/keys) to grab a free API key and put it in place of `your_free_groq_api_key_here`.

### 5. Run the Application!
```bash
python app.py
```
After the server starts, open your web browser and go to: **http://localhost:5000**
