import asyncio
import io

import docx
import pymupdf
import pytest

from backend import rag, store
from backend.llm import Preferences, Problem


@pytest.mark.parametrize(
    "name,data",
    [
        ("../bad.txt", b"a"),
        ("a.pdf", b"bad"),
        ("f.txt", b""),
        ("f.exe", b"x"),
        ("f.txt", bytes([255])),
        ("a.docx", b"bad"),
    ],
)
def test_reject(name, data):
    with pytest.raises(Problem):
        rag.extract(name, data)


def test_formats():
    d = docx.Document()
    d.add_paragraph("Hello")
    b = io.BytesIO()
    d.save(b)
    assert rag.extract("a.docx", b.getvalue()) == ["Hello"]
    with pymupdf.open() as pdf:
        pdf.new_page().insert_text((50, 50), "Sample")
        assert "Sample" in rag.extract("a.pdf", pdf.tobytes())[0]
    assert list(rag.split(["# Title"])) == []


def test_validation():
    lines = [{"text": "unrelated"}, {"text": "Food costs INR 800 per day."}]
    assert not rag.validated("q", lines, rag.Evidence(lines=[3]))
    assert not rag.validated("q", lines, rag.Evidence(lines=[2], multiplier=5))
    answer, refs = rag.validated(
        "five days", lines, rag.Evidence(lines=[2], multiplier=5)
    )
    assert "4,000" in answer and "unrelated" not in answer and refs == lines[1:]


def test_index(local, monkeypatch):
    async def fake(p, texts, query=False):
        return [[1.0, 0.0] for _ in texts]

    monkeypatch.setattr(rag, "embed", fake)
    p = Preferences()
    data = b"# Title\nA sentence."
    item = asyncio.run(rag.upload(local, "notes.md", data, p))
    with pytest.raises(Problem):
        asyncio.run(rag.upload(local, "same.md", data, p))
    ids = [item["id"]]
    assert asyncio.run(rag.search(local, ids, "A", p))[0]["section"] == "Title"
    with pytest.raises(Problem):
        asyncio.run(rag.search("other", ids, "q", p))
    with pytest.raises(Problem):
        asyncio.run(rag.search(local, ids, "q", Preferences(embed="new")))
    new = asyncio.run(rag.index(local, item, p))
    rag.remove(new["body"]["collection"])
    assert not rag.vectors(store.settings.data).list_collections()


def test_missing_subtype():
    choice = rag.Selection(best_line_or_zero=1, second_line_or_zero=0, multiplier=1)
    assert not rag.relevant(
        "How many maternity leaves?", [{"text": "Sick leave is 1 day"}], choice
    ).lines
