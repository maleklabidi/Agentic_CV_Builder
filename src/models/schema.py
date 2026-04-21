from __future__ import annotations

from pydantic import BaseModel, Field


class ExperienceItem(BaseModel):
    title: str = Field(default="", description="Job title")
    company: str = Field(default="", description="Company name")
    location: str = Field(default="", description="City/Country")
    start: str = Field(default="", description="Start date (e.g., 2023-09)")
    end: str = Field(default="", description="End date or 'Present'")
    bullets: list[str] = Field(default_factory=list, description="Impact-oriented bullet points")


class EducationItem(BaseModel):
    degree: str = Field(default="", description="Degree name")
    school: str = Field(default="", description="Institution")
    location: str = Field(default="", description="City/Country")
    start: str = Field(default="", description="Start date")
    end: str = Field(default="", description="End date")
    details: list[str] = Field(default_factory=list, description="Optional details (GPA, courses, thesis)")


class ProjectItem(BaseModel):
    name: str = Field(default="", description="Project name")
    tech: list[str] = Field(default_factory=list, description="Tech stack keywords")
    bullets: list[str] = Field(default_factory=list, description="Impact/feature bullets")
    link: str = Field(default="", description="Optional URL")


class CandidateProfile(BaseModel):
    full_name: str = ""
    headline: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    links: list[str] = Field(default_factory=list)

    summary: str = ""
    skills: list[str] = Field(default_factory=list)
    experience: list[ExperienceItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class ResumeResult(BaseModel):
    markdown: str
    ats_keywords: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)

