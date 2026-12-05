"""Pandas helpers: export a chat and compute usage statistics."""
from __future__ import annotations

import pandas as pd

from . import db


def messages_df(conversation_id: int | None = None) -> pd.DataFrame:
    df = pd.DataFrame(
        db.export_rows(conversation_id),
        columns=["chat_id", "chat", "role", "content", "created_at", "files"],
    )
    df["created_at"] = pd.to_datetime(df["created_at"], utc=True)
    df["words"] = df["content"].str.split().str.len()
    return df


def to_csv(df: pd.DataFrame) -> bytes:
    return df[["chat", "role", "content", "created_at", "files"]].to_csv(index=False).encode("utf-8")


def to_markdown(title: str, df: pd.DataFrame) -> bytes:
    lines = [f"# {title}", ""]
    for row in df.itertuples():
        who = "You" if row.role == "user" else "Assistant"
        stamp = row.created_at.strftime("%Y-%m-%d %H:%M UTC")
        lines += [f"### {who} · {stamp}", "", row.content, ""]
    return "\n".join(lines).encode("utf-8")


def usage_stats(df: pd.DataFrame) -> dict:
    """Summary numbers plus a per-day message count series for charting."""
    if df.empty:
        return {"chats": 0, "messages": 0, "words": 0, "avg_reply_words": 0, "per_day": pd.Series(dtype=int)}
    replies = df[df["role"] == "assistant"]
    per_day = df.groupby(df["created_at"].dt.tz_convert(None).dt.normalize()).size()
    return {
        "chats": int(df["chat_id"].nunique()),
        "messages": int(len(df)),
        "words": int(df["words"].sum()),
        "avg_reply_words": int(replies["words"].mean()) if not replies.empty else 0,
        "per_day": per_day.rename("messages"),
    }


def last_days(per_day: pd.Series, days: int) -> pd.DataFrame:
    """Message counts for each of the last `days` days, oldest first, zero-filled."""
    end = pd.Timestamp.now(tz="UTC").tz_convert(None).normalize()
    index = pd.date_range(end - pd.Timedelta(days=days - 1), end, freq="D")
    counts = per_day.reindex(index, fill_value=0)
    return pd.DataFrame({"day": index.strftime("%a"), "messages": counts.to_numpy()})
