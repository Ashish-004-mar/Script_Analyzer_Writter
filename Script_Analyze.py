"""Script localization workspace for Aetheria Studio."""

import re
import streamlit as st
from google import genai
from studio_ui import (setup_page, render_sidebar, render_header,
                       input_panel, empty_result)

setup_page("Script localization")
st.session_state.setdefault("analysis_result", None)

MAPPING_PROMPT = """
💎 **ROLE:** You are "AETHERIA," the Advanced Script Localizer.
Your goal is to map entities with **0% Duplication** using a 3-Step Verification Process.

**LOGIC PROCESS:**
1. **Check Reference:** If a name exists in 'Reference Data', use it EXACTLY.
2. **Generate New:** If not found, create a NEW Indian Name.
3. **Collision Check:** Ensure the new name is NOT in 'Reference Data'.

**OUTPUT FORMAT (Markdown Tables Only):**
You MUST provide columns for Description and Status so the user understands the context.

### 🧑‍🤝‍🧑 Characters (पात्र)
| Original Name (Eng + Hindi) | Final Indian Name (Eng + Hindi) | Cinematic Description (Hinglish) | Ref Status |
|---|---|---|---|
| Lin Dong (लिन डोंग) | Arjun Verma (अर्जुन वर्मा) | Clan ka main genius hero | ✅ Found |
| Lin Hong (लिन होंग) | Vihaan Verma (विहान वर्मा) | Arjun ka rival | 🆕 New |

*(Create similar tables for Places, Techniques, Items, Terms)*

**📚 MEMORY (BLOCKED NAMES):**
{reference_data}

**📜 FRESH SCRIPT:**
{script_text}
"""


def clean_table_for_download(text):
    """Export name pairs as valid, reusable two-column Markdown tables."""
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            lines.append("\n" + stripped)
        elif stripped.startswith("|"):
            parts = [part.strip() for part in stripped.strip("|").split("|")]
            if len(parts) < 2 or all(re.fullmatch(r"[: \-]+", part) for part in parts):
                continue
            if "Original Name" in parts[0] and "Final Indian Name" in parts[1]:
                lines.extend(["| Original Name (Eng + Hindi) | Final Indian Name (Eng + Hindi) |", "| --- | --- |"])
            else:
                lines.append(f"| {parts[0]} | {parts[1]} |")
    return "\n".join(lines)


def load_example():
    st.session_state.analysis_script_text = (
        "Lin Dong entered Qingyang Town as the sun set behind the mountains. "
        "His rival, Lin Hong, was waiting at the Iron Wood Manor. "
        "With one Spirit Stone left, Lin Dong had to master the Cloud Step "
        "before the clan tournament began."
    )
    st.session_state.analysis_reference_text = (
        "Lin Dong → Arjun Verma\nQingyang Town → Surajpur\n"
        "Spirit Stone → Urja Crystal"
    )


def clear_results():
    st.session_state.analysis_result = None


api_key = render_sidebar("analyze")
render_header(
    "Script localization",
    "Create a glossary of localized names and terms for your script.",
    example=load_example, example_key="analysis_example",
)

with st.container(key="studio_workspace"):
    source_col, controls_col = st.columns([2.35, 1], gap="medium")
    with source_col:
        script_content = input_panel(
            "Source script", "Paste the chapter or scene you want to localize.",
            key="analysis_script", required=True, height=248,
        )
    with controls_col:
        with st.container(border=True, key="analysis_settings", gap="small"):
            st.subheader("Localization", anchor=False)
            st.caption("Map characters, places, and story terms to an Indian setting.")
            reference_content = input_panel(
                "Reference glossary", "Add existing names and translations for consistency.",
                key="analysis_reference", height=112,
            )
            analyze = st.button(
                "Analyze script", type="primary", icon=":material/auto_awesome:",
                width="stretch", key="analyze_script",
            )

if analyze:
    if not script_content:
        st.warning("Add a source script to get started. Paste your text or upload a TXT or DOCX file.")
    elif not api_key:
        st.warning("Add your Gemini API key in the sidebar to analyze your script.")
    else:
        status = st.status("Localizing your story…", expanded=True)
        status.write("Reading the script and checking your reference glossary.")
        preview = st.empty()
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content_stream(
                model="gemini-2.5-flash",
                contents=MAPPING_PROMPT.format(
                    reference_data=reference_content or "No reference provided.",
                    script_text=script_content,
                ),
            )
            status.write("Building consistent names for your story’s world.")
            full_response = ""
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    preview.markdown(full_response)
            if not full_response.strip():
                raise ValueError("The model returned no text. Try a different passage.")
            st.session_state.analysis_result = full_response
            status.update(label="Your localization is ready", state="complete", expanded=False)
            st.rerun()
        except Exception as exc:
            status.update(label="Analysis could not be completed", state="error", expanded=False)
            preview.empty()
            st.error("Please check your API key and connection, then try again. Your source text is still here.")
            with st.expander("Request details"):
                st.text(str(exc))

if st.session_state.analysis_result:
    result = st.session_state.analysis_result
    with st.container(border=True, key="analysis_output"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.subheader("Your localized story world", anchor=False)
            st.badge("Ready to review", icon=":material/check_circle:", color="green")
        st.caption("Review the suggested names and descriptions before adding them to your project.")
        st.markdown(result)
        st.subheader("Export your glossary", anchor=False)
        st.caption("A clean list of original and localized names, ready to reuse as a reference.")
        download_text = clean_table_for_download(result)
        with st.container(horizontal=True, key="studio_export_actions", gap="small"):
            st.download_button("Download Markdown", data=download_text,
                               file_name="Aetheria_Localization_Matrix.md", mime="text/markdown",
                               icon=":material/download:")
            st.download_button("Download text", data=download_text,
                               file_name="Aetheria_Localization_Matrix.txt", mime="text/plain",
                               icon=":material/description:")
            st.button("Clear results", on_click=clear_results, icon=":material/restart_alt:")
else:
    empty_result("Your localization results will appear here after analysis.")
