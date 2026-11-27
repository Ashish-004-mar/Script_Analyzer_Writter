"""Shared, native Streamlit components for the two Aetheria workspaces."""

from pathlib import Path
import io

from docx import Document
import streamlit as st


# Streamlit exposes only light and dark in its native theme menu. The
# additional presets style the workspace surfaces and keep native widgets.
PALETTES = {
    "Coastal blue": ("#eef4fa", "#ffffff", "#e4edf7", "#163354", "#bacde0", "#235c95", "#172e49"),
    "Warm paper": ("#f7efe4", "#fffaf3", "#f1e7d9", "#453022", "#d9c7b5", "#85482c", "#392819"),
    "Lavender": ("#f4effa", "#fdfaff", "#ece4f6", "#392653", "#d5c5e6", "#694598", "#322144"),
    "Midnight": ("#121a28", "#192538", "#223149", "#eff4ff", "#425673", "#315c9e", "#101827"),
    "Mint": ("#eaf5ee", "#f8fffa", "#deefe5", "#173b2d", "#bad5c4", "#216749", "#18392d"),
    "Rose": ("#faeef0", "#fff8fa", "#f6e4e8", "#4c2534", "#e1bcc7", "#963d5e", "#422533"),
    "Slate": ("#1a1d23", "#242932", "#2e3540", "#f0f3f8", "#515e70", "#435c83", "#191d25"),
    "Aubergine": ("#231925", "#2e2233", "#3b2b43", "#faeffb", "#654d71", "#764387", "#26192b"),
}


