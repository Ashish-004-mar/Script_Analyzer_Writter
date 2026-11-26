# Aetheria Studio

Aetheria Studio is a Streamlit app for localizing scripts and turning story drafts into cinematic narration. Both tools use Google Gemini (`gemini-2.5-flash`).

## What you can do

| Tool | Purpose |
| --- | --- |
| **Script localization** | Identify names in a script and generate an original-to-localized name mapping. Add a reference glossary to keep names consistent across scripts. |
| **Writing studio** | Expand a story into narration. Choose a language style and an approximate word count to add, and optionally supply reference material. |

Paste text or import a `.txt` or `.docx` file. Both tools stream their output and offer Markdown and plain text downloads.

## Run locally

You’ll need Git, Python 3.12, and a [Gemini API key](https://aistudio.google.com/apikey).

```sh
git clone https://github.com/Ashish-004-mar/Script_Analyzer_-_Writter.git
cd Script_Analyzer_-_Writter
python -m venv .venv
```

Activate the virtual environment in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux, use `source .venv/bin/activate`. Then install the dependencies and launch the app:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501), enter your Gemini API key in the sidebar, and select a tool. When you run either tool, the app sends the script and any reference text to Gemini.

## Project layout

| File | Role |
| --- | --- |
| `app.py` | App entry point and navigation |
| `Script_Analyze.py` | Localization prompts, workflow, and exports |
| `Script_Writting.py` | Narration prompts, workflow, and exports |
| `studio_ui.py` | Shared interface and file import helpers |
| `.streamlit/config.toml` | Streamlit theme and server settings |
| `requirements.txt` | Pinned Python dependencies |
