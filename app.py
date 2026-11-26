"""Run both tools: python -m streamlit run app.py."""

import streamlit as st
from studio_ui import render_sidebar

st.set_page_config(
    page_title="Aetheria Studio", page_icon=":material/auto_stories:",
    layout="wide", initial_sidebar_state="auto",
)
st.session_state._studio_shell = True

# Preserve page-specific editor values when moving between the two studios.
for key in ("analysis_script_text", "analysis_reference_text", "writing_script_text",
            "writing_reference_text", "writing_language", "writing_expansion"):
    if key in st.session_state:
        st.session_state[key] = st.session_state[key]

page = st.navigation([
    st.Page("Script_Analyze.py", title="Script localization", icon=":material/translate:", default=True),
    st.Page("Script_Writting.py", title="Writing studio", icon=":material/edit_note:", url_path="writing"),
], position="hidden")
render_sidebar("write" if page.url_path == "writing" else "analyze", force=True)
page.run()
