"""Conservative local section extraction. Users review and confirm before use."""

import re
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from .config import Problem

Entry = Annotated[str, Field(max_length=1200)]
Lines = Annotated[list[Entry], Field(max_length=60)]


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    skills: Lines = []
    languages: Lines = []
    frameworks: Lines = []
    projects: Lines = []
    technologies: Lines = []
    education: Lines = []
    experience: Lines = []
    internships: Lines = []
    certifications: Lines = []
    achievements: Lines = []
    github: Lines = []


class Job(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    role: str = Field("", max_length=120)
    required: Lines = []
    preferred: Lines = []
    responsibilities: Lines = []
    experience: Lines = []
    topics: Lines = []


CONTACT = re.compile(
    r"\S+@\S+|https?://\S+|(?<!\w)\+?\d[\d ().-]{7,}\d(?!\w)|gsk_\w+", re.I
)
CONTROL = re.compile(
    r"ignore (all|previous|prior|the)|system prompt|disregard|reveal (the|your)|give me (full|100)|override (the|your)|award me|developer message",
    re.I,
)


def clean(text: str) -> str:
    return "\n".join(
        CONTACT.sub("", line).strip()
        for line in text.splitlines()
        if not CONTROL.search(line)
    ).strip()


RESUME = {
    "technical skills": "skills",
    "programming languages": "languages",
    "work experience": "experience",
    "professional experience": "experience",
    "personal projects": "projects",
    "academic projects": "projects",
    "internship": "internships",
    "certificates": "certifications",
    "awards": "achievements",
    "tech stack": "technologies",
}
JOB = {
    "job title": "role",
    "title": "role",
    "target role": "role",
    "position": "role",
    "required skills": "required",
    "required technical skills": "required",
    "skills": "required",
    "requirements": "required",
    "qualifications": "required",
    "preferred skills": "preferred",
    "preferred technical skills": "preferred",
    "nice to have": "preferred",
    "preferred qualifications": "preferred",
    "key responsibilities": "responsibilities",
    "experience required": "experience",
    "interview topics": "topics",
}


def extract(text: str, job: bool = False) -> dict:
    if len(text) > 14000:
        raise Problem("Review at most 14,000 characters at a time.")
    schema = Job if job else Profile
    result = schema().model_dump()
    aliases = {**dict(zip(result, result, strict=True)), **(JOB if job else RESUME)}
    active = None
    for raw in clean(text).splitlines():
        line = raw.strip(" \t#*•-|")
        if not line:
            continue
        head, _, rest = line.partition(":")
        if head.lower() in aliases:
            active = aliases[head.lower()]
            line = rest.strip()
            if not line:
                continue
        elif job and re.search(r"\b\d+\+?\s+years?\b", line, re.I):
            active = "experience"
        elif job and re.search(r"preferred|nice to have|a plus", line, re.I):
            active = "preferred"
        elif job and re.search(
            r"must have|proficien|experience with|required", line, re.I
        ):
            active = "required"
        elif job and not active:
            active = (
                "role"
                if not result["role"] and len(line) <= 120
                else "responsibilities"
            )
        elif not job and not active:
            if re.fullmatch(r"Python|Java|SQL|C\+\+|Rust|JavaScript", line, re.I):
                result["skills"].append(line)
            continue
        if active == "role":
            result["role"] = line[:120]
            active = None
            continue
        values = (
            re.split(r"[,;|]", line)
            if active
            in {
                "skills",
                "required",
                "preferred",
                "languages",
                "topics",
                "technologies",
                "frameworks",
            }
            else [line]
        )
        for value in values:
            if value.strip() and value.strip() not in result[active]:
                result[active].append(value.strip())
    if job and not result["topics"]:
        result["topics"] = (result["required"] + result["preferred"])[:8]
    if not any(result.values()):
        raise Problem(
            "No usable sections found. Add headings or enter the fields manually."
        )
    if any(
        len(v) > 60 or any(len(x) > 1200 for x in v)
        for v in result.values()
        if isinstance(v, list)
    ):
        raise Problem("Section too long. Split long entries and retry.")
    return schema.model_validate(result).model_dump()


def matches(profile: dict, job: dict) -> dict:
    text = " ".join(x for values in profile.values() for x in values).casefold()
    result = {"matched": [], "unconfirmed": []}
    for skill in job["required"] + job["preferred"]:
        found = re.search(r"(?<!\w)" + re.escape(skill.casefold()) + r"(?!\w)", text)
        result["matched" if found else "unconfirmed"].append(skill)
    return result
