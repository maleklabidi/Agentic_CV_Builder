from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from src.models.schema import CandidateProfile, ResumeResult


@dataclass(frozen=True)
class StateKeys:
    profile: str = "profile"
    resume: str = "resume"
    chat: str = "chat_messages"


KEYS = StateKeys()


def ensure_state() -> None:
    if KEYS.profile not in st.session_state:
        st.session_state[KEYS.profile] = CandidateProfile()
    if KEYS.resume not in st.session_state:
        st.session_state[KEYS.resume] = ResumeResult(markdown="")
    if KEYS.chat not in st.session_state:
        st.session_state[KEYS.chat] = []


def reset_all() -> None:
    for k in (KEYS.profile, KEYS.resume, KEYS.chat):
        if k in st.session_state:
            del st.session_state[k]
    ensure_state()

