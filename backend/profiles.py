"""Conservative local section extraction. Users review and confirm before use."""

import re
import unicodedata
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field

from . import topics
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
    tools: Lines = []
    databases: Lines = []
    soft_skills: Lines = []
    spoken: Lines = []
    links: Lines = []
    warnings: Lines = Field(default_factory=list, exclude=True)


class Job(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    role: str = Field("", max_length=120)
    required: Lines = []
    preferred: Lines = []
    responsibilities: Lines = []
    experience: Lines = []
    topics: Lines = []
    education: Lines = []
    qualifications: Lines = []
    behavioral: Lines = []
    eligibility: Lines = []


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
    "awards and achievements": "achievements",
    "achievements and awards": "achievements",
    "honours": "achievements",
    "accomplishments": "achievements",
    "honors": "achievements",
    "awards and recognition": "achievements",
    "competitive programming": "achievements",
    "frameworks and libraries": "frameworks",
    "libraries": "frameworks",
    "developer tools": "tools",
    "development tools": "tools",
    "tools and platforms": "tools",
    "database": "databases",
    "soft skills": "soft_skills",
    "spoken languages": "spoken",
    "languages known": "spoken",
    "honors and awards": "achievements",
    "profile links": "links",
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
    "eligibility criteria": "eligibility",
    "who can apply": "eligibility",
    "preferred technologies": "preferred",
    "job title": "role",
    "title": "role",
    "target role": "role",
    "position": "role",
    "required skills": "required",
    "required technical skills": "required",
    "skills": "required",
    "requirements": "required",
    "minimum qualifications": "qualifications",
    "required qualifications": "qualifications",
    "education requirements": "education",
    "behavioral expectations": "behavioral",
    "experience requirements": "experience",
    "soft skills": "behavioral",
    "technical skills": "required",
    "preferred skills": "preferred",
    "preferred technical skills": "preferred",
    "nice to have": "preferred",
    "preferred qualifications": "preferred",
    "key responsibilities": "responsibilities",
    "experience required": "experience",
    "interview topics": "topics",
}


SKILLS = {
    "languages": r"python|java|javascript|typescript|sql|c\+\+|c#|c|rust|go|kotlin|ruby|php|swift|scala|r",
    "frameworks": r"react(?:\.js)?|fastapi|django|spring(?: boot)?|flask|pytorch|tensorflow|keras|pandas|numpy|scikit-learn|angular|vue",
    "tools": r"git(?:hub)?|docker|vs code|visual studio code|postman|jira|kubernetes|jupyter",
    "databases": r"postgres(?:ql)?|sqlite|mysql|mongodb|redis|oracle",
    "soft_skills": r"teamwork|communication|leadership|problem.solving|collaboration|adaptability|time management",
    "spoken": r"english|hindi|tamil|french|telugu|spanish|kannada|marathi|bengali|german|mandarin|malayalam|urdu",
}


def category(value):
    return next(
        (
            k
            for k, p in SKILLS.items()
            if re.fullmatch(f"(?:{p})(?: \\(.+\\))?", value, re.I)
        ),
        None,
    )


def add(result, field, value):
    value = value.strip()
    if value and value not in result[field]:
        result[field].append(value)


def links(text, targets, result):
    text = re.sub(r"(https?://[^\s)]*[/._-])\s*\n\s*(?=[\w-])", r"\1", text)
    urls = re.findall(r"https?://[^\s)>\]]+", text, re.I)
    warnings = []
    for url in [*targets, *urls]:
        try:
            parsed = urlsplit(url)
            if (
                parsed.scheme not in ("http", "https")
                or not parsed.hostname
                or parsed.username
                or len(url) > 1200
                or re.search(r"[\s\\\x00-\x1f]", url)
            ):
                raise ValueError
            add(
                result,
                "github"
                if parsed.hostname in ("github.com", "www.github.com")
                else "links",
                url,
            )
        except ValueError:
            warnings.append(
                "A link target could not be read safely. Check the source file."
            )
    if not result["github"] and not result["links"] and not warnings:
        warnings.append(
            "No web addresses found. Link labels alone do not supply a URL."
        )
    return text, list(dict.fromkeys(warnings))


def job_field(line, active):
    if re.search(
        r"\b(?:undergraduate|postgraduate|currently enrolled|student|graduate)s?\b",
        line,
        re.I,
    ):
        return "education"
    if re.search(r"\bfreshers?\b|no prior experience|entry.level", line, re.I):
        return "experience"
    if active == "eligibility":
        return active
    if re.search(
        r"\b(?:preferred|optional|nice to have|a plus)\b", line, re.I
    ) and topics.identify(line):
        return "preferred"
    if active in (
        "responsibilities",
        "education",
        "experience",
        "behavioral",
        "topics",
    ):
        return active
    if re.search(
        r"\b(?:degree|bachelor|master.s|ph\.?d|b\.?tech|b\.?sc)\b", line, re.I
    ):
        return "education"
    if re.search(r"\b\d+(?:[-–]\d+)?\+?\s+years?\b", line, re.I):
        return "experience"
    if re.search(
        r"\b(?:teamwork|communication|interpersonal|collaborat\w*|leadership)\b",
        line,
        re.I,
    ):
        return "behavioral"
    if re.search(r"preferred|nice to have|a plus", line, re.I):
        return "preferred"
    if active == "qualifications":
        return active
    if re.search(
        r"\b(?:must have|proficien\w*|experience with|required)\b", line, re.I
    ):
        return "required"
    return active or "responsibilities"