def apply_appearance(theme):
    st.html("""
    <style>
    [data-testid="stMainBlockContainer"] {
        padding-top: 3.75rem;
        max-width: 90rem;
        padding-bottom: 2rem;
        padding-left: clamp(1rem, 3vw, 3rem);
        padding-right: clamp(1rem, 3vw, 3rem);
    }
    .st-key-studio_workspace { container-type: inline-size; }
    .st-key-studio_workspace [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        min-width: 0;
    }
    @container (width < 54rem) {
        .st-key-studio_workspace [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"]) {
            flex-direction: column;
        }
        .st-key-studio_workspace [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 0 1 auto;
            width: 100%;
        }
    }
    :is([data-testid="stMain"], [data-testid="stSidebar"]) :is(
        [data-testid="stElementContainer"], [data-testid="stMarkdownContainer"],
        [data-testid="stFileUploaderFileData"]
    ) {
        min-width: 0;
        max-width: 100%;
        overflow-wrap: anywhere;
    }
    [data-testid="stMain"] :is(img, video, iframe) { max-width: 100%; }
    [data-testid="stMain"] :is([data-testid="stMarkdownContainer"] table, pre) {
        max-width: 100%;
        overflow-x: auto;
    }
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] table { display: block; }
    [data-testid="stMain"] [data-testid="stMarkdownContainer"] :is(th, td) {
        min-width: 7rem;
        overflow-wrap: anywhere;
    }
    .st-key-story_reading { max-width: 57.5rem; }
    [data-testid="stFileUploaderDropzone"] {
        flex-wrap: wrap;
        gap: .5rem;
    }
    [data-testid="stFileUploaderDropzone"] [data-testid="stFileUploaderDropzoneInstructions"] {
        min-width: 0;
        overflow-wrap: anywhere;
    }
    @media (width < 40rem) {
        [data-testid="stMainBlockContainer"] { padding-inline: .75rem; }
        .st-key-studio_intro [data-testid="stHorizontalBlock"] { justify-content: flex-start; }
        .st-key-studio_export_actions [data-testid="stHorizontalBlock"] {
            flex-direction: column;
            align-items: stretch;
        }
        .st-key-studio_export_actions :is(
            [data-testid="stElementContainer"], button, [data-testid="stDownloadButton"] a
        ) { width: 100%; }
    }
    @media (pointer: coarse), (width < 48rem) {
        :is([data-testid="stMain"], [data-testid="stSidebar"], [data-testid="stHeader"])
        :is(button, summary, [data-testid="stPageLink"] a,
            [data-testid="stDownloadButton"] a, [data-baseweb="select"] > div,
            [data-baseweb="input"]) { min-height: 44px; }
        :is([data-testid="stSidebarHeader"], [data-testid="stHeader"]) button { min-width: 44px; }
        [data-testid="stMain"] [data-testid="stSlider"] [role="slider"]::before {
            content: "";
            position: absolute;
            inset: -13px;
        }
    }
    [data-testid="stSidebarContent"] { position: relative; }
    [data-testid="stSidebarHeader"] {
        position: absolute; inset: 0.55rem 0.65rem auto auto;
        min-height: 0; padding: 0; margin: 0; z-index: 2;
    }
    [data-testid="stSidebarUserContent"] { padding-top: 0.55rem !important; }
    [data-testid="stSidebar"] .st-key-sidebar_brand h3 {
        padding: 0 3rem 0 0; margin: 0; line-height: 2rem;
        font-family: Inter, "Segoe UI", system-ui, sans-serif;
        font-size: 1.45rem; font-weight: 750; letter-spacing: .115em;
        color: #f8fffc;
        text-shadow: 0 1px 0 #85a69a, 0 2px 0 #416358,
                     0 3px 4px rgba(0, 0, 0, .42);
    }
    [data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"] { gap: 0.5rem; }
    [data-testid="stAppViewContainer"] {
        font-family: Inter, "Segoe UI", system-ui, sans-serif;
    }
    [data-testid="stMain"] :is(p, label, textarea) { line-height: 1.55; }
    [data-testid="stMain"] :is(button, summary, textarea):focus-visible {
        outline: 2px solid var(--studio-accent, #157763);
        outline-offset: 2px;
    }
    [data-testid="stMain"] button {
        transition: filter 140ms ease, border-color 140ms ease;
    }
    [data-testid="stMain"] button:hover { filter: brightness(0.94); }
    :is(.st-key-writing_script_panel, .st-key-analysis_script_panel,
        .st-key-writing_settings, .st-key-analysis_settings) {
        padding: clamp(0.9rem, 1.35vw, 1.25rem);
        border-radius: 0.85rem;
    }
    :is(.st-key-writing_reference_panel, .st-key-analysis_reference_panel) {
        padding: 0.85rem;
        border-radius: 0.65rem;
    }
    .st-key-studio_intro {
        border-bottom: 1px solid var(--studio-border, rgba(127, 140, 136, .28));
        padding-bottom: 1rem;
    }
    :is(.st-key-writing_script_panel, .st-key-analysis_script_panel,
        .st-key-writing_settings, .st-key-analysis_settings) h3 {
        font-size: 1.1rem;
        padding-block: 0.1rem;
    }
    [data-testid="stFileUploaderDropzone"] { padding-block: 0.45rem; }
    [data-testid="stMain"] textarea { line-height: 1.55; }
    .st-key-sidebar_settings {
        border-top: 1px solid rgba(230,244,238,.18);
        padding-top: 1rem;
        margin-top: .65rem;
    }
    [data-testid="stSidebar"] .st-key-sidebar_guide {
        margin-top: .65rem; padding: 1rem; border-radius: 12px;
        border: 1px solid rgba(235,245,240,.22);
        background: rgba(235,245,240,.045);
    }
    [data-testid="stSidebar"] .st-key-sidebar_guide h3 {
        font-size: 1.05rem; padding: 0; margin: 0;
    }
    .st-key-sidebar_guide [class*="st-key-guide_step_"] {
        padding-top: .65rem; border-top: 1px solid rgba(235,245,240,.16);
    }
    .st-key-sidebar_guide [data-testid="stCaptionContainer"] p {
        font-size: .875rem; line-height: 1.5;
    }
    .st-key-studio_empty_result p { margin: 0; }
    .st-key-studio_intro h1 {
        font-size: clamp(1.8rem, 2.6vw, 2.45rem);
        letter-spacing: -0.035em;
        padding-block: 0 0.25rem;
    }
    </style>
    """)
    if theme not in PALETTES:
        return
    bg, card, field, ink, border, accent, sidebar = PALETTES[theme]
    st.html(f"""
    <style>
    [data-testid="stMain"] {{ --studio-border: {border}; --studio-accent: {accent}; }}
    [data-testid="stAppViewContainer"], [data-testid="stMain"],
    [data-testid="stHeader"] {{ background: {bg}; color: {ink}; }}
    [data-testid="stMain"] :is(h1,h2,h3,h4,p,label,summary,a),
    [data-testid="stMain"] [data-testid="stCaptionContainer"] p {{ color: {ink}; }}
    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stMain"] :is(.st-key-writing_script_panel, .st-key-analysis_script_panel,
        .st-key-writing_settings, .st-key-analysis_settings,
        .st-key-writing_reference_panel, .st-key-analysis_reference_panel) {{
        background: {card}; border-color: {border};
    }}
    [data-testid="stMain"] :is(textarea, [data-baseweb="textarea"],
        [data-baseweb="select"] > div, [data-testid="stFileUploaderDropzone"],
        details, th, td) {{
        background: {field}; color: {ink}; border-color: {border};
    }}
    [data-testid="stMain"] [data-testid="stFileUploaderDropzone"] :is(small, span) {{
        color: {ink};
    }}
    [data-testid="stMain"] [data-baseweb="textarea"] {{ overflow: hidden; }}
    [data-testid="stMain"] [data-baseweb="textarea"]:focus-within {{
        outline: 2px solid {accent}; outline-offset: 1px;
    }}
    [data-testid="stMain"] textarea::placeholder {{ color: {ink}; opacity: .78; }}
    [data-testid="stMain"] [data-testid="stSelectbox"] :is([role="group"], input) {{
        background: {field}; color: {ink}; border-color: {border};
    }}
    [data-testid="stMain"] [data-testid="stSelectbox"] [role="group"] {{
        border-radius: 0.65rem; overflow: hidden;
    }}
    [data-testid="stMain"] :is(button, [data-testid="stDownloadButton"] a) {{
        background: {card}; color: {ink}; border-color: {border};
    }}
    [data-testid="stMain"] button[data-testid="stBaseButton-primary"] {{
        background: {accent}; color: white; border-color: {accent};
    }}
    [data-testid="stMain"] button[data-testid="stBaseButton-primary"] p {{ color: white; }}
    [data-testid="stSidebar"] {{ background: {sidebar}; }}
    [data-testid="stSidebar"] :is(h3,p,label,summary,a) {{ color: #f3f6fa; }}
    [data-testid="stSidebar"] :is(input, [data-baseweb="select"] > div) {{
        background: color-mix(in srgb, {sidebar}, white 10%); color: #f3f6fa;
    }}
    [data-testid="stSidebar"] input::placeholder {{ color: #c6cdd8; }}
    [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"] {{
        border-color: color-mix(in srgb, {sidebar}, white 25%);
    }}
    </style>
    """)


