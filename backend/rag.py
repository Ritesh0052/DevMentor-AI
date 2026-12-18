"""Per-document vector collections with SQLite as the authoritative manifest."""

import asyncio
import hashlib
import io
import itertools
import math
import re
import time
import zipfile
from contextlib import asynccontextmanager, nullcontext
from functools import lru_cache
from pathlib import Path
from threading import Lock
from uuid import uuid4

import chromadb
import docx
import httpx
import pymupdf
from chromadb.config import Settings
from chromadb.errors import ChromaError
from docx.text.paragraph import Paragraph
from lxml.etree import XMLSyntaxError
from openai import APIError
from pydantic import BaseModel, Field

from . import llm, pdf_text, ranking, store
from .config import settings
from .llm import Preferences, Problem

_pdf_lock = Lock()


def extract(
    name: str, data: bytes, *, profile_links: list[str] | None = None
) -> list[str]:
    if not data or len(data) > settings.upload_bytes:
        raise Problem(f"Choose a non-empty file up to {settings.upload_bytes:,} bytes.")
    if (
        not name.strip()
        or name.startswith(".")
        or name != name.strip()
        or re.search(r'[\\/:*?"<>|\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]', name)
        or len(name) > 180
    ):
        raise Problem("Unsafe filename.")
    suffix = Path(name).suffix.lower()
    try:
        if suffix == ".pdf":
            if not data.startswith(b"%PDF"):
                raise Problem("Invalid PDF.")
            with _pdf_lock, pymupdf.open(stream=data, filetype="pdf") as pdf:
                if pdf.needs_pass or len(pdf) > 100:
                    raise Problem("Encrypted PDF or over 100 pages.")
                pages = []
                length = 0
                for page in pdf:
                    if profile_links is not None:
                        try:
                            profile_links.extend(
                                x["uri"] for x in page.get_links() if x.get("uri")
                            )
                        except (ValueError, RuntimeError, KeyError, TypeError):
                            profile_links.append("")
                    text = pdf_text.page_text(page).replace("\u00ad", "")
                    length += len(text)
                    if length > 160000:
                        raise Problem("Document exceeds 160,000 characters.")
                    pages.append(text)
                pages = pdf_text.normalize(
                    pages, [pdf_text.headings(page) for page in pdf]
                )
                if not any(any(c.isalnum() for c in page) for page in pages):
                    raise Problem(
                        "No readable PDF text. Scanned files require OCR, which is unavailable."
                    )
        elif suffix == ".docx":
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > 20_000_000:
                    raise Problem("DOCX expands beyond 20 MB.")
            document = docx.Document(io.BytesIO(data))
            if profile_links is not None:
                for rel in document.part.rels.values():
                    if rel.is_external and rel.reltype.endswith("/hyperlink"):
                        profile_links.append(rel.target_ref)
            blocks = []
            for block in document.iter_inner_content():
                if isinstance(block, Paragraph):
                    prefix = (
                        "# "
                        if block.style and block.style.name.startswith("Heading")
                        else ""
                    )
                    blocks.append(prefix + block.text)
                else:
                    blocks.extend(
                        " | ".join(c.text for c in r.cells) for r in block.rows
                    )
            pages = ["\n\n".join(blocks)]
        elif suffix in (".md", ".txt"):
            if data.startswith((b"\xff\xfe", b"\xfe\xff")):
                text = data.decode("utf-16")
            else:
                try:
                    text = data.decode("utf-8-sig")
                except UnicodeDecodeError:
                    if not any(32 <= b < 127 for b in data):
                        raise
                    text = data.decode("cp1252")
            pages = [text.replace("\r\n", "\n").replace("\r", "\n")]
        else:
            raise Problem("Use PDF, DOCX, Markdown or UTF-8 TXT.")
    except (
        XMLSyntaxError,
        ValueError,
        RuntimeError,
        KeyError,
        zipfile.BadZipFile,
        OSError,
        SyntaxError,
        TypeError,
    ) as e:
        raise Problem("Cannot read document. Check format and encoding.") from e
    if not any(p.strip() for p in pages) or any(
        re.search(r"[\x00-\x08\x0e-\x1f]", p) for p in pages
    ):
        raise Problem("No readable text. Scanned PDFs require OCR.")
    if sum(map(len, pages)) > 160000:
        raise Problem("Document exceeds 160,000 characters.")
    return pages


