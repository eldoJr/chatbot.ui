"""NexaAi chatbot: Streamlit entry point. Run with `streamlit run app.py`."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import streamlit as st

from chatbot import analytics, config, db, files, theme
from chatbot import settings as settings_store
from chatbot.llm import MissingApiKey, stream_reply

st.set_page_config(page_title=config.APP_NAME, page_icon="✨", layout="centered")
db.init_db()
theme.inject(settings_store.load_theme())

st.session_state.setdefault("chat_id", None)  # None = home screen


# ---------- actions ----------
def new_chat() -> None:
    st.session_state.chat_id = None


def open_chat(chat_id: int) -> None:
    st.session_state.chat_id = chat_id


def remove_chat(chat_id: int) -> None:
    db.delete_conversation(chat_id)
    if st.session_state.chat_id == chat_id:
        st.session_state.chat_id = None


def pick_suggestion(prompt: str) -> None:
    st.session_state.pending_prompt = prompt


@st.dialog("Settings")
def settings_dialog() -> None:
    current = settings_store.load()
    model = st.selectbox("Model", config.MODELS, index=config.MODELS.index(current.model) if current.model in config.MODELS else 0)
    temperature = st.slider("Temperature", 0.0, 1.5, current.temperature, 0.05,
                            help="Lower is more focused, higher is more creative.")
    max_tokens = st.number_input("Max response tokens", 128, 8192, current.max_tokens, 128)
    system_prompt = st.text_area("System prompt", current.system_prompt, height=140,
                                 help="Instructions that shape the assistant's behaviour.")
    save_col, reset_col = st.columns(2)
    if save_col.button("Save", type="primary", use_container_width=True):
        settings_store.save(settings_store.Settings(model, temperature, int(max_tokens), system_prompt.strip() or config.SYSTEM_PROMPT))
        st.rerun()
    if reset_col.button("Reset to defaults", use_container_width=True):
        settings_store.save(settings_store.Settings())
        st.rerun()


@st.dialog("Usage")
def usage_dialog() -> None:
    df = analytics.messages_df()
    stats = analytics.usage_stats(df)
    if not stats["messages"]:
        st.info("No conversations yet.")
        return
    a, b = st.columns(2)
    a.metric("Chats", stats["chats"])
    b.metric("Messages", stats["messages"])
    c, d = st.columns(2)
    c.metric("Words exchanged", f'{stats["words"]:,}')
    d.metric("Avg reply (words)", stats["avg_reply_words"])
    st.caption("Messages per day")
    st.bar_chart(stats["per_day"], color="#2dd4bf")
    st.download_button("Export all chats (CSV)", analytics.to_csv(df), "all_chats.csv", "text/csv",
                       use_container_width=True)


# ---------- sidebar ----------
def _group(updated_at: str) -> str:
    day = datetime.fromisoformat(updated_at).astimezone().date()
    today = datetime.now(timezone.utc).astimezone().date()
    if day == today:
        return "Today"
    if day == today - timedelta(days=1):
        return "Yesterday"
    return "Earlier"


with st.sidebar:
    st.markdown(f'<div class="brand"><div class="logo">✨</div>{config.APP_NAME}</div>', unsafe_allow_html=True)
    st.button("＋  New Chat", type="primary", on_click=new_chat, use_container_width=True)

    current_group = None
    for conv in db.list_conversations():
        group = _group(conv["updated_at"])
        if group != current_group:
            st.markdown(f'<div class="section-label">{group}</div>', unsafe_allow_html=True)
            current_group = group
        left, right = st.columns([5, 1], vertical_alignment="center")
        left.button(conv["title"], key=f"open_{conv['id']}", on_click=open_chat, args=(conv["id"],))
        right.button("", icon=":material/close:", key=f"del_{conv['id']}", on_click=remove_chat, args=(conv["id"],), help="Delete chat")

    st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)
    light = st.toggle("☀️  Light mode", value=settings_store.load_theme() == "light", key="light_mode")
    if light != (settings_store.load_theme() == "light"):
        settings_store.save_theme("light" if light else "dark")
        st.rerun()
    conv = db.get_conversation(st.session_state.chat_id) if st.session_state.chat_id else None
    if conv:
        st.markdown('<div class="section-label">Export this chat</div>', unsafe_allow_html=True)
        chat_df = analytics.messages_df(conv["id"])
        slug = "".join(ch if ch.isalnum() else "_" for ch in conv["title"])[:30].strip("_") or "chat"
        md_col, csv_col = st.columns(2)
        md_col.download_button("Markdown", analytics.to_markdown(conv["title"], chat_df), f"{slug}.md",
                               "text/markdown", key="dl_md", use_container_width=True)
        csv_col.download_button("CSV", analytics.to_csv(chat_df), f"{slug}.csv", "text/csv",
                                key="dl_csv", use_container_width=True)
    if st.button("📊  Usage", key="open_usage", use_container_width=True):
        usage_dialog()
    if st.button("⚙️  Settings", key="open_settings", use_container_width=True):
        settings_dialog()


# ---------- main ----------
chat_id = st.session_state.chat_id
history = db.get_messages(chat_id) if chat_id else []

hero_slot = st.empty()  # cleared as soon as a message is submitted
if not history:
    with hero_slot.container():
        st.markdown(
            f"""<div class="hero"><div class="orb">✨</div>
            <h1>Got something on <span>your mind?</span> Let's chat.</h1>
            <p>Ask anything, from simple ideas to complex tasks. {config.APP_NAME} is here to think with you.</p></div>""",
            unsafe_allow_html=True,
        )
        for row in (config.SUGGESTIONS[:3], config.SUGGESTIONS[3:]):
            cols = st.columns(3)
            for col, (icon, label, text) in zip(cols, row):
                col.button(f"{icon}  {label}", key=f"sg_{label}", on_click=pick_suggestion, args=(text,))

for msg in history:
    with st.chat_message(msg["role"]):
        if msg.get("files"):
            st.caption("📎 " + ", ".join(msg["files"]))
        st.markdown(msg["content"])

submitted = st.chat_input("Ask me anything…", accept_file="multiple", file_type=["pdf", "txt"])
prompt, uploads = None, []
if submitted:
    prompt, uploads = (submitted.text or "").strip(), list(submitted.files)
elif "pending_prompt" in st.session_state:
    prompt = st.session_state.pop("pending_prompt")

# Extract text first so unreadable files are reported before anything is saved.
extracted: list[tuple[str, str]] = []
for f in uploads:
    try:
        extracted.append((f.name, files.extract_text(f.name, f.getvalue())))
    except files.UnsupportedFile as exc:
        st.error(str(exc))
if extracted and not prompt:
    prompt = "Summarize the attached document."

if prompt:
    hero_slot.empty()
    if chat_id is None:
        title = prompt.strip().replace("\n", " ")
        chat_id = db.create_conversation(title[:48] + ("…" if len(title) > 48 else ""))
        st.session_state.chat_id = chat_id

    message_id = db.add_message(chat_id, "user", prompt)
    if extracted:
        db.add_attachments(chat_id, message_id, extracted)
    history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        if extracted:
            st.caption("📎 " + ", ".join(name for name, _ in extracted))
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            reply = st.write_stream(stream_reply(history, settings_store.load(), db.get_documents(chat_id)))
            db.add_message(chat_id, "assistant", reply)
            st.rerun()  # refresh sidebar so the new chat appears
        except MissingApiKey as exc:
            st.warning(str(exc))
        except Exception as exc:  # network / API errors shouldn't crash the app
            st.error(f"The model request failed: {exc}")
