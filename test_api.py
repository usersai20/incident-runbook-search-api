import pytest
from fastapi.testclient import TestClient

from app import create_app
from evaluate import ROOT, cases, seed


@pytest.fixture(scope="module")
def client():
    api = TestClient(create_app())
    seed(api)
    return api


@pytest.mark.parametrize("case", cases(), ids=lambda row: row["question"])
def test_evidence(client, case):
    response = client.post("/ask", json={"question": case["question"]})
    assert response.status_code == 200
    result = response.json()
    docs = result["top_documents"]
    assert len(set(docs)) == len(docs) <= 3
    name, heading = case["document"], case["section"]
    if not name:
        assert result["answer"] == "I couldn’t find this in the runbooks."
        assert result["citations"] == []
        return
    assert name in docs
    assert result["citations"] == [{"document": name, "section": heading}]
    source = (ROOT / "runbooks" / name).read_text(encoding="utf8")
    expected = source.split("## " + heading + "\n")[1].split("\n## ")[0].strip()
    assert result["answer"] == expected


def test_replace_and_invalid_update():
    api = TestClient(create_app())

    def ask():
        return api.post("/ask", json={"question": "disk pressure"}).json()

    def upload(text):
        return api.post("/documents", json={"name": "host.md", "markdown": text})

    assert not ask()["top_documents"]
    assert upload("# Host\n## Disk pressure\nInspect usage.").status_code == 200
    assert upload("# Host\n## Empty").status_code == 422
    assert ask()["answer"] == "Inspect usage."
    assert upload("# Host\n## CPU load\nInspect processes.").status_code == 200
    assert not ask()["top_documents"]


def test_weak_evidence(client):
    assert client.post("/ask", json={"question": "  "}).status_code == 422
    result = client.post("/ask", json={"question": "Kafka?"}).json()
    assert result["top_documents"] == ["kafka.md"]
    assert not result["citations"]


def test_top_three_rank_distinct_documents():
    api = TestClient(create_app())
    for name, headings in {
        "a.md": ["Queue backlog", "Queue backlog growth"],
        "b.md": ["Queue depth"],
        "c.md": ["Queue age"],
        "d.md": ["Queue rate"],
    }.items():
        markdown = "# Worker\n" + "".join(
            f"## {heading}\nInspect metrics.\n" for heading in headings
        )
        api.post("/documents", json={"name": name, "markdown": markdown}).raise_for_status()

    result = api.post("/ask", json={"question": "Queue backlog growth?"}).json()
    assert result["top_documents"] == ["a.md", "b.md", "c.md"]
    assert result["citations"] == [{"document": "a.md", "section": "Queue backlog growth"}]