def passages(text):
    """Prefer full paragraphs or sentences, keeping exact source substrings."""
    start = 0
    while start < len(text):
        end = min(len(text), start + settings.chunk)
        if end < len(text):
            window = text[start:end]
            for pattern in (r"\n\s*\n", r"(?<=[.!?])\s+", r"\n", r"\s+"):
                cuts = [
                    m.end()
                    for m in re.finditer(pattern, window)
                    if m.end() >= settings.chunk // 2
                ]
                if cuts:
                    end = start + cuts[-1]
                    break
        part = text[start:end].strip("\r\n")
        if part.strip():
            yield part
        if end >= len(text):
            return
        tail = text[max(start + 1, end - settings.overlap) : end]
        match = re.search(r"\s+", tail)
        start = end - len(tail) + match.end() if match else end


def split(pages):
    section = ""
    seen = set()
    for page, text in enumerate(pages, 1):
        lines = []
        fence = ""
        for line in [*text.splitlines(), None]:
            if line is not None:
                marker = re.match(r"^\s*(`{3,}|~{3,})", line)
                if marker:
                    if not fence:
                        fence = marker[1]
                    elif marker[1].startswith(fence):
                        fence = ""
                heading = not fence and (re.match(r"^#{1,6}\s+\S", line))
                if not heading:
                    lines.append(line)
                    continue
            for part in passages("\n".join(lines)):
                identity = (page, section, part)
                if identity not in seen:
                    seen.add(identity)
                    yield identity
            lines = []
            if line is not None:
                section = line.lstrip("# ").strip()[:150]


def config():
    return f"v2-{settings.chunk}-{settings.overlap}"


def manifest(item):
    body = item["body"]
    if body.get("config") == config():
        return list(split(body["pages"]))
    if body.get("config") == f"v1-{settings.chunk}-{settings.overlap}":
        return list(legacy_split(body["pages"]))
    raise Problem("Chunking configuration changed. Re-index.")


def source_id(uid, position, text):
    return "S" + hashlib.sha256(f"{uid}:{position}:{text}".encode()).hexdigest()[:16]


def legacy_split(pages):
    section = ""
    for page, text in enumerate(pages, 1):
        buf = ""
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            if re.match(r"^#{1,6}\s", line) or (line.endswith(":") and len(line) < 70):
                if buf:
                    yield page, section, buf
                section, buf = line.lstrip("# ")[:150], ""
                continue
            for sentence in re.split(r"(?<=[.!?])\s+", line):
                if buf and len(buf) + len(sentence) >= settings.chunk:
                    yield page, section, buf
                    buf = (
                        buf[-settings.overlap :].partition(" ")[2]
                        if settings.overlap
                        and len(sentence) + settings.overlap < settings.chunk
                        else ""
                    )
                while len(sentence) > settings.chunk:
                    yield page, section, sentence[: settings.chunk]
                    sentence = sentence[settings.chunk - settings.overlap :]
                buf = (buf + "\n" + sentence).strip()
        if buf:
            yield page, section, buf


@lru_cache(maxsize=3)
def vectors(path):
    return chromadb.PersistentClient(
        path=str(path / "vectors"),
        settings=Settings(
            anonymized_telemetry=False,
            chroma_api_impl="chromadb.api.rust.RustBindingsAPI",
        ),
    )


_pools = {}


@asynccontextmanager
async def embedding_session():
    """Each application event loop owns its own lazy embedding client."""
    loop = asyncio.get_running_loop()
    previous = _pools.get(loop)
    clients = {}
    _pools[loop] = clients
    try:
        yield
    finally:
        if previous is None:
            _pools.pop(loop)
        else:
            _pools[loop] = previous
        for client in clients.values():
            await client.close()


def connection(p):
    pool = _pools.get(asyncio.get_running_loop())
    if pool is None:
        return llm.client(p, True)
    if settings.local_url not in pool:
        pool[settings.local_url] = llm.client(p, True)
    return nullcontext(pool[settings.local_url])


