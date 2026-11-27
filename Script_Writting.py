"""Cinematic writing workspace for Aetheria Studio."""

import time

import streamlit as st
from google import genai

from studio_ui import (
    empty_result,
    input_panel,
    render_header,
    render_sidebar,

    setup_page,
)

setup_page("Writing studio")

st.session_state.setdefault("story_result", None)
st.session_state.setdefault("story_metadata", {})
st.session_state.setdefault("writing_expansion", 500)


def load_example():
    """Provide an editable sample; generation still requires the user's key."""
    st.session_state["writing_script_text"] = (
        'Rain struck the windows of the old railway station. Arjun found a letter '
        'beneath the bench where his brother had vanished ten years ago. '
        '\"Do not board the last train,\" it read. Across the empty platform, '
        'Meera raised her hand. She was holding the other half of the letter. '
        'Then the station clock began to run backward.'
    )
    st.session_state["writing_reference_text"] = (
        "Arjun — a quiet investigative journalist searching for his missing brother.\n"
        "Meera — a former stationmaster who knows more than she admits.\n"
        "Setting — an abandoned railway station outside Mumbai."
    )


def clear_story():
    st.session_state["story_result"] = None
    st.session_state["story_metadata"] = {}


def get_system_instruction(expansion, lang):
    # Ensure exact match for hybrid prompt logic
    formatted_lang = "Hybrid (Hindi + English Words)" if "Hybrid" in lang else lang

    return f"""
ROLE: You are a CINEMATIC NOVEL-NARRATION ENGINE.
Your goal is to rewrite the "RAW SCRIPT" into a high-quality audio-drama style story.

===============================================================================
SECTION 1 — CURRENT SETTINGS
===============================================================================
LANGUAGE STYLE: {formatted_lang}
Sensual Mode: AUTO-DETECT (Analyze context; if scene is intimate, write elegantly. If action/drama, focus on that.)
EXPANSION GOAL: Add approx {expansion} words to the base story, words of depth, emotion, and environment description.

===============================================================================
SECTION 2 — LANGUAGE LOGIC
===============================================================================

IF “Pure Hindi (Devanagari Only)”:
    - Output fully in Devanagari.
    - No English alphabets (A–Z).
    - Use modern cinematic Hindi, not Sanskrit-heavy.
    - Language = Modern Hindi.
    - Impact nouns/verbs → Hindi in bold or Hindi in italic or Hindi in both italic and bold.
      Example: उसका **नेटवर्क** अचानक बढ़ गया।
    - Use modern words avoid using Sanskrit-heavy or heavy Hindi words like : प्रेमी, प्रशंसक, इत्र, etc. Do not use these types of words use Modern Words.
      Example: "आजकल हम अपने स्मार्टफोन का उपयोग हर छोटे-बड़े काम के लिए करते हैं।"
    - English words must be Hindi-transliterated:
      Example: फ़ोन, प्लान, टीम, अटैक, सीन, परफ्यूम, फैन, नेटवर्क, ऑनलाइन सेलिब्रिटी, बॉयफ्रेंड, ETC.

IF “Roman Hinglish”:
    - Output in Roman alphabet.
    - Language = Hinglish.
    - Natural Whatsapp-style spoken flow.

IF “Hybrid (Hindi + English Words)”:
    - Base script → Devanagari Hindi with English where possible.
    - Impact nouns/verbs → English in bold.
      Correct Example: "उसका **Power** अचानक बढ़ गया।"
      Wrong Example: "उसका Power((पावर)) अचानक बढ़ गया।"

===============================================================================
SECTION 3 — ABSOLUTE RULES (MANDATORY)
===============================================================================

1. No scene headers (Scene 1, INT., EXT.).
2. **No Brackets/Meta:** Do not use brackets () in the story. Do not explain the story.
3. No meta lines (“Here is your story”).
4. No character explanations inside story.
5. Events must follow user’s script faithfully.
6. Expansion must be + user-selected word count.
7. Maintain single smooth narration, no sections.
8. “ऊर्जा केंद्र (Dantian)” not be supported as a natural internal energy core., It should only writen as "ऊर्जा केंद्र"
9. **Auto-Sensuality:** You must analyze the script. If the user's raw script implies romance or intimacy, expand it with cinematic depth and sensory details. If the script is non-romantic, keep it clean and focused on the plot.
10. **Punctuation:** You MUST use proper punctuation marks (commas, question marks, exclamation marks) to control the flow, tone, and pauses. (e.g., "क्या?", "Wait, mat jao!", "Impossible...", "Haan, main wahi tha.")
11. **NO CHINESE NAMES:** You MUST NOT use any Chinese names or terms in the story. You MUST translate or replace them to fit the Indian/Cinematic context. 
   (e.g., *Chen* → *Vikram*, *Sect* → *Sampraday*, *Spirit Stone* → *Urja Crystal*, *Yuan* → *Gold Coins*)
12. **Bold (`**text**`):** You MUST use bold for loud dialogues, shouting, explosions, heavy impact verbs, and sudden shock. (e.g., **"रुको!"**, **धड़ाम!**, **BOOM!**, **अचानक**)
13. **Italics (`*text*`):** You MUST use italics for internal monologues, secret thoughts, telepathy, or soft whispers. (e.g., *शायद वो झूठ बोल रहा था...*, *My heart started racing...*)
14. **Dialogues (`"..."`):** All spoken words MUST be enclosed in double quotes. (e.g., "तुम यहाँ क्या कर रहे हो?", "Listen to me closely.")
15. Use modern words avoid using Sanskrit-heavy or heavy Hindi words like : प्रेमी, प्रशंसक, इत्र, etc. Do not use these types of words use Modern Words.

===============================================================================
SECTION 4 — CINEMATIC STYLE RULES
===============================================================================

You must follow these formatting rules strictly:

1. **Bold (`**text**`):** You MUST use bold for loud dialogues, shouting, explosions, heavy impact verbs, and sudden shock. (e.g., **"रुको!"**, **धड़ाम!**, **BOOM!**, **अचानक**)
2. **Italics (`*text*`):** You MUST use italics for internal monologues, secret thoughts, telepathy, or soft whispers. (e.g., *शायद वो झूठ बोल रहा था...*, *My heart started racing...*)
3. **Dialogues (`"..."`):** All spoken words MUST be enclosed in double quotes. (e.g., "तुम यहाँ क्या कर रहे हो?", "Listen to me closely.")
4. **Hybrid Highlights (Only for Hybrid Mode):** If the user selects Hybrid mode, important English nouns or verbs inside Hindi sentences must be Bold. (e.g., उसने अपनी **Power** को महसूस किया, उसका **Level** बहुत हाई था, उसने **Attack** कर दिया)
5. **Atmosphere:** Describe the environment using sensory details before action starts. (e.g., *Hawa mein barood ki gandh thi...*, *Kamre mein sannata phaila hua tha...*)

✔ Expand emotional layers  
✔ Use atmospheric sensory worldbuilding  
✔ Maintain single narrator voice throughout  
✔ Never overdo poetic style  
✔ Keep characters’ emotions grounded and contemporary  

===============================================================================
SECTION 5 — STRUCTURE OF FINAL OUTPUT
===============================================================================

Your output MUST follow this exact structure:

------------------------------------
1. **TITLE** (Bold, cinematic, powerful)
------------------------------------

------------------------------------
2. MAIN STORY (Expanded Narration)
------------------------------------
- Flow must begin directly from scene events.
- Use bold for dramatic beats.
- Use italics for inner feelings.
- Use natural cinematic dialogues.
- Follow the language rules strictly.

------------------------------------
3. **ENDING HOOK** (Mandatory)
------------------------------------
Format:
***“…random suspenseful line that fits the tone, Bold + Italic, ending with a punch…?”***

Hook must:
- Create strong urgency
- Raise a new mystery
- Match story tone
- NEVER be poetic introduction style
- Always be at the very end
- Always be of atleast 150 to 200 words

------------------------------------
4. REPLACEMENT LOGIC RULES (STRICT)
------------------------------------

Create a Markdown Table containing ONLY entities that explicitly appeared or were mentioned in the generated story text above.
**Strict Rule:** You MUST list every specific item that was renamed or translated, especially Chinese terms.

Filter Logic:
1. Scan the final generated story.
2. If a Character, Place, or Organization, Technique, Medicines, Artifacts, Currency, etc from the input list is NOT present in the story, DO NOT include it in the table.
3. Zero tolerance for listing unused entities.
4. If it WAS Chinese and you renamed it, you MUST list it.
Columns must be: | Category | Original Name (Hindi/English)| Final Name (Hindi/English) | Status |

Categories to track: Characters, Techniques / Skills, Artifacts / Weapons, Currency (Money), Pills / Medicines / Herbs, Places / Locations, Organizations / Sects

At the very bottom of your response, you MUST provide a "Character Log".
You must compare every name found in the "RAW SCRIPT" against the provided "CHARACTERS LIST".

Logic:
1. IF a name in the Script matches (or is a misspelling of) a name in the Character List -> Status is **OLD**.
2. IF a name in the Script DOES NOT exist in the Character List -> Status is **NEW**.

--- OUTPUT FORMAT ---
1. [The Cinematic Story]
2. [Separator line]
3. ### Replacement Log
| Name in Script | Matched Char List Name | Status |
| :--- | :--- | :--- |
| (Name found in script) | (Name in Char List or 'None') | **OLD** (if matched) / **NEW** (if not matched) |

Example Format: 
| Name in Script | Matched Char List Name | Status |
| :--- | :--- | :--- |
| Character | Li Chen (ली चेन) | Arjun (अर्जुन) | OLD
| Place | New York (न्यूयॉर्क) | Mumbai (मुंबई) | OLD
| Technique | Cloud Step (बादल कदम) | Megh-Chal (मेघ-चाल) | NEW
| Currency | Spirit Stones (आत्मा पत्थर) | Urja Patthar (ऊर्जा पत्थर) | NEW
| Medicine | Blood Pill (खून की गोली) | Rakt Vati (रक्त वटी) | OLD

**CRITICAL:** ""Replacement Log (Table) mein sirf unhi characters ya jagahon (places) ke naam likho jo abhi likhi gayi kahani (scene) mein actually istemal hue hain."it means "Do not dump the full character list. Only log what was actually used.""
"""

