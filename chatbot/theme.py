"""Design tokens and CSS, derived from the NexaAi reference."""
from __future__ import annotations

import streamlit as st

DARK = {
    "bg": "#121216",
    "surface": "#18181d",
    "surface_2": "#1e1e25",
    "border": "rgba(255,255,255,0.08)",
    "border_strong": "rgba(255,255,255,0.16)",
    "text": "#f4f4f5",
    "muted": "#9a9aa5",
    "accent": "#2dd4bf",
    "accent_2": "#6366f1",
    "pill_bg": "#ffffff",
    "pill_text": "#111111",
    "glow": "rgba(99,102,241,0.10)",
    "radius": "16px",
}

LIGHT = {
    **DARK,
    "bg": "#f6f6f9",
    "surface": "#ffffff",
    "surface_2": "#eeeef3",
    "border": "rgba(0,0,0,0.09)",
    "border_strong": "rgba(0,0,0,0.20)",
    "text": "#18181b",
    "muted": "#62626d",
    "accent": "#0d9488",
    "pill_bg": "#18181b",
    "pill_text": "#ffffff",
    "glow": "rgba(99,102,241,0.12)",
}

THEMES = {"dark": DARK, "light": LIGHT}

_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Urbanist:wght@400;500;600;700&display=swap');

:root {
  --bg: __bg__; --surface: __surface__; --surface-2: __surface_2__;
  --border: __border__; --border-strong: __border_strong__;
  --text: __text__; --muted: __muted__;
  --accent: __accent__; --accent-2: __accent_2__; --radius: __radius__;
  --pill-bg: __pill_bg__; --pill-text: __pill_text__; --glow: __glow__;
}
html, body, .stApp, button, textarea, input { font-family: 'Urbanist', system-ui, sans-serif; }
[data-testid="stIconMaterial"] { font-family: 'Material Symbols Rounded' !important; }

.stApp {
  background: radial-gradient(900px 400px at 50% -10%, var(--glow), transparent 60%), var(--bg);
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 860px; padding-top: 2.5rem; padding-bottom: 7rem; }

/* Sidebar */
section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--border); }
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {
  justify-content: flex-start; text-align: left; width: 100%;
  background: transparent; border: 1px solid transparent; color: var(--text);
  border-radius: 12px; padding: .4rem .75rem; font-weight: 500;
}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] p { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"]:hover { background: var(--surface-2); border-color: var(--border); }
[data-testid="stSidebar"] [data-testid="stBaseButton-primary"] {
  background: var(--pill-bg); color: var(--pill-text); border: none; border-radius: 999px; justify-content: center; font-weight: 600;
}
[class*="st-key-del_"] button { justify-content: center; padding: .4rem 0; color: var(--muted); }
[class*="st-key-del_"] button:hover { color: var(--text); }
[data-testid="stSidebar"] [data-testid="stDownloadButton"] button {
  justify-content: center; border: 1px solid var(--border-strong); background: transparent; color: var(--text); border-radius: 12px;
}
[data-testid="stSidebar"] [data-testid="stDownloadButton"] button:hover { border-color: var(--accent); }
.brand { display:flex; align-items:center; gap:.6rem; font-size:1.35rem; font-weight:700; margin:.25rem 0 1rem; }
.brand .logo { width:30px; height:30px; border-radius:10px; display:grid; place-items:center;
  background: linear-gradient(135deg, var(--accent), var(--accent-2)); font-size:1rem; }
.section-label { color: var(--muted); font-size:.75rem; margin:1rem 0 .25rem .5rem; letter-spacing:.02em; }

/* Hero */
.hero { text-align:center; margin: 3rem 0 2rem; }
.hero .orb { width:72px; height:72px; margin:0 auto 1.5rem; border-radius:50%; display:grid; place-items:center;
  font-size:1.9rem; background: radial-gradient(circle at 30% 30%, #2b2b55, #14142a);
  border:2px solid transparent;
  background-clip: padding-box; box-shadow: 0 0 0 2px var(--accent), 0 0 32px rgba(45,212,191,.35); }
.hero h1 { font-size:2.3rem; font-weight:600; letter-spacing:-.02em; margin:0 0 .6rem; padding:0; }
.hero h1 span { color: var(--accent); }
.hero p { color: var(--muted); margin:0; }

/* Suggestion cards (main area buttons) */
[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"] {
  background: var(--surface); border: 1px solid var(--border); color: var(--text);
  border-radius: 999px; padding: .7rem 1rem; font-weight: 500; width: 100%; transition: all .15s ease;
}
[data-testid="stMainBlockContainer"] [data-testid="stBaseButton-secondary"]:hover { border-color: var(--accent); background: var(--surface-2); }

/* Messages */
[data-testid="stChatMessage"] { background: transparent; padding: .5rem 0; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
  background: var(--surface); border:1px solid var(--border); border-radius: var(--radius); padding: .75rem 1rem;
}
[data-testid="stCode"], pre { border-radius: 12px !important; border: 1px solid var(--border); }

/* Native Streamlit widgets follow the active palette */
.stApp, .stApp p, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp label, [data-testid="stWidgetLabel"] p, [data-testid="stMarkdownContainer"] { color: var(--text); }
.stApp button [data-testid="stMarkdownContainer"], .stApp button [data-testid="stMarkdownContainer"] p { color: inherit; }
.stApp [data-testid="stCaptionContainer"], .stApp small { color: var(--muted); }
[data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"] { background: transparent; }
[data-testid="stSidebarHeader"], [data-testid="stSidebarCollapseButton"] { background: transparent; color: var(--text); }
div[role="dialog"] { background: var(--surface); color: var(--text); }
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div, [data-baseweb="textarea"], .stTextArea textarea {
  background: var(--surface-2); color: var(--text); border-color: var(--border-strong);
}
[data-baseweb="popover"] ul { background: var(--surface); color: var(--text); }
[data-testid="stChatInput"] textarea, [data-testid="stChatInput"] { color: var(--text); }
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] textarea, [data-testid="stChatInput"] [data-baseweb] { background: transparent; }
[data-testid="stChatInput"] button, [data-testid="stChatInput"] [data-testid="stChatInputFileUploadButton"] { background: transparent !important; color: var(--muted); }
[data-testid="stChatInput"] button svg { color: var(--muted); fill: currentColor; }
[data-testid="stChatInput"] button:not(:disabled):hover { color: var(--accent); }
[data-testid="stChatInput"] textarea::placeholder { color: var(--muted); }
:not(pre) > code { background: var(--surface-2); color: var(--text); }

/* Composer */
[data-testid="stChatInput"] { border-radius: var(--radius); border: 1px solid var(--border-strong); background: var(--surface); }
[data-testid="stChatInput"]:focus-within { border-color: var(--accent); }
"""


def inject(mode: str = "dark") -> None:
    css = _CSS
    for key, value in THEMES.get(mode, DARK).items():
        css = css.replace(f"__{key}__", value)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