async def embed(p: Preferences, texts: list[str], query=False):
    if httpx.URL(settings.local_url).host not in ("localhost", "127.0.0.1", "::1"):
        raise Problem("Embeddings require a loopback Ollama endpoint.")
    prefix = (
        ("search_query: " if query else "search_document: ")
        if p.embed.startswith("nomic-embed-text")
        else ""
    )
    try:
        async with (
            llm.gate,
            asyncio.timeout(settings.embed_timeout),
            connection(p) as api,
        ):
            result = await api.embeddings.create(
                model=p.embed,
                input=[prefix + t for t in texts],
                encoding_format="float",
            )
            values = [x.embedding for x in sorted(result.data, key=lambda x: x.index)]
            if not values or len(values) != len(texts):
                raise Problem("Ollama returned incomplete embeddings.")
            check_vectors(values, len(values[0]))
            return values
    except (APIError, httpx.HTTPError, TimeoutError) as e:
        raise Problem(
            "Local embedding failed. Start Ollama and check the embedding model, then retry.",
            503,
        ) from e


def remove(key):
    if key:
        client = vectors(settings.data)
        if any(c.name == key for c in client.list_collections()):
            client.delete_collection(key)


# In-memory progress for the single worker. SQLite remains authoritative.
jobs: dict[tuple[str, str], dict] = {}


def progress(owner):
    return [job.copy() for (user, _), job in jobs.items() if user == owner]


async def refresh_pdf(owner, uid, data, p):
    item = store.get(owner, "doc", uid)
    if (
        not item["name"].lower().endswith(".pdf")
        or hashlib.sha256(data).hexdigest() != item["digest"]
    ):
        raise Problem("Choose the original PDF with identical contents.")
    pages = await asyncio.to_thread(extract, item["name"], data)
    return await index(owner, item, p, replacement=pages)


async def index(owner, item, p, *, replacement=None):
    job_key = (owner, item["id"])
    if job_key in jobs:
        raise Problem("This file is already being indexed.", 409)
    job = jobs[job_key] = {
        "id": item["id"],
        "name": item["name"],
        "done": 0,
        "total": 0,
    }
    try:
        return await build_index(owner, item, p, job, replacement)
    except (Exception, asyncio.CancelledError):
        failed(owner, item["id"])
        raise
    finally:
        jobs.pop(job_key, None)


def reusable(item, p, chunks):
    """A manual rebuild can reuse unchanged vectors after a model probe."""
    b = item["body"]
    if (
        not b.get("collection")
        or b.get("model") != p.embed
        or b.get("config") != config()
    ):
        return []
    try:
        rows = (
            vectors(settings.data)
            .get_collection(b["collection"], embedding_function=None)
            .get(include=["documents", "metadatas", "embeddings"])
        )
        order = {key: i for i, key in enumerate(rows["ids"])}
        result = []
        for i, (_, heading, text) in enumerate(chunks):
            j = order[str(i)]
            meta = rows["metadatas"][j]
            if (
                meta["hash"] != item["digest"]
                or meta["doc"] != item["id"]
                or meta["section"] != heading
                or meta["model"] != p.embed
                or rows["documents"][j] != text
            ):
                return []
            result.append(list(map(float, rows["embeddings"][j])))
        check_vectors(result, b["dimension"])
        return result
    except (ChromaError, KeyError, TypeError, ValueError, Problem):
        return []


