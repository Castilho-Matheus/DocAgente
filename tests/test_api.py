from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_pergunta_sem_base_recusa():
    r = client.post("/perguntas", json={"texto": "previsao do tempo amanha"})
    assert r.json()["fontes"] == []