def setup_page(page_title):
    if not st.session_state.get("_studio_shell", False):
        st.set_page_config(
            page_title=f"{page_title} · Aetheria Studio",
            page_icon=":material/auto_stories:",
            layout="wide",
            initial_sidebar_state="auto",
        )


def render_sidebar(active, force=False):
    if st.session_state.get("_studio_shell") and not force:
        return st.session_state.get("studio_api_key", "").strip()
    with st.sidebar:
        with st.container(key="sidebar_brand", gap=None):
            st.subheader("AETHERIA", icon=":material/auto_stories:", anchor=False)
        st.caption("WORKSPACE")
        if st.session_state.get("_studio_shell"):
            st.page_link("Script_Analyze.py", label="Script localization", icon=":material/translate:")
            st.page_link("Script_Writting.py", label="Writing studio", icon=":material/edit_note:")
        else:
            st.markdown("**Script localization**" if active == "analyze" else "**Writing studio**")
        with st.container(key="sidebar_settings"):
            st.caption("SETTINGS")
            theme = st.selectbox("Appearance", ("Studio", *PALETTES), key="studio_appearance")
            api_key = st.text_input(
                "Gemini API key", type="password", key="studio_api_key",
                placeholder="Paste your API key",
                help="Use a Google AI Studio API key to run analysis or generate narration.",
            )
            if api_key.strip():
                st.badge("Key added", icon=":material/key:", color="green")
            st.caption("Your key stays in this session. Submitted text is sent to Google Gemini for processing.")
        steps = (
            [("Prepare the draft", "Paste a scene or import a TXT or Word document."),
             ("Set the voice", "Choose a language and word target. Add character notes if needed."),
             ("Review and export", "Check the narration and download your final draft.")]
            if active == "write" else
            [("Choose a chapter", "Paste your source text or import a TXT or Word document."),
             ("Match existing names", "Add a glossary to reuse established translations."),
             ("Review and export", "Check the suggested names and download the glossary.")]
        )
        with st.container(key="sidebar_guide", border=True, gap="small"):
            st.subheader("Writing guide" if active == "write" else "Localization guide",
                         icon=":material/menu_book:", anchor=False)
            for number, (title, detail) in enumerate(steps, 1):
                with st.container(key=f"guide_step_{number}", gap=None):
                    st.markdown(f"**{number}. {title}**")
                    st.caption(detail)
    apply_appearance(theme)
    return api_key.strip()


