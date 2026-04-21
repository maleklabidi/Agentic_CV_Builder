# AI Career & CV Builder (Mini‑Projet)

Streamlit app that:
- Collects professional details (skills, experience, education)
- Uses GPT‑4o to generate a structured, professional CV
- Lets users refine the CV via interactive chat prompts
- Computes a job-description matching score (0–100%) + actionable suggestions
- Exports the final CV as a clean PDF

## Quick start

1) Create & activate a virtual environment

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

2) Install dependencies

```bash
pip install -r requirements.txt
```

3) Configure API key (OpenAI or GitHub Models)

Option A — OpenAI:
- Set `OPENAI_API_KEY`

Option B — GitHub Models:
- Set `GITHUB_TOKEN`
- Set `GITHUB_MODELS_ENDPOINT` (optional; defaults to `https://models.inference.ai.azure.com`)

Create a `.env` file (see `.env.example`).

4) Run the app

```bash
streamlit run app.py
```

## Notes
- The app stores the working profile, generated CV, and chat messages in `st.session_state`.
- CV generation and refinement outputs are **Markdown** (easy to render + export).

