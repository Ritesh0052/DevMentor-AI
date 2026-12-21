"""Small, read-only GitHub samples for Exploratory Practice."""

import asyncio
import io
import re
import tokenize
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
    if p.stem in {"setup", "conf", "conftest", "noxfile", "tasks", "manage"} or set(
        p.parts
    ) & {"docs", "doc", "examples", "scripts", "tools", "benchmarks"}:
        return "Supporting"
    if re.search(r"(^|[/_.-])(tests?|specs?)([/_.-]|$)", str(p)):
        return "Tests"
    return "Source"


def select(paths, sizes=()):
    groups = {}
    for i, path in enumerate(paths[:500]):
        kind = category(path)
        if not kind:
            continue
        p = PurePosixPath(path.lower())
        size = sizes[i] if i < len(sizes) else 0
        rank = 0
        if kind in {"Source", "Tests"}:
            rank += 5 * bool(
                set(p.parts) & {"src", "lib", "core", "services", "models"}
            )
            rank += 8 * bool(
                re.search(
                    r"(^|_)(app|application|engine|model|service|core|server|main|router|algorithm|client|api|controller|requests?)(_|$)",
                    p.stem,
                )
            )
            rank += 2 * (len(p.parts) > 1)
            rank += 2 * (500 <= size <= 64000)
            rank -= 12 * (
                p.stem
                in {
                    "cli",
                    "__init__",
                    "__main__",
                    "types",
                    "typing",
                    "helpers",
                    "utils",
                    "version",
                    "constants",
                    "compat",
                    "testing",
                }
                or 0 < size < 100
            )
        groups.setdefault(kind, {})[path] = (-rank, len(p.parts), path)
    order = ("Source", "README", "Dependencies", "Tests", "Supporting")
    ranked = {k: sorted(v, key=v.get) for k, v in groups.items()}
    chosen = []
    for k in ("Source", "Source", "README", "Dependencies", "Tests", *(order * 5)):
        if ranked.get(k):
            chosen.append(ranked[k].pop(0))
        if len(chosen) == 5:
            break
    return chosen


def safe(line, limit=240):
    return (
        len(line) <= limit
        and line.isprintable()
        and not SENSITIVE.search(line)
        and not CONTROL.search(line)
        and profiles.clean(line) == line
        and checks.isolate(line) == line
    )


# At most five 1,200-character source windows. Never evaluate repository syntax.
WINDOW = 1200


def hide_multiline(lines):
    # Preserve original line numbers while excluding examples in docstrings.
    try:
        for token in tokenize.generate_tokens(io.StringIO("\n".join(lines)).readline):
            start, end = token.start[0] - 1, token.end[0]
            if token.type == tokenize.STRING and end > start + 1:
                lines[start:end] = [""] * (end - start)
    except (tokenize.TokenError, SyntaxError):
        return False
    return True


