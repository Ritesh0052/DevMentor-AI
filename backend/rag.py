"""Per-document vector collections with SQLite as the authoritative manifest."""

import hashlib
import io
import itertools
import re
import zipfile
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

import chromadb
import docx
import httpx
import pymupdf
from chromadb.config import Settings
from chromadb.errors import ChromaError
from lxml.etree import XMLSyntaxError
from openai import APIError
from pydantic import BaseModel, Field

from . import llm, store
from .config import settings
from .llm import Preferences, Problem


def extract(name: str, data: bytes) -> list[str]:
    if not data or len(data) > 5_000_000:
        raise Problem("Choose a non-empty file up to 5 MB.")
    if re.search(r"[\\/:*\x00]", name) or len(name) > 180:
        raise Problem("Unsafe filename.")
    suffix = Path(name).suffix.lower()
    try:
        if suffix == ".pdf":
            if not data.startswith(b"%PDF"):
                raise Problem("Invalid PDF.")
            with pymupdf.open(stream=data, filetype="pdf") as pdf:
                if pdf.needs_pass or len(pdf) > 100:
                    raise Problem("Encrypted PDF or over 100 pages.")
                pages = [page.get_text() for page in pdf]
        elif suffix == ".docx":
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > 20_000_000:
                    raise Problem("DOCX expands beyond 20 MB.")
            document = docx.Document(io.BytesIO(data))
            pages = [
                "\n\n".join(
                    [p.text for p in document.paragraphs]
                    + [
                        " | ".join(c.text for c in r.cells)
                        for t in document.tables
                        for r in t.rows
                    ]
                )
            ]
        elif suffix in (".md", ".txt"):
            pages = [data.decode("utf-8-sig")]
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
    if not any(p.strip() for p in pages) or any("\x00" in p for p in pages):
        raise Problem("No readable text. Scanned PDFs require OCR.")
    if sum(map(len, pages)) > 160000:
        raise Problem("Document exceeds 160,000 characters.")
    return pages


def split(pages):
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


async def embed(p: Preferences, texts: list[str], query=False):
    prefix = (
        ("search_query: " if query else "search_document: ")
        if p.embed.startswith("nomic-embed-text")
        else ""
    )
    try:
        async with llm.gate, llm.client(p, True) as api:
            result = await api.embeddings.create(
                model=p.embed,
                input=[prefix + t for t in texts],
                encoding_format="float",
            )
            return [x.embedding for x in result.data]
    except (APIError, httpx.HTTPError) as e:
        raise llm.provider_error(e) from e


def remove(key):
    if key:
        client = vectors(settings.data)
        if any(c.name == key for c in client.list_collections()):
            client.delete_collection(key)


# In-memory progress for the single worker. SQLite remains authoritative.
jobs: dict[tuple[str, str], dict] = {}


def progress(owner):
    return [job.copy() for (user, _), job in jobs.items() if user == owner]


async def index(owner, item, p):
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
        return await build_index(owner, item, p, job)
    finally:
        jobs.pop(job_key, None)


async def build_index(owner, item, p, job):
    body = item["body"]
    chunks = list(split(body["pages"]))
    if not chunks:
        raise Problem("No evidence beyond headings.")
    job["total"] = len(chunks)
    old = body.get("collection")
    key = "doc" + uuid4().hex
    config = f"v1-{settings.chunk}-{settings.overlap}"
    col = vectors(settings.data).create_collection(
        key, embedding_function=None, configuration={"hnsw": {"space": "cosine"}}
    )
    committed = False
    try:
        for i in range(0, len(chunks), 24):
            batch = chunks[i : i + 24]
            texts = [t for _, _, t in batch]
            values = await embed(p, [f"{s}\n{t}" for _, s, t in batch])
            metadata = [
                {
                    "doc": item["id"],
                    "filename": item["name"],
                    "type": Path(item["name"]).suffix,
                    "hash": item["digest"],
                    "uploaded": item["created"],
                    "model": p.embed,
                    "config": config,
                    "section": s,
                    "page": n if item["name"].lower().endswith(".pdf") else 0,
                }
                for n, s, _ in batch
            ]
            col.add(
                ids=[str(i + j) for j in range(len(batch))],
                documents=texts,
                metadatas=metadata,
                embeddings=values,
            )
            job["done"] = i + len(batch)
        body.update(
            collection=key,
            config=config,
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
    pages = extract(name, data)
    item = store.create(
        owner, "doc", name, {"pages": pages}, hashlib.sha256(data).hexdigest()
    )
    try:
        return await index(owner, item, p)
    finally:
        # Delete only the uncommitted reservation. A failed SQLite save may
        # already have mutated the in-memory body.
        with store.db() as db:
            db.execute(
                "DELETE FROM items WHERE owner=? AND kind='doc' AND id=? AND json_extract(body,'$.collection') IS NULL",
                (owner, item["id"]),
            )


async def search(owner, ids, q, p):
    items = [store.get(owner, "doc", i) for i in dict.fromkeys(ids)]
    if not items:
        raise Problem("Select a document.")
    if any(i["body"].get("model") != p.embed for i in items):
        raise Problem("Embedding model changed or indexing incomplete. Re-index first.")
    vector = (await embed(p, [q[:1500]], True))[0]
    hits = []
    for item in items:
        b = item["body"]
        if b["dimension"] != len(vector):
            raise Problem("Embedding dimensions changed. Re-index.")
        if b["config"] != f"v1-{settings.chunk}-{settings.overlap}":
            raise Problem("Chunking configuration changed. Re-index.")
        expected = list(split(b["pages"]))
        try:
            col = vectors(settings.data).get_collection(
                b["collection"], embedding_function=None
            )
            rows = col.query(query_embeddings=[vector], n_results=min(b["chunks"], p.k))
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
                    "chunk": rows["ids"][0][j],
                    "text": rows["documents"][0][j],
                    "distance": rows["distances"][0][j],
                }
            )
    return sorted(hits, key=lambda h: h["distance"])[: p.k]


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