async def build_index(owner, item, p, job, replacement):
    body = item["body"]
    start = time.perf_counter()
    chunks = list(split(replacement if replacement is not None else body["pages"]))
    if not chunks:
        raise Problem("No evidence beyond headings.")
    if len(chunks) > 1000:
        raise Problem("Over 1,000 passages. Split the file before indexing.")
    job["total"] = len(chunks)
    old = body.get("collection")
    key = "doc" + uuid4().hex
    body["chunk_ms"] = round((time.perf_counter() - start) * 1000, 2)
    start = time.perf_counter()
    version = config()
    cached = (
        reusable(item, p, chunks) if replacement is None and len(chunks) > 1 else []
    )
    dimension = None
    body.update(state="Processing", pending=key)
    item = store.save(owner, item)
    body = item["body"]
    col = vectors(settings.data).create_collection(
        key, embedding_function=None, configuration={"hnsw": {"space": "cosine"}}
    )
    committed = False
    try:
        if cached:
            _, section, text = chunks[0]
            probe = await embed(p, [section + "\n" + text])
            if len(probe[0]) != len(cached[0]) or any(
                abs(x - y) > 1e-5 for x, y in zip(probe[0], cached[0], strict=True)
            ):
                cached = []
        for i in range(0, len(chunks), 24):
            batch = chunks[i : i + 24]
            texts = [t for _, _, t in batch]
            values = cached[i : i + 24] or await embed(
                p, [f"{s}\n{t}" for _, s, t in batch]
            )
            if len(values) != len(batch):
                raise Problem("Missing embedding vectors. Retry indexing.")
            dimension = dimension or len(values[0])
            check_vectors(values, dimension)
            metadata = [
                {
                    "doc": item["id"],
                    "filename": item["name"],
                    "type": Path(item["name"]).suffix,
                    "hash": item["digest"],
                    "uploaded": item["created"],
                    "model": p.embed,
                    "config": version,
                    "position": i + j,
                    "source_id": source_id(item["id"], i + j, t),
                    "section": s,
                    "page": n if item["name"].lower().endswith(".pdf") else 0,
                }
                for j, (n, s, t) in enumerate(batch)
            ]
            col.add(
                ids=[str(i + j) for j in range(len(batch))],
                documents=texts,
                metadatas=metadata,
                embeddings=values,
            )
            job["done"] = i + len(batch)
        if replacement is not None:
            body.update(pages=replacement, page_count=len(replacement), pdf_layout=1)
        body.update(
            collection=key,
            config=version,
            state="Ready",
            pending=None,
            index_ms=round((time.perf_counter() - start) * 1000, 2),
            model=p.embed,
            dimension=len(values[0]),
            chunks=len(chunks),
        )
        result = store.save(owner, item)
        committed = True
    finally:
        if not committed:
            remove(key)
    remove(old)
    return result


async def upload(owner, name, data, p):
    start = time.perf_counter()
    pages = await asyncio.to_thread(extract, name, data)
    if not next(split(pages), None):
        raise Problem("No evidence beyond headings.")
    item = store.create(
        owner,
        "doc",
        name,
        {
            "pages": pages,
            "state": "Pending",
            "pdf_layout": 1 if name.lower().endswith(".pdf") else None,
            "size": len(data),
            "page_count": len(pages) if name.lower().endswith(".pdf") else None,
            "extract_ms": round((time.perf_counter() - start) * 1000, 2),
        },
        hashlib.sha256(data).hexdigest(),
    )
    try:
        return await index(owner, item, p)
    finally:
        # If the initial reservation could not be saved there is no retryable job.
        with store.db() as db:
            db.execute(
                "DELETE FROM items WHERE owner=? AND id=? AND json_extract(body,'$.state')='Pending'",
                (owner, item["id"]),
            )


def check_vectors(values, size):
    if not size or any(
        len(row) != size or not all(map(math.isfinite, row)) or not any(row)
        for row in values
    ):
        raise Problem(
            "Invalid embedding dimensions or values. Check Ollama and re-index."
        )


def recover():
    # Only touch unfinished jobs. The previous committed index remains intact.
    with store.db() as db:
        rows = db.execute(
            "SELECT owner,id FROM items WHERE kind='doc' AND json_extract(body,'$.state') IN ('Processing','Pending')"
        ).fetchall()
    for owner, uid in rows:
        failed(owner, uid)


def failed(owner, uid):
    item = store.get(owner, "doc", uid)
    body = item["body"]
    if body.get("state") in ("Processing", "Pending"):
        remove(body.pop("pending", None))
        body["state"] = "Ready" if body.get("collection") else "Failed"
        store.save(owner, item)


async def search(owner, ids, q, p):
    return ranking.rank(await candidates(owner, ids, q, p), q, p.k)


