from __future__ import annotations

import json
from typing import Callable, TypeVar

import streamlit as st

from src.models.schema import CandidateProfile, EducationItem, ExperienceItem, ProjectItem
from src.ui.components import section_title


def _coerce_resume_markdown(text: str) -> str:
    """
    If an earlier run stored the full JSON response as text, extract the `markdown` field.
    This makes the UI/PDF resilient even if older session_state contains raw JSON.
    """
    t = (text or "").strip()
    if not t.startswith("{") or '"markdown"' not in t:
        return t
    try:
        data = json.loads(t)
        if isinstance(data, dict) and isinstance(data.get("markdown"), str):
            return data["markdown"].strip()
    except Exception:
        return t
    return t


def _chips_to_list(text: str) -> list[str]:
    parts = [p.strip() for p in text.replace("\n", ",").split(",")]
    return [p for p in parts if p]


T = TypeVar("T")


def _sync_list_length(items: list[T], count: int, factory: Callable[[], T]) -> None:
    while len(items) < count:
        items.append(factory())
    while len(items) > count:
        items.pop()


def render_profile_editor(profile: CandidateProfile) -> CandidateProfile:
    section_title("Candidate profile", "Fill in as much as you can. Missing fields are fine.")

    c1, c2, c3 = st.columns(3)
    with c1:
        profile.full_name = st.text_input("Full name", value=profile.full_name, placeholder="Malek Abidi")
        profile.headline = st.text_input("Headline", value=profile.headline, placeholder="IA For software engineering")
        profile.location = st.text_input("Location", value=profile.location, placeholder="Tunis, Tunisia")
    with c2:
        profile.email = st.text_input("Email", value=profile.email, placeholder="name_lastname@email.com")
        profile.phone = st.text_input("Phone", value=profile.phone, placeholder="+216 ...")
        links_text = st.text_area(
            "Links (comma-separated)",
            value=", ".join(profile.links),
            placeholder="LinkedIn, GitHub, Portfolio…",
            height=68,
        )
        profile.links = _chips_to_list(links_text)
    with c3:
        profile.summary = st.text_area(
            "Professional summary",
            value=profile.summary,
            placeholder="2–4 lines: who you are, what you do best, and your focus.",
            height=120,
        )

    st.divider()

    c4, c5 = st.columns(2)
    with c4:
        skills_text = st.text_area(
            "Skills (comma-separated)",
            value=", ".join(profile.skills),
            placeholder="Python, SQL, Power BI, Machine Learning, Streamlit…",
            height=92,
        )
        profile.skills = _chips_to_list(skills_text)

        languages_text = st.text_input(
            "Languages (comma-separated)",
            value=", ".join(profile.languages),
            placeholder="Arabic, French, English",
        )
        profile.languages = _chips_to_list(languages_text)

    with c5:
        certs_text = st.text_area(
            "Certifications (one per line)",
            value="\n".join(profile.certifications),
            placeholder="Google Certificate\nAWS Cloud Practitioner…",
            height=92,
        )
        profile.certifications = [c.strip() for c in certs_text.splitlines() if c.strip()]

    st.divider()

    section_title("Experience", "Add roles and bullets (impact + metrics).")
    exp_count = st.number_input(
        "How many experience entries?",
        min_value=0,
        max_value=10,
        value=len(profile.experience) or 1,
    )
    _sync_list_length(profile.experience, int(exp_count), ExperienceItem)
    for idx, exp in enumerate(profile.experience):
        with st.expander(f"Experience #{idx + 1}", expanded=(idx == 0)):
            a, b, c = st.columns(3)
            with a:
                exp.title = st.text_input("Title", value=exp.title, key=f"exp_title_{idx}")
                exp.company = st.text_input("Company", value=exp.company, key=f"exp_company_{idx}")
            with b:
                exp.location = st.text_input("Location", value=exp.location, key=f"exp_loc_{idx}")
                exp.start = st.text_input("Start", value=exp.start, key=f"exp_start_{idx}", placeholder="2023-09")
            with c:
                exp.end = st.text_input("End", value=exp.end, key=f"exp_end_{idx}", placeholder="Present")
            bullets = st.text_area(
                "Bullets (one per line)",
                value="\n".join(exp.bullets),
                key=f"exp_bullets_{idx}",
                placeholder="Built a dashboard that reduced reporting time by 30%...\nAutomated ETL with Python...",
                height=120,
            )
            exp.bullets = [x.strip() for x in bullets.splitlines() if x.strip()]

    st.divider()

    section_title("Education")
    edu_count = st.number_input(
        "How many education entries?",
        min_value=0,
        max_value=10,
        value=len(profile.education) or 1,
    )
    _sync_list_length(profile.education, int(edu_count), EducationItem)
    for idx, edu in enumerate(profile.education):
        with st.expander(f"Education #{idx + 1}", expanded=(idx == 0)):
            a, b, c = st.columns(3)
            with a:
                edu.degree = st.text_input("Degree", value=edu.degree, key=f"edu_degree_{idx}")
                edu.school = st.text_input("School", value=edu.school, key=f"edu_school_{idx}")
            with b:
                edu.location = st.text_input("Location", value=edu.location, key=f"edu_loc_{idx}")
                edu.start = st.text_input("Start", value=edu.start, key=f"edu_start_{idx}")
            with c:
                edu.end = st.text_input("End", value=edu.end, key=f"edu_end_{idx}")
            details = st.text_area(
                "Details (one per line)",
                value="\n".join(edu.details),
                key=f"edu_details_{idx}",
                placeholder="Relevant coursework: ML, DB\nGPA: ...\nThesis: ...",
                height=100,
            )
            edu.details = [x.strip() for x in details.splitlines() if x.strip()]

    st.divider()

    section_title("Projects", "Optional but great for students.")
    proj_count = st.number_input("How many projects?", min_value=0, max_value=10, value=len(profile.projects) or 1)
    _sync_list_length(profile.projects, int(proj_count), ProjectItem)
    for idx, proj in enumerate(profile.projects):
        with st.expander(f"Project #{idx + 1}", expanded=(idx == 0)):
            proj.name = st.text_input("Name", value=proj.name, key=f"proj_name_{idx}")
            tech = st.text_input("Tech (comma-separated)", value=", ".join(proj.tech), key=f"proj_tech_{idx}")
            proj.tech = _chips_to_list(tech)
            proj.link = st.text_input("Link (optional)", value=proj.link, key=f"proj_link_{idx}", placeholder="https://github.com/...")
            bullets = st.text_area(
                "Bullets (one per line)",
                value="\n".join(proj.bullets),
                key=f"proj_bullets_{idx}",
                placeholder="Implemented X...\nImproved Y...",
                height=110,
            )
            proj.bullets = [x.strip() for x in bullets.splitlines() if x.strip()]

    return profile


def render_resume_preview(markdown: str) -> None:
    md = _coerce_resume_markdown(markdown)
    if not md.strip():
        st.info("Generate your CV to see a preview here.")
        return
    st.markdown(md)


__all__ = ["render_profile_editor", "render_resume_preview", "_coerce_resume_markdown"]

