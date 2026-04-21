from __future__ import annotations

import json
import re

from src.ai.client import chat_completion
from src.models.schema import CandidateProfile, ResumeResult


RESUME_SYSTEM = """You are an expert resume writer and ATS optimization specialist.
You create concise, professional, impact-oriented resumes.
Return ONLY valid JSON that matches the requested schema.
"""


def _strip_code_fences(text: str) -> str:
    t = text.strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", t)
        t = re.sub(r"\s*```$", "", t)
    return t.strip()


def _extract_first_json_object(text: str) -> str | None:
    t = _strip_code_fences(text)
    start = t.find("{")
    end = t.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None
    return t[start : end + 1]


def _profile_to_compact_json(profile: CandidateProfile) -> str:
    return profile.model_dump_json(indent=2, exclude_none=True)


def generate_resume_markdown(
    *,
    client,
    model: str,
    profile: CandidateProfile,
    target_role: str,
    seniority: str,
    style: str,
    language: str,
) -> ResumeResult:
    schema = {
        "type": "object",
        "properties": {
            "markdown": {"type": "string"},
            "ats_keywords": {"type": "array", "items": {"type": "string"}},
            "notes": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["markdown"],
        "additionalProperties": False,
    }

    user = f"""
Create a 1-page resume in Markdown using the candidate profile JSON below.

Constraints:
- Target role: {target_role}
- Seniority: {seniority}
- Style: {style}
- Language: {language}
- Use strong action verbs, quantify impact when possible, and keep bullets concise.
- Keep it ATS-friendly (no tables, no icons, no columns).
- Include these sections when relevant: Header, Summary, Skills, Experience, Projects, Education, Certifications, Languages.
- If content is missing, do not invent; instead omit that detail gracefully.

Output JSON schema:
{json.dumps(schema, indent=2)}

Candidate profile JSON:
{_profile_to_compact_json(profile)}
""".strip()

    text = chat_completion(
        client=client,
        model=model,
        temperature=0.35,
        messages=[
            {"role": "system", "content": RESUME_SYSTEM},
            {"role": "user", "content": user},
        ],
    )

    raw = text.strip()
    candidate = _extract_first_json_object(raw) or raw

    try:
        data = json.loads(candidate)
        if isinstance(data, dict) and isinstance(data.get("markdown"), str):
            return ResumeResult(
                markdown=data["markdown"].strip(),
                ats_keywords=list(data.get("ats_keywords") or []),
                notes=list(data.get("notes") or []),
            )
        return ResumeResult(markdown=raw, notes=["Model returned JSON but missing `markdown`; used raw output."])
    except Exception:
        return ResumeResult(markdown=raw, notes=["Model did not return parseable JSON; used raw output."])


def refine_resume_with_prompt(
    *,
    client,
    model: str,
    current_markdown: str,
    user_prompt: str,
) -> str:
    system = """You are an expert resume editor.
You will receive a resume in Markdown and a user instruction.
Return ONLY the updated resume in Markdown. Do not wrap in JSON. Do not add explanations.
Keep it ATS-friendly (no tables, no columns)."""

    user = f"""
Resume (Markdown):
{current_markdown}

Instruction:
{user_prompt}
""".strip()

    return chat_completion(
        client=client,
        model=model,
        temperature=0.4,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    ).strip()