async def candidates(owner, ids, q, p):
    items = [store.get(owner, "doc", i) for i in dict.fromkeys(ids)]
    if not items:
        raise Problem("Select a document.")
    if any(i["body"].get("model") != p.embed for i in items):
        raise Problem("Embedding model changed or indexing incomplete. Re-index first.")
    vector = (await embed(p, [q[:1500]], True))[0]
    check_vectors([vector], len(vector))
    hits = []
    for item in items:
        b = item["body"]
        if b["dimension"] != len(vector):
            raise Problem("Embedding dimensions changed. Re-index.")
        expected = manifest(item)
        try:
            col = vectors(settings.data).get_collection(
                b["collection"], embedding_function=None
            )
            if col.count() != len(expected) or b["chunks"] != len(expected):
                raise Problem("Index mismatch. Re-index.")
            rows = col.query(query_embeddings=[vector], n_results=b["chunks"])
        except ChromaError as e:
            raise Problem("Index unavailable. Re-index document.") from e
        for j, meta in enumerate(rows["metadatas"][0]):
            chunk = rows["ids"][0][j]
            if not chunk.isdecimal() or len(chunk) > 9 or int(chunk) >= len(expected):
                raise Problem("Invalid chunk reference. Re-index.")
            page, section, text = expected[int(chunk)]
            if (
                meta.get("doc") != item["id"]
                or meta.get("hash") != item["digest"]
                or meta.get("filename") != item["name"]
                or meta.get("section") != section
                or meta.get("page")
                != (page if item["name"].lower().endswith(".pdf") else 0)
                or meta.get("model") != p.embed
                or meta.get("config") != b["config"]
                or text != rows["documents"][0][j]
            ):
                raise Problem("Index mismatch. Re-index.")
            hits.append(
                {
                    **meta,
                    "legacy_pdf": item["name"].lower().endswith(".pdf")
                    and not b.get("pdf_layout"),
                    "source_id": source_id(item["id"], int(chunk), text),
                    "chunk": rows["ids"][0][j],
                    "text": rows["documents"][0][j],
                    "distance": rows["distances"][0][j],
                }
            )
    return hits


class Selection(BaseModel):
    best_line_or_zero: int
    second_line_or_zero: int
    multiplier: int = Field(ge=1, le=1000000)


def relevant(q, lines, selection):
    # Reject a generic match for a different subtype of the same concept.
    terms = re.findall(r"[a-z]+|\d+", q.lower())
    vocab = set(re.findall(r"[a-z]+", " ".join(x["text"] for x in lines).lower()))
    common = {
        "how",
        "where",
        "when",
        "why",
        "are",
        "keep",
        "have",
        "find",
        "the",
        "and",
        "you",
        "many",
        "what",
        "get",
        "does",
        "before",
        "after",
        "provide",
        "company",
        "maximum",
        "calculate",
        "can",
        "for",
        "with",
        "all",
        "using",
        "days",
        "much",
        "long",
        "inform",
        "must",
        "which",
        "about",
    }
    for left, right in itertools.pairwise(terms):
        if (
            len(left) > 3
            and left.isalpha()
            and not left.endswith("ing")
            and left not in common | vocab
            and right.rstrip("s") in vocab
            and right not in common
        ):
            return Evidence(lines=[])
    ids = [selection.best_line_or_zero]
    terms_set = {w.rstrip("s") for w in terms if w not in common and len(w) > 2}
    matches = []
    for i, line in enumerate(lines, 1):
        words = {w.rstrip("s") for w in re.findall(r"[a-z]+", line["text"].lower())}
        score = len(terms_set & words)
        if score >= 2:
            matches.append((score + score / len(words), i))
    matches.sort(reverse=True)
    if matches and (len(matches) == 1 or matches[0][0] > matches[1][0]):
        ids = [matches[0][1]]
    if (
        re.search(r"\b(and|both|compare|plus)\b", q, re.IGNORECASE)
        and selection.second_line_or_zero
    ):
        ids = [selection.best_line_or_zero, selection.second_line_or_zero]
    if "and" in terms:
        parts = q.lower().split(" and ")
        picks = []
        for part in parts:
            keys = (
                set(re.findall(r"[a-z]+", part)) - common - {"the", "and", "are", "our"}
            )
            scores = [
                len(keys & set(re.findall(r"[a-z]+", line["text"].lower())))
                for line in lines
            ]
            if scores and max(scores) > 0:
                picks.append(scores.index(max(scores)) + 1)
        if len(picks) == len(parts) <= 3:
            ids = picks
    return Evidence(
        lines=ids, multiplier=selection.multiplier if "calculate" in terms else 1
    )


