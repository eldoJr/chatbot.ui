# NexaAi chatbot

A Streamlit AI chat app (Python, SQLite, NVIDIA NIM).

## Run
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your NVIDIA_API_KEY from https://build.nvidia.com
streamlit run app.py
```

## Roadmap
- [x] Modern chat UI, multiple chats, chat history (SQLite)
- [x] NVIDIA NIM responses with streaming, Markdown and code blocks
- [x] File upload (PDF, TXT)
- [x] Settings (model, temperature, max tokens, system prompt)
- [x] Dark/light theme toggle
- [x] Pandas: chat export (Markdown, CSV) and usage stats