def render_header(title, description, *, example, example_key):
    with st.container(key="studio_intro", gap=None):
        with st.container(horizontal=True, horizontal_alignment="distribute",
                          vertical_alignment="center", gap="small"):
            st.title(title, anchor=False, width="content")
            st.button("Try an example", icon=":material/lightbulb:",
                      on_click=example, key=example_key)
        st.caption(description)


def read_document(uploaded_file):
    """Read UTF-8 text and Word paragraphs/tables without mutating file position."""
    data = uploaded_file.getvalue()
    if Path(uploaded_file.name).suffix.lower() == ".docx":
        document = Document(io.BytesIO(data))
        blocks = []
        # Preserve the order of prose and tables in reference documents.
        for block in document.iter_inner_content():
            if hasattr(block, "rows"):
                blocks.extend(" | ".join(cell.text for cell in row.cells) for row in block.rows)
            else:
                blocks.append(block.text)
        return "\n".join(blocks)
    return data.decode("utf-8-sig")


def _import_document(key):
    file = st.session_state.get(f"{key}_upload")
    st.session_state.pop(f"{key}_error", None)
    if file is None:
        return  # Removing an attachment keeps any edits made to its text.
    try:
        content = read_document(file)
        if not content.strip():
            st.session_state[f"{key}_error"] = "This document has no readable text. Paste the text below or choose another file."
            return
        st.session_state[f"{key}_text"] = content
    except Exception:
        # Do not expose raw parsing errors or document internals to the interface.
        st.session_state[f"{key}_error"] = "We couldn’t read this file. Use a UTF-8 TXT file or a valid Word (.docx) document. Your previous text is unchanged."


def input_panel(title, description, key, required=False, height=216):
    with st.container(border=True, key=f"{key}_panel", gap="small"):
        with st.container(horizontal=True, horizontal_alignment="distribute",
                          vertical_alignment="center", gap="small"):
            st.subheader(title, anchor=False)
            st.badge("Required" if required else "Optional",
                     color="green" if required else "gray")
        with st.expander("Import a document", icon=":material/upload_file:"):
            st.file_uploader(
                f"Import {title.lower()}", type=["txt", "docx"], key=f"{key}_upload",
                on_change=_import_document, args=(key,), label_visibility="collapsed",
                max_upload_size=10,
            )
        if st.session_state.get(f"{key}_error"):
            st.error(st.session_state[f"{key}_error"], icon=":material/error:")
        content = st.text_area(
            f"{title} text", key=f"{key}_text", height=height,
            label_visibility="collapsed", placeholder=description,
        )
        st.caption(f"{len(content.split()):,} words · {len(content):,} characters")
        return content.strip()


def empty_result(description):
    with st.container(key="studio_empty_result", gap=None):
        st.caption(f":material/description: {description}")
