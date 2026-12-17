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


def test_embedded_only(local, monkeypatch):
    import orjson

    from backend.main import app

    def forbidden(*args, **kwargs):
        pytest.fail("Unexpected orjson serialization on the embedded path")

    monkeypatch.setattr(orjson, "loads", forbidden)
    monkeypatch.setattr(orjson, "dumps", forbidden)
    monkeypatch.setenv("CHROMA_API_IMPL", "chromadb.api.fastapi.FastAPI")
    client = rag.vectors(store.settings.data)
    assert client.get_settings().chroma_api_impl == "chromadb.api.rust.RustBindingsAPI"
    assert not any("/tenants/" in path for path in app.openapi()["paths"])

    async def embed(p, texts, query=False):
        return [[0.5, 0.5] for _ in texts]

    monkeypatch.setattr(rag, "embed", embed)
    p = Preferences()
    doc = asyncio.run(rag.upload(local, "policy.txt", b"Embedded vector search.", p))
    assert (
        asyncio.run(rag.search(local, [doc["id"]], "vector", p))[0]["doc"] == doc["id"]
    )
    monkeypatch.setattr(rag, "embed", forbidden)
    with pytest.raises(Problem) as denied:
        asyncio.run(rag.search("other", [doc["id"]], "vector", p))
    assert denied.value.status == 404
    rag.remove(doc["body"]["collection"])


def test_failed_index_rollback(local, monkeypatch):
    async def fake(p, texts, query=False):
        assert rag.progress(local)[0]["total"] == 1
        assert not rag.progress("other")
        return [[1.0, 0.0]]

    def fail(*args):
        raise Problem("Concurrent change")

    monkeypatch.setattr(rag, "embed", fake)
    monkeypatch.setattr(store, "save", fail)
    with pytest.raises(Problem, match="Concurrent"):
        asyncio.run(rag.upload(local, "notes.txt", b"One paragraph.", Preferences()))
    assert not rag.progress(local)
    assert not store.listing(local, "doc")
    assert not rag.vectors(store.settings.data).list_collections()


def test_numeric_conflict_and_units():
    facts = [
        {"text": "Deposit is USD 60 per night."},
        {"text": "Deposit is USD 90 per night."},
    ]
    answer, refs = rag.validated(
        "Calculate deposit for two nights", facts, rag.Evidence(lines=[2])
    )
    assert "Conflicting" in answer and len(refs) == 2 and "180" not in answer
    for qty in ("-5 nights", "1.5 nights", "five weeks", "0 nights"):
        assert not rag.validated(
            "Calculate deposit for " + qty,
            facts[:1],
            rag.Evidence(lines=[1], multiplier=5),
        )


def test_bad_reference_never_replaced_by_word_match(monkeypatch):
    async def lookup(*args):
        return [{"text": "Return shipping takes four days."}]

    async def select(*args):
        return rag.Evidence(lines=[1, 999])

    monkeypatch.setattr(rag, "search", lookup)
    monkeypatch.setattr(rag.llm, "generate", select)
    answer, refs = asyncio.run(
        rag.grounded(
            "local", ["id"], "How long does return shipping take?", Preferences()
        )
    )
    assert "sufficient evidence" in answer and not refs


def test_manifest_checks(local, monkeypatch):
    async def embed(p, texts, query=False):
        return [[1.0, 0.0] for _ in texts]

    monkeypatch.setattr(rag, "embed", embed)
    p = Preferences()
    item = asyncio.run(
        rag.upload(local, "source.md", b"# Current\nDoors open at noon.", p)
    )
    uid = item["id"]

    def search():
        return asyncio.run(rag.search(local, [uid], "time", p))

    with monkeypatch.context() as m:
        m.setattr(rag.settings, "chunk", 450)
        with pytest.raises(Problem, match="configuration"):
            search()

    async def changed(*args):
        return [[1.0, 0.0, 0.0]]

    with monkeypatch.context() as m:
        m.setattr(rag, "embed", changed)
        with pytest.raises(Problem, match="dimensions"):
            search()
    collection = rag.vectors(rag.settings.data).get_collection(
        item["body"]["collection"], embedding_function=None
    )
    collection.update(ids=["0"], metadatas=[{"page": 99}])
    with pytest.raises(Problem, match="mismatch"):
        search()
    rag.remove(item["body"]["collection"])