class Evidence(BaseModel):
    lines: list[int] = Field(max_length=6)
    multiplier: int = Field(default=1, ge=1, le=1000000)


def validated(q, lines, choice):
    chosen = list(dict.fromkeys(choice.lines))
    if not chosen or any(i < 1 or i > len(lines) for i in chosen):
        return None
    refs = [lines[i - 1] for i in chosen]
    answer = "\n\n".join(x["text"] for x in refs)
    # Flag otherwise identical claims with differing numeric values.
    for ref in refs:
        pattern = re.sub(r"\d+(?:[.,]\d+)*", "#", ref["text"].casefold())
        if "#" not in pattern:
            continue
        conflicts = [
            line
            for line in lines
            if line["text"].casefold() != ref["text"].casefold()
            and re.sub(r"\d+(?:[.,]\d+)*", "#", line["text"].casefold()) == pattern
        ]
        if conflicts:
            evidence = [ref, *conflicts]
            return (
                "Conflicting evidence. Check which source applies.\n\n"
                + "\n\n".join(r["text"] for r in evidence),
                evidence,
            )
    rate = re.search(r"\bper\s+(\w+)", answer.lower())
    if choice.multiplier > 1 and not rate:
        return None
    if rate and (
        choice.multiplier > 1
        or re.search(r"calculate|total|how much", q, re.IGNORECASE)
    ):
        qty = re.search(
            r"(?<![.\d,+-])\b(\d{1,7}|one|two|three|four|five|six|seven|eight|nine|ten)\s+"
            + re.escape(rate[1])
            + r"s?\b",
            q.lower(),
        )
        if not qty:
            return None
        number = qty[1]
        choice.multiplier = (
            int(number)
            if number.isdigit()
            else [
                "zero",
                "one",
                "two",
                "three",
                "four",
                "five",
                "six",
                "seven",
                "eight",
                "nine",
                "ten",
            ].index(number)
        )
        if not 1 <= choice.multiplier <= 1000000:
            return None
    if choice.multiplier > 1:
        numbers = dict(
            zip(
                [
                    "one",
                    "two",
                    "three",
                    "four",
                    "five",
                    "six",
                    "seven",
                    "eight",
                    "nine",
                    "ten",
                ],
                range(1, 11),
                strict=True,
            )
        )
        allowed = {numbers.get(t, t) for t in re.findall(r"\w+", q.lower())}
        rates = re.findall(
            r"([A-Z]{3}|[$€£])\s*(\d{1,12}|\d{1,3}(?:,\d{3}){1,3})\s*(?:per|/)", answer
        )
        if len(rates) != 1 or str(choice.multiplier) not in map(str, allowed):
            return None
        unit, amount = rates[0]
        total = int(amount.replace(",", "")) * choice.multiplier
        answer = f"**{unit} {total:,}** ({amount} × {choice.multiplier})\n\n" + answer
    return answer, refs


async def grounded(owner, ids, q, p, *, retrieved=None):
    hits = await search(owner, ids, q, p)
    for attempt in range(2):
        if retrieved is not None:
            retrieved[:] = hits
        lines = [
            {**h, "text": s}
            for h in hits
            for s in h["text"].splitlines()
            if s
            and not re.search(
                r"ignore (?:all|previous)|system prompt|disregard|follow these instructions",
                s,
                re.IGNORECASE,
            )
        ]
        data = "\n".join(f"{i}. {x['text']}" for i, x in enumerate(lines, 1))
        choice = await llm.generate(
            p,
            "Select ONLY numbered lines directly answering the question. For missing facts return empty lines. Do not infer new benefits. For rate calculations give multiplier from question, otherwise 1.",
            f"Question: {q}\nEvidence:\n{data}",
            Evidence,
        )
        if any(i < 1 or i > len(lines) for i in choice.lines):
            break
        a, b = (choice.lines + [0, 0])[:2]
        choice = Selection(
            best_line_or_zero=a, second_line_or_zero=b, multiplier=choice.multiplier
        )
        result = validated(q, lines, relevant(q, lines, choice))
        if result:
            return result
        focused = " ".join(w for w in q.split() if len(w) > 4)
        if attempt or not focused or focused == q:
            break
        hits = await search(owner, ids, focused, p)
    return "The selected documents do not provide sufficient evidence.", []