def section(lines):
    cleaned = []
    for line in lines:
        if not safe(line.strip()):
            cleaned.append("…")
            continue
        # Preserve structure and comments, never pass through source literals.
        cleaned.append(re.sub(r"""(['"\x60]).*?(?:\1|$)""", r"\1…\1", line.rstrip()))
    full = "\n".join(cleaned)
    if len(full) <= WINDOW:
        return 0, full
    # Prefer a complete routine with visible state changes over scaffolding.
    starts = [
        i
        for i, line in enumerate(cleaned)
        if re.match(
            r"\s*(?:async |export |public |static )*(?:def|function|fn|func|class|interface)\s",
            line,
        )
    ]
    candidates = []
    for i in starts or [
        next(
            (
                n
                for n, row in enumerate(cleaned)
                if row and not re.match(r"import |from |#|//", row)
            ),
            0,
        )
    ]:
        indent = len(cleaned[i]) - len(cleaned[i].lstrip())
        size = 0
        end = i
        complete = True
        for j in range(i, len(cleaned)):
            line = cleaned[j]
            if (
                j > i
                and line.strip()
                and len(line) - len(line.lstrip()) <= indent
                and not line.strip().startswith(("}", ")", "]"))
            ):
                break
            size += len(line) + 1
            if size > WINDOW:
                complete = False
                break
            end = j + 1
            if line.strip() == "}" and len(line) - len(line.lstrip()) == indent:
                break
        block = "\n".join(cleaned[i:end]).rstrip()
        logic = len(
            re.findall(
                r"(?m)^\s*(?:return |if |for |while |assert |yield |[\w.]+\s*[-+*/]?=)",
                block,
            )
        )
        score = (
            min(logic, 6)
            + 4
            * bool(
                re.search(
                    r"(?i)(dispatch|process|compute|forward|backward|handle|predict|execute|transform)",
                    cleaned[i],
                )
            )
            + 3 * complete
            - min(2, block.count("…"))
            - 4 * (not logic)
            + 4 * cleaned[i].strip().startswith("def test_")
            + 2 * bool(re.search(r"\breturn ", block))
        )
        candidates.append((score, -i, block))
    _, negative, evidence = max(candidates)
    return -negative, evidence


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
    lines = text.expandtabs(4).splitlines()
    if path.endswith(".py") and not hide_multiline(lines):
        return None
    technologies = set()
    start = 0
    evidence = ""
    if kind == "README":
        for match in re.finditer(r"(?m)^[^\n]+(?:\n[^\n]+)*", "\n".join(lines)[:8000]):
            paragraph = []
            for line in match.group().splitlines():
                line = line.strip()
                if re.match(
                    r"(?i)^(?:[#<!|\x60$]|\[|[-=*]+$|(?:pip3?|npm|yarn|git|python3?|cargo|uv)\s)",
                    line,
                ):
                    continue
                if not safe(line, 1500):
                    break
                paragraph.append(line)
            candidate = " ".join(paragraph)
            sentence = re.match(r".{15,480}[.!?](?=\s|$)", candidate)
            if (
                sentence
                and len(sentence.group().split()) >= 3
                and safe(sentence.group(), 480)
            ):
                evidence = sentence.group()
                break
        if not evidence:
            return None
    elif kind == "Dependencies":
        for line in lines[:150]:
            if safe(line.strip()):
                technologies.update(t.lower() for t in TECH.findall(line))
    else:
        for line in lines:
            if re.match(r"^\s*(from |import |const .*require\()", line) and safe(
                line.strip()
            ):
                technologies.update(t.lower() for t in TECH.findall(line))
        start, evidence = section(lines)
    # Describe declarations without inferring runtime behavior or ownership.
    symbols = re.findall(
        r"\b(?:def|class|function|func|interface|fn)\s+([A-Za-z_]\w{0,48})\b",
        evidence,
    )
    return dict(
        symbols=symbols[:4],
        path=path,
        kind=kind,
        language=LANGUAGES.get(PurePosixPath(path).suffix.lower()),
        mentions=sorted(technologies),
        evidence=evidence,
        first=start + 1
        if evidence and kind not in {"README", "Dependencies"}
        else None,
        partial=evidence != text.rstrip("\n"),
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
            paths = select(tree["files"], tree.get("sizes", []))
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
    files = sample["files"]
    sources = [f for f in files if f["kind"] == "Source" and f["evidence"]]
    sources.sort(
        key=lambda f: not re.search(r"\b(return|yield|if|for)\b|[-+*/]=", f["evidence"])
    )
    tests = [f for f in files if f["kind"] == "Tests" and f["evidence"]]
    primary = (sources or tests or [f for f in files if f["evidence"]] or files)[0]
    other = sources[1] if len(sources) > 1 else primary
    goals = [
        (
            "Implementation",
            "Trace one visible operation and explain its result",
            primary,
        ),
        ("Data flow", "Explain how inputs affect the output in the shown code", other),
        ("Test behavior", "Explain one visible assertion and its limits", tests[0])
        if tests
        else ("Verification", "Propose a hypothetical test", primary),
        ("Design", "Explain one visible design choice and a trade-off", other),
        (
            "Boundaries",
            "Reason about a boundary case supported by the excerpt",
            primary,
        ),
        (
            "Alternatives",
            "Compare the visible approach to a hypothetical change",
            other,
        ),
    ]
    for i, slot in enumerate(slots):
        topic, goal, file = goals[i % len(goals)]
        if file["kind"] not in {"Source", "Tests"} or not file["evidence"]:
            topic = "Evidence limits"
            goal = "Ask for a qualified interpretation of this file's role and what cannot be established"
        path = file["path"]
        slot.update(
            topic=f"{topic} · {path}",
            focus=path,
            objective=goal,
            source="GitHub",
            expected="Only requested reasoning supported by visible evidence",
        )


def ground(prompt, slot, sample):
    """Normalize only unambiguous filenames. Fall back locally on unsupported paths."""
    paths = {f["path"] for f in sample["files"]}
    focus = slot["focus"]
    if focus not in paths:
        return prompt
    pattern = r"(?<![\w./-])[\w./-]+\.(?:py|js|ts|tsx|jsx|java|go|rs|cpp|c|cs|rb|kt|html|sql|md|txt|toml|json|xml|mod|rst)\b"

    def resolve(m):
        path = m.group()
        if path in paths:
            return path
        matches = [p for p in paths if path.endswith("/" + p) or p.endswith("/" + path)]
        return matches[0] if len(matches) == 1 else path

    text = re.sub(pattern, resolve, prompt.question)
    if set(re.findall(pattern, text)) - paths or focus not in text:
        text = f"Based only on the sample of {focus}, {slot['objective'].lower()}. Which visible evidence supports that interpretation?"
        return type(prompt)(question=text, concepts=[slot["topic"][:150]])
    return type(prompt)(question=text, concepts=prompt.concepts)