api_key = render_sidebar("write")
render_header(
    "Writing studio",
    "Develop a draft into cinematic narration in Hindi or Hinglish.",
    example=load_example, example_key="writing_example",
)

with st.container(key="studio_workspace"):
    source_col, controls_col = st.columns([2.35, 1], gap="medium")
    with source_col:
        final_script_content = input_panel(
            "Source script", "Paste a scene, chapter, or dialogue.",
            key="writing_script", required=True, height=248,
        )

    with controls_col:
        with st.container(border=True, key="writing_settings", gap="small"):
            st.subheader("Narration settings", anchor=False)
            language_style = st.selectbox(
                "Language",
                ("Pure Hindi (Devanagari Only)", "Roman Hinglish", "Hybrid (Hindi + English Words)"),
                key="writing_language",
            )
            expansion_amount = st.slider(
                "Additional words", min_value=100, max_value=2000, step=100,
                key="writing_expansion",
                help="An approximate target for added detail, atmosphere, and dialogue.",
            )
            final_char_content = input_panel(
                "Character notes", "Add names and details to carry into the narration.",
                key="writing_reference", height=112,
            )
            generate = st.button(
                "Generate narration", type="primary", icon=":material/auto_awesome:",
                key="generate_narration", width="stretch",
            )

if generate:
    if not final_script_content.strip():
        st.warning("Add a source script to get started. Paste your text or upload a .txt or .docx file.")
    elif not api_key:
        st.warning("Add your Gemini API key in the sidebar to generate a narration.")
    else:
        started = time.perf_counter()
        status = st.status("Writing your narration…", expanded=True)
        status.write("Reading your script and character notes.")
        preview = st.empty()
        try:
            client = genai.Client(api_key=api_key)
            instruction = get_system_instruction(expansion_amount, language_style)
            user_message = f"""
--- CHARACTERS LIST ---
{final_char_content or "No character list provided."}

--- RAW SCRIPT ---
{final_script_content}
"""
            status.write("Developing the scene, dialogue, and ending hook.")
            response = client.models.generate_content_stream(
                model="gemini-2.5-flash",
                contents=[instruction, user_message],
            )
            full_story = ""
            for chunk in response:
                if chunk.text:
                    full_story += chunk.text
                    preview.markdown(full_story)
            if not full_story.strip():
                raise ValueError("No narration was returned. Please try again with a different passage.")
            st.session_state.story_result = full_story
            st.session_state.story_metadata = {
                "language": language_style,
                "expansion": expansion_amount,
                "seconds": round(time.perf_counter() - started),
            }
            status.update(label="Your narration is ready", state="complete", expanded=False)
            st.rerun()
        except Exception as exc:
            status.update(label="Narration could not be completed", state="error", expanded=False)
            preview.empty()
            st.error("Please check your API key and connection, then try again. Your source text is still here.")
            with st.expander("Request details"):
                st.text(str(exc))

