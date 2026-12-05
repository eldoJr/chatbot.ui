"""Light and dark themes, applied through Streamlit's own theme options.

Streamlit styles every built-in element (buttons, inputs, dialogs, charts,
code blocks) from its theme config, so switching themes means switching those
options rather than overriding colours with CSS. The dark theme lives in
.streamlit/config.toml so the first page load is already dark.

Note: Streamlit config is process-wide, so the theme applies to every open
session. That is fine for this single-user local app.
"""
from __future__ import annotations

import base64

import streamlit as st
import toml
from streamlit import config as st_config

from .config import ASSETS, ROOT


def _flatten(table: dict, prefix: str) -> dict:
    flat = {}
    for key, value in table.items():
        if isinstance(value, dict):
            flat.update(_flatten(value, f"{prefix}.{key}"))
        else:
            flat[f"{prefix}.{key}"] = value
    return flat


DARK = _flatten(toml.load(ROOT / ".streamlit" / "config.toml")["theme"], "theme")

LIGHT = {
    **DARK,
    "theme.base": "light",
    "theme.primaryColor": "#17171a",
    "theme.backgroundColor": "#f6f5f0",
    "theme.secondaryBackgroundColor": "#ebe9e1",
    "theme.textColor": "#17171a",
    "theme.linkColor": "#0f766e",
    "theme.borderColor": "#dcd9cf",
    "theme.codeBackgroundColor": "#efede6",
    "theme.chartCategoricalColors": ["#0f766e"],
    "theme.sidebar.backgroundColor": "#fbfaf7",
    "theme.sidebar.secondaryBackgroundColor": "#efede6",
    "theme.sidebar.borderColor": "#e3e0d6",
}

THEMES = {"dark": DARK, "light": LIGHT}


def apply(mode: str) -> None:
    """Make Streamlit's theme match `mode`; reruns once if it had to change."""
    wanted = THEMES.get(mode, DARK)
    if all(st_config.get_option(key) == value for key, value in wanted.items()):
        return
    for key, value in wanted.items():
        st_config.set_option(key, value)
    st.rerun()  # the new theme is sent to the browser at the start of the next run


def asset(name: str, mode: str) -> str:
    """Path to a logo variant that is visible on the current background."""
    return str(ASSETS / f"{name}-on-{mode}.svg")


def asset_data_uri(name: str, mode: str) -> str:
    """Inline SVG for use inside Replay's own HTML (the hero emblem)."""
    data = base64.b64encode((ASSETS / f"{name}-on-{mode}.svg").read_bytes()).decode()
    return f"data:image/svg+xml;base64,{data}"


def accent(mode: str) -> str:
    return THEMES.get(mode, DARK)["theme.chartCategoricalColors"][0]


# Only Replay's own markup and keyed containers (.st-key-*) are styled here.
# Streamlit's internal element names are not used, so upgrades won't break it.
_CSS = """
<style>
.rp-hero { text-align: center; margin: 3rem 0 2rem; }
.rp-orb {
  width: 84px; height: 84px; margin: 0 auto 1.5rem; border-radius: 50%; display: grid; place-items: center;
  border: 1.5px solid var(--rp-accent);
  box-shadow: 0 0 40px -6px color-mix(in oklab, var(--rp-accent) 60%, transparent);
}
.rp-orb img { width: 38px; height: 38px; }
.rp-hero h1 { font-size: clamp(1.75rem, 1.2rem + 2.4vw, 2.5rem); letter-spacing: -0.02em; line-height: 1.15;
  text-wrap: balance; margin: 0 0 0.75rem; padding: 0; }
.rp-hero h1 span { color: var(--rp-accent); }
.rp-hero p { opacity: 0.7; margin: 0 auto; max-width: 32rem; text-wrap: balance; }

.rp-title { font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin: 0; }
.rp-model { display: inline-block; font-size: 0.8rem; opacity: 0.65; margin: 0; }

.st-key-suggest button { min-height: 3.25rem; padding-inline: 1.1rem; justify-content: flex-start; }
/* Sidebar rows: one left edge for group labels, chats and menu items */
:is(.st-key-chat_list, .st-key-side_menu) button {
  justify-content: flex-start; text-align: start; padding: 0.3rem 0.65rem; min-height: 2rem;
}
.st-key-chat_list button p { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
/* Streamlit pulls markdown blocks up by 1rem, so the label adds that back below itself */
.rp-group { font-size: 0.78rem; opacity: 0.6; margin: 0.9rem 0 calc(1rem + 0.3rem); padding-inline: 0.75rem; }

/* Exception to the rule above: Streamlit has no option for the sidebar toggle icon,
   so these rules name its two toggle buttons. If an upgrade renames them, Streamlit's
   default arrow comes back and nothing else breaks. */
:is([data-testid="stSidebarCollapseButton"], [data-testid="stExpandSidebarButton"]) [data-testid="stIconMaterial"] {
  display: inline-block; width: 20px; height: 20px; font-size: 0; background: currentColor;
  -webkit-mask: var(--rp-sidebar-icon) center / 20px 20px no-repeat; mask: var(--rp-sidebar-icon) center / 20px 20px no-repeat;
}
[data-testid="stSidebarCollapseButton"] { visibility: visible !important; } /* always visible, not only on hover */

.rp-typing { display: inline-flex; gap: 0.3rem; padding: 0.6rem 0; }
.rp-typing i { width: 0.45rem; height: 0.45rem; border-radius: 50%; background: currentColor; opacity: 0.35; }
@media (prefers-reduced-motion: no-preference) {
  .rp-typing i { animation: rp-pulse 1.1s ease-in-out infinite; }
  .rp-typing i:nth-child(2) { animation-delay: 0.15s; }
  .rp-typing i:nth-child(3) { animation-delay: 0.3s; }
}
@keyframes rp-pulse { 0%, 60%, 100% { opacity: 0.25; } 30% { opacity: 0.9; } }
</style>
"""


def inject_css(mode: str) -> None:
    sidebar_icon = base64.b64encode((ASSETS / "sidebar.svg").read_bytes()).decode()
    tokens = (f":root {{ --rp-accent: {accent(mode)}; "
              f'--rp-sidebar-icon: url("data:image/svg+xml;base64,{sidebar_icon}"); }}')
    if mode == "dark":
        # Streamlit draws primary-button text in white, which is unreadable on the cream
        # brand colour, so the two primary buttons get dark text in dark mode.
        tokens += " :is(.st-key-new_chat, .st-key-save_settings) button { color: #17171a; }"
    st.html(_CSS.replace("<style>", f"<style>{tokens}", 1))
