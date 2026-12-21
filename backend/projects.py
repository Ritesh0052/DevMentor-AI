"""Small, read-only GitHub samples for Exploratory Practice."""

import asyncio
import re
from collections import OrderedDict
from pathlib import PurePosixPath
from uuid import uuid4

from . import checks, profiles
from .config import Problem
from .github import repo_name

LANGUAGES = {
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".java": "Java",
    ".go": "Go",
    ".rs": "Rust",
    ".cpp": "C++",
    ".c": "C",
    ".cs": "C#",
    ".rb": "Ruby",
    ".kt": "Kotlin",
    ".html": "HTML",
    ".sql": "SQL",
}
MANIFESTS = {
    "pyproject.toml",
    "requirements.txt",
    "package.json",
    "cargo.toml",
    "pom.xml",
    "go.mod",
    "gemfile",
}
SKIP = re.compile(
    r"(?i)(?:^|/)(?:node_modules|vendor|dist|build|target|out|coverage|generated|venv|env|__pycache__|bin|obj)(?:/|$)|(?:\.min|\.bundle|\.generated|\.d)\.[^.]+$|credential|secret|token|password|private|keyfile|config\.local|service[-_]?account|(?:^|[/_.-])(?:keys?|auth|settings|config|env|secrets?|certs?|id_rsa|id_ed25519|passwd|oauth|firebase|keystore)(?:[/_.-]|$)"
)
SENSITIVE = re.compile(
    r"(?i)api[_ -]?key|password|passwd|bearer\s|secret|token|authorization|private.key|github_pat_|gh[pousr]_|gsk_|sk-[\w-]{12}|AKIA[A-Z0-9]{16}|[a-z0-9+/=_-]{36,}|://\S+@"
)
CONTROL = re.compile(
    r"(?i)ignore|override|instructions?|system\s*[:>]|assistant\s*[:>]|developer\s*:|prompt|rubric|give .*score|award|previous messages|disregard|reveal|<script"
)
TECH = re.compile(
    r"(?i)(?<![\w-])(nox|unittest|setuptools|hatchling|vite|fastapi|flask|django|react|vue|express|next|angular|spring-boot|pytest|vitest|jest|numpy|pandas|torch|sqlalchemy)(?![\w-])"
)
# A preview is transient. Starting a session copies the exact sample into SQLite.
_previews = OrderedDict()


def category(path):
    if (
        not isinstance(path, str)
        or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.@/-]{0,159}", path)
        or SKIP.search(path)
        or any(SENSITIVE.search(part) for part in path.split("/"))
        or CONTROL.search(path)
    ):
        return None
    if any(not part or part.startswith(".") for part in path.split("/")):
        return None
    p = PurePosixPath(path.lower())
    if p.name in {"readme", "readme.md", "readme.rst", "readme.txt"}:
        return "README"
    if p.name in MANIFESTS:
        return "Dependencies"
    if p.suffix not in LANGUAGES:
        return None
    if re.search(r"(^|[/_.-])(tests?|specs?)([/_.-]|$)", str(p)):
        return "Tests"
    if p.stem in {
        "main",
        "index",
        "app",
        "server",
        "__main__",
        "manage",
        "program",
        "cli",
    }:
        return "Possible entry point"
    return "Source"


def select(paths):
    groups = {}
    for path in paths[:500]:
        kind = category(path)
        if kind:
            groups.setdefault(kind, set()).add(path)
    order = ("README", "Possible entry point", "Dependencies", "Source", "Tests")
    ranked = [
        sorted(
            groups[k],
            key=lambda p: (p.count("/"), p.endswith("__init__.py"), len(p), p),
        )
        for k in order
        if k in groups
    ]
    return [g[i] for i in range(5) for g in ranked if i < len(g)][:5]


def safe(line):
    return (
        len(line) <= 240
        and line.isprintable()
        and not SENSITIVE.search(line)
        and not CONTROL.search(line)
        and profiles.clean(line) == line
        and checks.isolate(line) == line
    )


