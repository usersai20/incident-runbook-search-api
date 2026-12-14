import csv
from pathlib import Path

from fastapi.testclient import TestClient

from app import FALLBACK, create_app

ROOT = Path(__file__).parent


def seed(client):
    for path in sorted((ROOT / "runbooks").glob("*.md")):
        client.post("/documents", json={
            "name": path.name, "markdown": path.read_text(encoding="utf8")
        }).raise_for_status()


def cases():
    with (ROOT / "questions.csv").open(encoding="utf8") as data:
        return list(csv.DictReader(data))


if __name__ == "__main__":
    client = TestClient(create_app())
    seed(client)
    hits = correct = declines = supported = unsupported = 0
    for case in cases():
        result = client.post("/ask", json={"question": case["question"]}).raise_for_status().json()
        if case["document"]:
            supported += 1
            hits += case["document"] in result["top_documents"]
            correct += result["citations"] == [{
                "document": case["document"], "section": case["section"]
            }]
        else:
            unsupported += 1
            declines += result["answer"] == FALLBACK and not result["citations"]
    print(f"Hit@3 {hits}/{supported} | Correct citation {correct}/{supported} | "
          f"Correct refusal {declines}/{unsupported}")