def extract(text: str, job: bool = False, *, targets=()) -> dict:
    if len(text) > 14000:
        raise Problem("Review at most 14,000 characters at a time.")
    schema = Job if job else Profile
    result = schema().model_dump()
    aliases = {**{k: k for k in result}, **(JOB if job else RESUME)}
    text = (
        unicodedata.normalize("NFC", text).replace("\u00ad\n", "").replace("\u00ad", "")
    )
    text = re.sub(r"(?<=\d),\s*\n\s*(?=\d{3}\b)", ",", text)
    text = re.sub(r"(?<=\d)\s*\n\s*,\s*(?=\d{3}\b)", ",", text)
    text = re.sub(
        r"(?i)\b(time|data|structures and|rank)\s*\n\s*(?=management\b|structures\b|algorithms\b|\d)",
        r"\1 ",
        text,
    )
    text = re.sub(
        r"(?i)\bdata structures\s*\n\s*and algorithms\b",
        "Data Structures and Algorithms",
        text,
    )
    warnings = []
    if not job:
        text, warnings = links(text, targets, result)
        if CONTROL.search(text):
            warnings.append(
                "Instruction-like text was omitted. Check the extracted fields."
            )
    # Keep legitimate hyphens. Join only explicit soft breaks and known split words.
    text = re.sub(
        r"(?i)\b(progra|program|develop|achieve|certifica|techno)-\s*\n\s*(?=mming|ming|ment|ments|tions|logies)",
        r"\1",
        text,
    )
    headings = {*aliases, *(k.replace(" and ", " & ") for k in aliases)}
    names = "|".join(map(re.escape, sorted(headings, key=len, reverse=True)))
    active = None
    prior = None
    for raw in clean(text).splitlines():
        raw = re.sub(r"(\*\*|__|\x60)(.+?)\1", r"\2", raw.strip())
        bullet = bool(re.match(r"^(?:[-*•▪●]|\d+[.)])\s*", raw))
        line = re.sub(r"^(?:#{1,6}\s*|[-*•▪●]\s*|\d+[.)]\s+)", "", raw).strip(" \t|")
        if not line:
            prior = None
            continue
        # A single visual line may have several independent labeled groups.
        groups = re.sub(rf"(?i)(?:^|[\s|;]+)({names})\s*:", r"\n\1:", line)
        parts = groups.strip().splitlines()
        for part in parts:
            head, _, value = part.partition(":")
            heading = head.strip().casefold().replace(" & ", " and ")
            explicit = heading in aliases
            if explicit:
                active = aliases[heading]
                prior = None
                part = value.strip()
                if not part:
                    continue
            elif raw.startswith("#") or (part.endswith(":") and len(part) < 50):
                active = prior = None
                continue
            if active == "role" or (
                job
                and not active
                and not result["role"]
                and len(part) <= 120
                and not bullet
                and job_field(part, None) == "responsibilities"
            ):
                result["role"] = part[:120]
                active = None
                continue
            if job:
                field = job_field(part, active)
                if active == "eligibility" and field != "eligibility":
                    add(result, "eligibility", part)
                if (
                    prior == field
                    and not bullet
                    and not explicit
                    and result[field]
                    and (
                        part[:1].islower()
                        or result[field][-1].endswith((",", " and", " for"))
                    )
                ):
                    result[field][-1] += " " + part
                else:
                    add(result, field, part)
                prior = field
                continue
            if not active:
                if category(part):
                    add(result, category(part), part)
                continue
            if active in ("links", "github"):
                continue
            if active in {*SKILLS, "skills", "technologies"}:
                if active == "languages" and re.search(
                    r"(?i)\b(?:ranked?|won|awarded|winner|finalist|participants?)\b",
                    part,
                ):
                    active = "achievements"
                    add(result, active, part)
                    warnings.append(
                        "Check the inferred boundary between languages and achievements."
                    )
                    continue
                for entry in re.split(
                    r"\s*[,;|•]\s*|(?<!Structures)(?<!structures)\s+and\s+", part
                ):
                    values = entry.split()
                    if not values or not all(category(x) for x in values):
                        values = [entry]
                    for val in values:
                        target = category(val)
                        if active in ("skills", "technologies", "languages") and target:
                            add(result, target, val)
                            if active == "skills" and target == "languages":
                                # Existing profiles and comparison clients use this technical list.
                                add(result, "skills", val)
                        else:
                            add(result, active, val)
            elif (
                prior == active
                and not bullet
                and not explicit
                and result[active]
                and (
                    part[:1].islower()
                    or result[active][-1].endswith((",", " and", " for", " in", "-"))
                )
            ):
                last = result[active][-1]
                result[active][-1] = last + ("" if last.endswith("-") else " ") + part
            else:
                add(result, active, part)
            prior = active
    if job:
        result["topics"] = topics.labels(
            result["topics"] + result["required"] + result["preferred"]
        )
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
    fields = schema.model_validate(result).model_dump()
    if warnings:
        fields["warnings"] = warnings
    return fields


def matches(profile: dict, job: dict) -> dict:
    text = " ".join(x for values in profile.values() for x in values).casefold()
    result = {"matched": [], "unconfirmed": []}
    for skill in topics.labels(job["required"] + job["preferred"]):
        found = re.search(r"(?<!\w)" + re.escape(skill.casefold()) + r"(?!\w)", text)
        result["matched" if found else "unconfirmed"].append(skill)
    return result
