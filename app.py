"""Replay: Streamlit entry point. Run with `streamlit run app.py`."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from html import escape

import streamlit as st

from chatbot import analytics, config, db, files, theme
from chatbot import settings as settings_store
from chatbot.llm import MissingApiKey, stream_reply

st.set_page_config(page_title=config.APP_NAME, page_icon=str(config.ASSETS / "mark.png"), layout="centered")
db.init_db()
mode = settings_store.load_theme()
theme.apply(mode)
theme.inject_css(mode)
st.logo(theme.asset("logo", mode), icon_image=theme.asset("mark", mode), size="large")

st.session_state.setdefault("chat_id", None)  # None = home screen
ASSISTANT_AVATAR = theme.asset("mark", mode)
USER_AVATAR = ":material/person:"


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


def toggle_theme() -> None:
    settings_store.save_theme("dark" if mode == "light" else "light")


# ---------- dialogs ----------
@st.dialog("Settings")
def settings_dialog() -> None:
    current = settings_store.load()
    model = st.selectbox("Model", config.MODELS, index=config.MODELS.index(current.model) if current.model in config.MODELS else 0)
    temperature = st.slider("Temperature", 0.0, 1.5, current.temperature, 0.05,
                            help="Lower is more focused, higher is more creative.")
    max_tokens = st.number_input("Max response tokens", 128, 8192, current.max_tokens, 128)
    system_prompt = st.text_area("System prompt", current.system_prompt, height=140,
                                 help="Instructions that shape the assistant's behaviour.")
    with st.container(horizontal=True, horizontal_alignment="right"):
        if st.button("Reset to defaults", type="tertiary"):
            settings_store.save(settings_store.Settings())
            st.rerun()
        if st.button("Save", type="primary", key="save_settings"):
            settings_store.save(settings_store.Settings(model, temperature, int(max_tokens), system_prompt.strip() or config.SYSTEM_PROMPT))
            st.rerun()


@st.dialog("Usage")
def usage_dialog() -> None:
    df = analytics.messages_df()
    stats = analytics.usage_stats(df)
    if not stats["messages"]:
        st.info("No conversations yet.", icon=":material/info:")
        return
    with st.container(horizontal=True):
        st.metric("Chats", stats["chats"], border=True, width="stretch")
        st.metric("Messages", stats["messages"], border=True, width="stretch")
    with st.container(horizontal=True):
        st.metric("Words exchanged", f'{stats["words"]:,}', border=True, width="stretch")
        st.metric("Avg reply (words)", stats["avg_reply_words"], border=True, width="stretch")
    st.caption("Messages per day, last 7 days")
    st.bar_chart(analytics.last_days(stats["per_day"], 7), x="day", y="messages", sort=False,
                 color=theme.accent(mode), height=220, x_label="", y_label="")
    st.download_button("Export all chats (CSV)", analytics.to_csv(df), "all_chats.csv", "text/csv",
                       icon=":material/download:", width="stretch")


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
    st.button("New chat", icon=":material/edit_square:", type="primary", key="new_chat", on_click=new_chat, width="stretch")
    query = st.text_input("Search chats", placeholder="Search chats", icon=":material/search:",
                          label_visibility="collapsed", key="chat_query").strip().lower()

    conversations = [c for c in db.list_conversations() if query in c["title"].lower()]
    with st.container(key="chat_list", gap=None):
        if not conversations:
            st.markdown(f'<p class="rp-group">{"No matching chats." if query else "No chats yet."}</p>', unsafe_allow_html=True)
        current_group = None
        for conv in conversations:
            group = _group(conv["updated_at"])
            if group != current_group:
                st.markdown(f'<p class="rp-group">{group}</p>', unsafe_allow_html=True)
                current_group = group
            active = conv["id"] == st.session_state.chat_id
            st.button(conv["title"], key=f"chat_{conv['id']}", type="secondary" if active else "tertiary",
                      on_click=open_chat, args=(conv["id"],), width="stretch")

    st.divider()
    with st.container(key="side_menu", gap=None):
        if st.button("Usage", icon=":material/bar_chart:", type="tertiary", key="open_usage", width="stretch"):
            usage_dialog()
        if st.button("Settings", icon=":material/settings:", type="tertiary", key="open_settings", width="stretch"):
            settings_dialog()
        st.button("Light mode" if mode == "dark" else "Dark mode",
                  icon=":material/light_mode:" if mode == "dark" else ":material/dark_mode:",
                  type="tertiary", key="toggle_theme", on_click=toggle_theme, width="stretch")


# ---------- main: top bar (only inside a chat) ----------
chat_id = st.session_state.chat_id
conv = db.get_conversation(chat_id) if chat_id else None
history = db.get_messages(chat_id) if conv else []
model_name = settings_store.load().model.split("/")[-1]

if conv:
    with st.container(horizontal=True, vertical_alignment="center", key="topbar"):
        st.markdown(f'<p class="rp-title">{escape(conv["title"])}</p><p class="rp-model">{escape(model_name)}</p>',
                    unsafe_allow_html=True, width="stretch")
        with st.popover("Options", icon=":material/more_horiz:"):
            chat_df = analytics.messages_df(conv["id"])
            slug = "".join(ch if ch.isalnum() else "_" for ch in conv["title"])[:30].strip("_") or "chat"
            st.download_button("Export as Markdown", analytics.to_markdown(conv["title"], chat_df), f"{slug}.md",
                               "text/markdown", icon=":material/description:", key="dl_md", type="tertiary")
            st.download_button("Export as CSV", analytics.to_csv(chat_df), f"{slug}.csv", "text/csv",
                               icon=":material/table_chart:", key="dl_csv", type="tertiary")
            st.button("Delete chat", icon=":material/delete:", key="delete_chat", type="tertiary",
                      on_click=remove_chat, args=(conv["id"],))

# ---------- main: hero or conversation ----------
hero_slot = st.empty()  # cleared as soon as a message is submitted
if not history:
    with hero_slot.container():
        st.markdown(
            f"""<div class="rp-hero">
              <div class="rp-orb" aria-hidden="true"><img src="{theme.asset_data_uri('mark', mode)}" alt=""></div>
              <h1>Got something on <span>your mind?</span> Let's chat.</h1>
              <p>Ask anything, from simple ideas to complex tasks. {config.APP_NAME} is here to think with you.</p>
            </div>""",
            unsafe_allow_html=True,
        )
        with st.container(horizontal=True, horizontal_alignment="center", gap="small", key="suggest"):
            for index, (icon, color, label, text) in enumerate(config.SUGGESTIONS):
                st.button(f":{color}[:material/{icon}:]&nbsp; {label}", key=f"sg_{index}",
                          on_click=pick_suggestion, args=(text,), width=220)


def _attachments(names: list[str]) -> None:
    if names:
        st.caption(":material/attach_file: " + escape(", ".join(names)))


for msg in history:
    with st.chat_message(msg["role"], avatar=ASSISTANT_AVATAR if msg["role"] == "assistant" else USER_AVATAR):
        _attachments(msg.get("files", []))
        st.markdown(msg["content"])

# ---------- composer ----------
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
        st.error(str(exc), icon=":material/error:")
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
    with st.chat_message("user", avatar=USER_AVATAR):
        _attachments([name for name, _ in extracted])
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=ASSISTANT_AVATAR):
        thinking = st.empty()
        thinking.markdown('<div class="rp-typing" role="status" aria-label="Replay is thinking"><i></i><i></i><i></i></div>',
                          unsafe_allow_html=True)

        def tokens():
            """Stream the reply, removing the typing indicator when the first token arrives."""
            first = True
            for chunk in stream_reply(history, settings_store.load(), db.get_documents(chat_id)):
                if first:
                    thinking.empty()
                    first = False
                yield chunk

        try:
            reply = st.write_stream(tokens())
            db.add_message(chat_id, "assistant", reply)
            st.rerun()  # refresh sidebar so the new chat appears
        except MissingApiKey as exc:
            thinking.empty()
            st.warning(str(exc), icon=":material/key:")
        except Exception as exc:  # network / API errors shouldn't crash the app
            thinking.empty()
            st.error(f"The model request failed: {exc}", icon=":material/error:")
