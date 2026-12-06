<p align="center">
  <img src="chatbot/assets/logo-on-light.svg#gh-light-mode-only" alt="Replay" height="48">
  <img src="chatbot/assets/logo-on-dark.svg#gh-dark-mode-only" alt="Replay" height="48">
</p>

<p align="center">
  An AI chat app built with Python and Streamlit.<br>
  Replies stream from NVIDIA NIM models, and conversations are saved locally in SQLite.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/streamlit-1.50-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit 1.50">
  <img src="https://img.shields.io/badge/LLM-NVIDIA%20NIM-76B900?logo=nvidia&logoColor=white" alt="NVIDIA NIM">
  <img src="https://img.shields.io/badge/storage-SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
</p>

![Replay home screen in dark mode](docs/screenshots/home-dark.png)

## Features

- **Chat with streaming replies.** Answers appear token by token, with Markdown, tables and syntax-highlighted code.
- **Chat history.** Every conversation is saved in SQLite. The sidebar groups chats by Today, Yesterday and Earlier, and you can search them by title.
- **Documents.** Attach PDF or TXT files to a message. Replay extracts the text and gives it to the model for every later question in that chat.
- **Settings.** Choose the model and set the temperature, the maximum reply length and the system prompt. Settings are saved between sessions.
- **Dark and light themes.** Both use Streamlit's native theme options, so every built-in element matches.
- **Export and usage stats.** Download a chat as Markdown or CSV, or open a usage dashboard with message counts and a 7-day chart (built with Pandas).
- **Works on phones.** The sidebar collapses and the suggestion cards stack on narrow screens.

## Screenshots

| Chat with code | Light theme with an attached document |
| --- | --- |
| ![A chat showing a highlighted Python code block](docs/screenshots/chat-dark.png) | ![A chat in light mode summarizing an attached PDF](docs/screenshots/chat-light.png) |
| **Settings** | **Usage dashboard** |
| ![The settings dialog with model, temperature, max tokens and system prompt](docs/screenshots/settings-dark.png) | ![The usage dialog with totals and a messages-per-day chart](docs/screenshots/usage-dark.png) |

<p align="center">
  <img src="docs/screenshots/mobile-dark.png" alt="Replay on a phone-sized screen" width="280">
</p>

## Getting started

You need Python 3.9 or newer and a free NVIDIA API key from [build.nvidia.com](https://build.nvidia.com).

```bash
git clone https://github.com/eldoJr/chatbot.ui.git
cd chatbot.ui

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # then put your key in .env
streamlit run app.py
```

The app opens at <http://localhost:8501>.

## Configuration

Replay reads these values from `.env`:

| Variable | Required | Description |
| --- | --- | --- |
| `NVIDIA_API_KEY` | Yes | Your key from build.nvidia.com. It stays on your machine and is never logged. |
| `NVIDIA_MODEL` | No | The default model. If unset, Replay uses `nvidia/nemotron-3.5-bolt-e4b`. |

These limits are set in `chatbot/config.py`:

| Setting | Default | Meaning |
| --- | --- | --- |
| `MAX_UPLOAD_MB` | 10 | Largest file you can attach |
| `MAX_DOC_CHARS` | 48,000 | Most document text sent to the model per request; longer documents are cut off, and the model is told so |
| `MODELS` | 4 NVIDIA models | The choices in the Settings dialog |

## How it works

```text
 Browser ── Streamlit (app.py) ──┬── chatbot/llm.py ──► NVIDIA NIM (OpenAI-compatible API, streaming)
                                 ├── chatbot/db.py ───► data/chat.db (SQLite)
                                 ├── chatbot/files.py ► text from PDF / TXT uploads
                                 └── chatbot/analytics.py ► Pandas exports and usage stats
```

1. When you send a message, `app.py` saves it to SQLite and passes the chat history, your settings and any attached documents to `llm.py`.
2. `llm.py` calls NVIDIA's OpenAI-compatible endpoint with `stream=True`. Streamlit's `st.write_stream` renders each chunk as it arrives.
3. When the reply finishes, it is saved, and the sidebar refreshes.

## Project structure

```text
app.py                  Page layout: sidebar, chat, dialogs, composer
chatbot/
  config.py             Environment variables, models, limits, suggestion cards
  db.py                 SQLite schema and queries (chats, messages, attachments, settings)
  llm.py                NVIDIA NIM client with streaming
  files.py              PDF and TXT text extraction
  settings.py           Saved user settings and theme choice
  analytics.py          Pandas: CSV and Markdown export, usage stats
  theme.py              Light theme, theme switching, and the small amount of custom CSS
  assets/               Logo variants for dark and light backgrounds, sidebar icon
.streamlit/config.toml  The dark theme (Streamlit's native theme options)
docs/screenshots/       Images used in this README
```

## Troubleshooting

- **"NVIDIA_API_KEY is not set"**: copy `.env.example` to `.env`, add your key, and restart the app.
- **A model returns 404 or 410**: NVIDIA retires models over time. Pick another one in Settings, or set `NVIDIA_MODEL` in `.env`.
- **A code change doesn't show up**: Streamlit doesn't always reload edited modules inside `chatbot/`. Stop the server and run `streamlit run app.py` again.
- **"has no extractable text"**: the PDF is a scanned image. Replay reads text-based PDFs only, without OCR.

## Built with

[Streamlit](https://streamlit.io) · [NVIDIA NIM](https://build.nvidia.com) via the [OpenAI Python SDK](https://github.com/openai/openai-python) · SQLite · [Pandas](https://pandas.pydata.org) · [pypdf](https://github.com/py-pdf/pypdf) · [python-dotenv](https://github.com/theskumar/python-dotenv) · [Urbanist](https://fonts.google.com/specimen/Urbanist) font
