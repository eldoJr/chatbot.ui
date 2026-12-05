# Replay

An AI chat app built with Python and Streamlit. Chats are stored in SQLite and answers stream from NVIDIA NIM.

## Run
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your NVIDIA_API_KEY from https://build.nvidia.com
streamlit run app.py
```

## Features
- Chat UI with sidebar history, search, multiple chats and delete
- Streaming replies with Markdown and highlighted code
- PDF and TXT upload (text is sent to the model with each question)
- Settings: model, temperature, max tokens, system prompt
- Dark and light themes
- Export a chat as Markdown or CSV, and a usage dashboard (Pandas)

## Layout
- `app.py` Streamlit entry point and page layout
- `chatbot/` config, SQLite (`db.py`), NIM client (`llm.py`), files, settings, analytics
- `chatbot/assets/` logo variants for dark and light backgrounds
- `.streamlit/config.toml` the dark theme (Streamlit's native theme options); `chatbot/theme.py` derives the light theme and switches between them

The NVIDIA model catalogue changes over time. If a model returns 404 or 410, pick another in Settings.
