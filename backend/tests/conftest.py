import pytest

from backend import store


@pytest.fixture
def local(tmp_path, monkeypatch):
    monkeypatch.setattr(store.settings, "data", tmp_path)
    monkeypatch.setattr(store.settings, "auth", False)
    monkeypatch.setattr(store.settings, "provider", "local")
    store.init()
    return "local"
