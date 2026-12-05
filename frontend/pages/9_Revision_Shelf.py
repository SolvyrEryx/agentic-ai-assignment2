"""Session-local saved notes, with a portable Markdown export."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from frontend.components import inject_global_styles, render_page_header, render_sidebar

st.set_page_config(
    page_title="Revision Shelf · ScholarDesk", page_icon=":material/bookmarks:", layout="wide"
)
inject_global_styles()
render_sidebar()
render_page_header(
    "Keep the ideas that matter.",
    "Your saved study notes, ready for the next revision session.",
    breadcrumb="Revision Shelf",
)
st.caption(
    "Session-only storage. Download your notes before closing the browser or restarting the app."
)
items = st.session_state.get("revision_shelf", [])
query = st.text_input("Find a saved note", placeholder="Search by chapter or document…")
if items:
    st.download_button(
        "Download revision notebook",
        "# ScholarDesk · Rahul J\n\n" + "\n\n---\n\n".join(item["markdown"] for item in items),
        file_name="ScholarDesk_Revision_Notebook.md",
        mime="text/markdown",
    )
    for item in reversed(items):
        if query.casefold() not in (item["title"] + " " + item["document"]).casefold():
            continue
        with st.container(border=True):
            st.subheader(item["title"])
            st.caption(item["document"])
            with st.expander("Read saved notes"):
                st.markdown(item["markdown"])
            if st.button("Remove bookmark", key=f"remove_{item['id']}"):
                st.session_state["revision_shelf"] = [b for b in items if b["id"] != item["id"]]
                st.rerun()
else:
    st.info("Open a generated chapter in Study Materials and choose Save to revision shelf.")