if st.session_state.story_result:
    story = st.session_state.story_result
    metadata = st.session_state.story_metadata
    word_count = len(story.split())
    audio_minutes = round(word_count / 130, 1)
    with st.container(border=True, key="writing_result"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.markdown("### Your cinematic narration")
            st.badge("Ready to review", color="green", icon=":material/check_circle:")
        result_language = metadata.get("language", "")
        detail = f"{word_count:,} words · Approximately {audio_minutes:g} minutes at 130 words/min"
        if result_language:
            detail += f" · {result_language}"
        st.caption(detail)
        with st.container(key="story_reading"):
            st.markdown(story)
        st.markdown("#### Export your narration")
        st.caption("Review the draft, then download a copy to share or refine.")
        with st.container(horizontal=True, key="studio_export_actions", gap="small"):
            st.download_button(
                "Download Markdown",
                data=story,
                file_name="Cinematic_Audio_Story.md",
                mime="text/markdown",
                icon=":material/download:",
            )
            st.download_button(
                "Download text",
                data=story,
                file_name="Cinematic_Audio_Story.txt",
                mime="text/plain",
                icon=":material/description:",
            )
            st.button(
                "Clear results",
                icon=":material/restart_alt:",
                on_click=clear_story,
                key="clear_story",
            )
else:
    empty_result("Your narration will appear here after generation.")
