from __future__ import annotations

import streamlit as st


def app_header() -> None:
    st.markdown(
        """
        <div style="padding: 18px 18px 10px 18px; border-radius: 14px; background: #F3F4F6; border: 1px solid #E5E7EB;">
          <div style="font-size: 26px; font-weight: 800; color: #111827;">AI Career & CV Builder</div>
          <div style="margin-top: 6px; font-size: 14px; color: #374151;">
            Build an ATS-friendly CV, refine it with chat, match it to a job description, and export to PDF.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, help_text: str | None = None) -> None:
    st.markdown(
        f"""
        <div style="padding: 14px; border-radius: 14px; border: 1px solid #E5E7EB; background: white;">
          <div style="font-size: 12px; color: #6B7280; font-weight: 700;">{label}</div>
          <div style="font-size: 22px; color: #111827; font-weight: 900; margin-top: 4px;">{value}</div>
          {'<div style="font-size: 12px; color: #6B7280; margin-top: 6px;">' + help_text + '</div>' if help_text else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str, subtitle: str | None = None) -> None:
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)