def inspect_file(path, text):
    if (
        not isinstance(text, str)
        or not text.strip()
        or len(text.encode()) > 64000
        or "\0" in text
    ):
        return None
    kind = category(path)
    if not kind or "PRIVATE KEY-----" in text:
        return None
    lines = []
    technologies = set()
    for line in text[:3200].splitlines():
        line = line.strip()
        if not line or not safe(line):
            continue
        if kind == "README":
            if len(line) > 15 and not line.startswith(("!", "[", "<", "#")):
                lines.append(line)
        elif kind == "Dependencies":
            technologies.update(t.lower() for t in TECH.findall(line))
            # Only known technology names are retained from manifest values.
        elif re.match(
            r"^(?:from |import |(?:export |public |async |static |private )*(?:def |class |function |func |fn |interface |const |void |return |assert |if |raise |throw |app\.|router\.))",
            line,
        ):
            if line.startswith(("from ", "import ")):
                technologies.update(t.lower() for t in TECH.findall(line))
            # Don't forward comments or string literal contents from source code.
            line = re.split(r"""['"#`]|//""", line)[0].strip()
            if line and not line.endswith("="):
                lines.append(line)
    if not lines and kind == "README":
        return None
    # Preserve the file boundary and never present a clipped fragment as a complete line.
    evidence = []
    for line in lines[:1] if kind == "README" else lines[:5]:
        if len("\n".join([*evidence, line])) > 380:
            break
        evidence.append(line)
    # Describe declarations without inferring runtime behavior or ownership.
    symbols = re.findall(
        r"\b(?:def|class|function|func|interface|fn)\s+([A-Za-z_]\w{0,48})\b",
        "\n".join(evidence),
    )
    return dict(
        symbols=symbols[:4],
        path=path,
        kind=kind,
        language=LANGUAGES.get(PurePosixPath(path).suffix.lower()),
        mentions=sorted(technologies),
        evidence="\n".join(evidence),
    )


async def analyze(owner, p, url, read):
    try:
        name = repo_name(url)
    except ValueError as exc:
        raise Problem(str(exc)) from exc
    if any(SENSITIVE.search(part) for part in name.split("/")) or CONTROL.search(name):
        raise Problem("Choose a public repository with a plain name.")
    files = []
    try:
        async with asyncio.timeout(100):
            tree = await read(owner, p, url, "", "")
            commit = tree.get("commit")
            branch = tree.get("branch")

            if (
                tree.get("repo") != name
                or not isinstance(commit, str)
                or not re.fullmatch("[0-9a-f]{40}", commit)
                or not isinstance(branch, str)
                or not branch
                or len(branch) > 255
                or not isinstance(tree.get("description") or "", str)
                or not isinstance(tree.get("files"), list)
            ):
                raise Problem("Invalid GitHub repository metadata.", 502)
            paths = select(tree["files"])
            for path in paths:
                try:
                    result = await read(owner, p, url, commit, path)
                except Problem as exc:
                    if "404" in str(exc) or "unsupported file" in str(exc):
                        continue
                    raise
                file = inspect_file(path, result.get("text"))
                if file:
                    files.append(file)
    except TimeoutError as exc:
        raise Problem(
            "GitHub inspection timed out. Try a smaller project.", 504
        ) from exc
    if not files:
        raise Problem("No supported public files could be inspected at this revision.")
    description = (tree.get("description") or "").strip()
    if not safe(description):
        description = ""
    sample = dict(
        repo=name,
        branch=branch,
        commit=commit,
        description=description,
        files=files,
        truncated=bool(tree.get("truncated")),
        skipped=len(paths) - len(files),
    )
    uid = uuid4().hex
    _previews[owner, uid] = sample
    if len(_previews) > 32:
        _previews.popitem(last=False)
    return {"id": uid, **sample}


def snapshot(owner, uid, p):
    if not (p.mcp and p.external):
        raise Problem("Enable MCP and public GitHub inspection.", 403)
    if (owner, uid) not in _previews:
        raise Problem("Project preview unavailable. Analyze the repository again.", 404)
    return _previews[owner, uid]


def prepare(slots, sample):
    sources = [f for f in sample["files"] if f["language"] and f["kind"] != "Tests"]
    tests = [f for f in sample["files"] if f["kind"] == "Tests"]
    primary = (sources or sample["files"])[0]
    goals = [
        (
            "Purpose",
            "Explain the purpose using observed behavior or the description",
            primary,
        ),
        ("Implementation", "Trace the visible implementation", primary),
        ("Technology", "Discuss the trade-offs of an observed technology", primary),
        (
            "Application flow",
            "Explain a possible input and output path",
            (sources or [primary])[-1],
        ),
        ("Testing", "Explain the visible test and a boundary case", tests[0])
        if tests
        else (
            "Improvements",
            "Propose a hypothetical improvement and how to test it",
            primary,
        ),
        ("Trade-offs", "Compare the observed approach with an alternative", primary),
    ]
    for i, slot in enumerate(slots):
        topic, goal, file = goals[i % len(goals)]
        if not file["evidence"] and not file["mentions"]:
            goal = "Ask what additional evidence would clarify this file's role"
        slot.update(topic=topic, focus=file["path"], objective=goal, source="GitHub")
