from __future__ import annotations

import json

import streamlit as st

from src.ai.client import get_client, load_ai_config
from src.ai.resume import generate_resume_markdown, refine_resume_with_prompt
from src.models.schema import CandidateProfile, EducationItem, ExperienceItem, ProjectItem
from src.pdf.exporter import build_resume_pdf_bytes
from src.ui.components import app_header, section_title
from src.ui.profile_editor import _coerce_resume_markdown, render_profile_editor, render_resume_preview
from src.utils.state import KEYS, ensure_state, reset_all


st.set_page_config(
    page_title="AI Career & CV Builder",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    ensure_state()

    app_header()
    st.write("")

    with st.sidebar:
        st.markdown("### Controls")
        if st.button("Reset everything", use_container_width=True):
            reset_all()
            st.rerun()

        st.markdown("### AI settings")
        target_role = st.text_input("Target role", value="Data Analyst")
        seniority = st.selectbox("Seniority", ["Intern / Junior", "Mid", "Senior"], index=0)
        style = st.selectbox("Style", ["Modern (concise)", "More detailed"], index=0)
        language = st.selectbox("Language", ["English", "French"], index=0)
        st.caption("Tip: keep the CV ATS-friendly for best matching.")

        st.markdown("### Debug")
        with st.expander("Show profile JSON"):
            st.code(json.dumps(st.session_state[KEYS.profile].model_dump(), indent=2), language="json")

    tab1, tab2, tab3 = st.tabs(["1) Build CV", "2) Chat refine", "3) Export PDF"])

    with tab1:
        left, right = st.columns([1.1, 0.9], gap="large")
        with left:
            profile: CandidateProfile = st.session_state[KEYS.profile]
            st.session_state[KEYS.profile] = render_profile_editor(profile)

            st.write("")
            cta1, cta2 = st.columns([1, 1])
            with cta1:
                gen = st.button("Generate CV with GPT‑4o", type="primary", use_container_width=True)
            with cta2:
                quick_template = st.button("Use a quick sample profile", use_container_width=True)

            if quick_template:
                st.session_state[KEYS.profile] = CandidateProfile(
                    full_name="malek abidi",
                    headline="Data Analyst | Python | SQL | Power BI",
                    email="malekabidi123@email.com",
                    phone="+216 XX XXX XXX",
                    location="Tunis, Tunisia",
                    links=["linkedin.com/in/malek", "github.com/malek"],
                    summary="Aspiring Software Engineer specialized in AI-driven automation and structured data processing. Proficient in integrating LLMs with robust software architectures using Python, Pydantic, and modern API orchestration. Focused on building reliable, production-ready systems that bridge the gap between Generative AI and traditional engineering principles",
                    skills=["Python","IA", "SQL", "Power BI", "Pandas", "Machine Learning", "Streamlit"],
                    experience=[
                        ExperienceItem(
                            title="IA Intern",
                            company="Company X",
                            location="Tunis",
                            start="2025-06",
                            end="2025-08",
                            bullets=[
                                "Built Power BI dashboards for KPI tracking, reducing weekly reporting time by 30%.",
                                "Automated data cleaning with Python (Pandas), improving data quality checks.",
                            ],
                        )
                    ],
                    education=[
                        EducationItem(
                            degree="BSc in Computer Science",
                            school="University Y",
                            location="Tunis",
                            start="2023",
                            end="2026",
                            details=["Relevant coursework: Data Mining, Databases, ML"],
                        )
                    ],
                    projects=[
                        ProjectItem(
                            name="AI Career & CV Builder",
                            tech=["Streamlit", "GPT‑4o", "Python"],
                            bullets=[
                                "Generated ATS-friendly resumes from structured user input.",
                                "Added JD matching score and refinement chat loop.",
                            ],
                        )
                    ],
                    languages=["Arabic", "French", "English"],
                )
                st.success("Sample profile loaded. You can edit it now.")
                st.rerun()

            if gen:
                try:
                    cfg = load_ai_config()
                except RuntimeError as e:
                    st.error(str(e))
                    st.info("Create a `.env` file (not `.env.example`) or set Streamlit secrets, then try again.")
                    st.stop()
                client = get_client(cfg)
                with st.spinner("Generating CV…"):
                    res = generate_resume_markdown(
                        client=client,
                        model=cfg.model,
                        profile=st.session_state[KEYS.profile],
                        target_role=target_role,
                        seniority=seniority,
                        style=style,
                        language=language,
                    )
                st.session_state[KEYS.resume] = res
                st.success("CV generated.")
                st.rerun()

        with right:
            section_title("Preview", "Editable via the chat refinement tab.")
            render_resume_preview(st.session_state[KEYS.resume].markdown)

    with tab2:
        section_title("Refine your CV with chat", "Example: “Make it more data-oriented and add measurable impact.”")
        if not st.session_state[KEYS.resume].markdown.strip():
            st.warning("Generate a CV first in the Build CV tab.")
        else:
            prompt = st.chat_input("Ask for a refinement…")
            if prompt:
                try:
                    cfg = load_ai_config()
                except RuntimeError as e:
                    st.error(str(e))
                    st.info("Create a `.env` file (not `.env.example`) or set Streamlit secrets, then try again.")
                    st.stop()
                client = get_client(cfg)

                st.session_state[KEYS.chat].append({"role": "user", "content": prompt})
                with st.spinner("Refining…"):
                    updated = refine_resume_with_prompt(
                        client=client,
                        model=cfg.model,
                        current_markdown=st.session_state[KEYS.resume].markdown,
                        user_prompt=prompt,
                    )
                st.session_state[KEYS.resume].markdown = updated
                st.session_state[KEYS.chat].append({"role": "assistant", "content": "Updated the CV."})
                st.rerun()

            for msg in st.session_state[KEYS.chat]:
                with st.chat_message(msg["role"]):
                    st.write(msg["content"])

            st.write("")
            section_title("Current CV")
            render_resume_preview(st.session_state[KEYS.resume].markdown)

    with tab3:
        section_title("Export", "Download a clean PDF version of the current CV.")
        md = _coerce_resume_markdown(st.session_state[KEYS.resume].markdown)
        if not md.strip():
            st.warning("Generate a CV first.")
        else:
            col1, col2 = st.columns([1, 1])
            with col1:
                st.text_input("PDF filename", value="resume.pdf", key="pdf_filename")
                st.caption("PDF output is optimized for a simple, ATS-friendly layout.")
            with col2:
                st.write("")
                st.write("")
                if st.button("Build PDF", type="primary", use_container_width=True):
                    with st.spinner("Building PDF…"):
                        pdf_bytes = build_resume_pdf_bytes(resume_markdown=md, title="Resume")
                    st.session_state["pdf_bytes"] = pdf_bytes
                    st.success("PDF ready to download.")

            if "pdf_bytes" in st.session_state:
                st.download_button(
                    "Download PDF",
                    data=st.session_state["pdf_bytes"],
                    file_name=st.session_state.get("pdf_filename", "resume.pdf"),
                    mime="application/pdf",
                    use_container_width=True,
                )


if __name__ == "__main__":
    main()

