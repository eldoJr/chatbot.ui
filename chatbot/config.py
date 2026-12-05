"""Central configuration, loaded once from environment / .env."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

APP_NAME = "Replay"
ASSETS = ROOT / "chatbot" / "assets"
DB_PATH = ROOT / "data" / "chat.db"

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
# Model catalogue changes often (older ones are retired); check GET /v1/models for the current list.
DEFAULT_MODEL = "nvidia/nemotron-3.5-bolt-e4b"
MODELS = [
    "nvidia/nemotron-3.5-bolt-e4b",  # fast, answers immediately
    "nvidia/nemotron-3-ultra-550b-a55b",  # largest, answers immediately
    "nvidia/nemotron-3.5-lightning-30b-a3b",  # reasons before answering
    "mistralai/mistral-large-4-1t-a52b",  # reasons before answering, slower
]
NVIDIA_MODEL = os.getenv("NVIDIA_MODEL") or DEFAULT_MODEL
if NVIDIA_MODEL not in MODELS:
    MODELS.insert(0, NVIDIA_MODEL)

DEFAULT_TEMPERATURE = 0.5
DEFAULT_MAX_TOKENS = 2048

SYSTEM_PROMPT = (
    "You are Replay, a helpful, concise AI assistant. Use Markdown. "
    "Put code in fenced blocks with a language tag."
)

# (Material icon, Streamlit text colour, label, prompt)
SUGGESTIONS = [
    ("folder_open", "orange", "Personal Project", "Help me plan a personal project I can finish in a weekend."),
    ("mail", "green", "Generate an email", "Write a polite follow-up email after a job interview."),
    ("summarize", "violet", "Summarize", "Explain how to summarize a long article into five bullet points."),
    ("lightbulb", "yellow", "Creative Brainstorm", "Brainstorm 10 creative names for a Python side project."),
    ("school", "blue", "Learn Something New", "Teach me Python decorators with a short example."),
    ("extension", "red", "Solve a Problem", "Help me debug a Python function that returns None unexpectedly."),
]

# Document upload limits
MAX_UPLOAD_MB = 10
MAX_DOC_CHARS = 48_000  # total characters of document text sent to the model per request
