import pytest
from fastapi.testclient import TestClient

from src.api import main
from src.database.sqlite_store import SQLiteStore
from src.service import TalentService

BACKEND = "Ayşe Işık\nayse@example.com\nBECERİLER\nPython, FastAPI, Docker, PostgreSQL\nPython ile web servisleri geliştirdim."
FRONTEND = "Ali Demir\nali@example.com\nBECERİLER\nReact, TypeScript, CSS\nReact ile arayüz geliştirdim."
JOB = {"title": "Python Geliştirici", "company": "Örnek A.Ş.", "description": "Python, FastAPI ve Docker bilen geliştirici"}


@pytest.fixture
def open_client(tmp_path, embeddings):
    def factory():
        app = main.create_app(lambda: TalentService(SQLiteStore(tmp_path / "t.db"), embeddings))
        return TestClient(app, base_url="http://localhost:8000")
    return factory


@pytest.fixture
def client(open_client):
    with open_client() as c:
        yield c


def upload(client, text, name="cv.txt", path="/resumes"):
    return client.post(path, files={"file": (name, text.encode())})


def test_full_flow_and_restart(open_client):
    with open_client() as client:
        assert upload(client, FRONTEND).status_code == 201
        ayse = upload(client, BACKEND).json()
        assert ayse["name"] == "Ayşe Işık" and "embedding" not in ayse
        job = client.post("/jobs", json=JOB).json()
        assert job["skills"] == ["Python", "FastAPI", "Docker"]

    with open_client() as client:  # servis yeniden başladı
        assert client.get("/stats").json() == {"resumes": 2, "jobs": 1, "email_enabled": False}
        best, other = client.post("/find-matches", json={"job_id": job["id"]}).json()
        assert best["name"] == "Ayşe Işık" and best["missing_skills"] == [] and best["score"] > other["score"]
        assert other["missing_skills"] == ["Python", "FastAPI", "Docker"]

        assert client.delete(f"/resumes/{ayse['id']}").status_code == 204
        assert [m["name"] for m in client.post("/find-matches", json={"job_id": job["id"]}).json()] == ["Ali Demir"]


def test_parse_does_not_save(client):
    assert upload(client, BACKEND, path="/parse-cv").json()["skills"]
    assert client.get("/resumes").json() == []


def test_errors_are_explained(client):
    assert "PDF, DOCX ve TXT" in upload(client, "x", "cv.exe").json()["detail"]
    assert upload(client, "a" * (main.MAX_FILE_BYTES + 1)).status_code == 413
    assert client.post("/find-matches", json={"job_id": "yok"}).status_code == 404
    assert client.post("/find-matches", json={}).status_code == 422
    assert client.post("/find-matches", json={"job_description": "Python"}).json() == []


def test_other_sites_are_rejected(client):
    assert client.get("/resumes", headers={"host": "kotu.example"}).status_code == 400
    assert client.post("/jobs", json=JOB, headers={"origin": "https://kotu.example"}).status_code == 403
    assert client.post("/jobs", json=JOB, headers={"origin": "http://localhost:8000"}).status_code == 201


def test_email(client, monkeypatch):
    resume = upload(client, BACKEND).json()
    job = client.post("/jobs", json=JOB).json()
    url, body = f"/resumes/{resume['id']}/notify", {"job_id": job["id"]}
    assert client.post(url, json=body).status_code == 409

    sent = []

    class FakeSMTP:
        def __init__(self, *args, **kwargs): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def starttls(self): pass
        def login(self, *args): pass
        def send_message(self, message): sent.append(message)

    monkeypatch.setattr("src.notifications.notifier.smtplib.SMTP", FakeSMTP)
    client.app.state.notifier.username = client.app.state.notifier.password = "x"
    assert client.post(url, json=body).status_code == 204
    assert sent[0]["To"] == "ayse@example.com" and "Python Geliştirici" in sent[0]["Subject"]


def test_panel_opens(client):
    assert "TalentMatch" in client.get("/").text
