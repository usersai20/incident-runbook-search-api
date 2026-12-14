import re
from dataclasses import dataclass
from threading import Lock

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

FALLBACK = "I couldn’t find this in the runbooks."
STOP = set("""a an the what where how why do does did to i should we check first
is are was were has have after for my our in of on at with can you and it same""".split())


class Document(BaseModel):
    name: str = Field(pattern=r"^[a-z0-9_-]{1,80}\.md$")
    markdown: str = Field(max_length=50000)


class Query(BaseModel):
    question: str = Field(pattern=r"\S", max_length=500)


def terms(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


@dataclass
class Section:
    heading: str
    body: str
    title_words: set
    words: set


def parse(doc):
    title, *parts = re.split(r"(?m)^##[ \t]+", doc.markdown)
    if not parts or not re.fullmatch(r"# [^\n]+", title.strip()):
        raise HTTPException(422, "Expected a # title followed by ## sections")
    sections = {}
    for part in parts:
        heading, _, body = part.partition("\n")
        heading, body = heading.strip(), body.strip()
        if not heading or not body or heading in sections:
            raise HTTPException(422, "Each section needs a unique heading and content")
        labels = terms(title + " " + heading)
        sections[heading] = Section(heading, body, labels, labels | terms(body))
    return list(sections.values())


def search(index, question):
    query = terms(question)
    ranked = []
    for name, sections in index.items():
        for section in sections:
            matches = query & section.words
            if matches:
                score = 2 * len(matches) + len(query & section.title_words)
                ranked.append((score, name, section, matches))
    ranked.sort(key=lambda row: (-row[0], row[1], row[2].heading))
    candidates = list(dict.fromkeys(row[1] for row in ranked))[:3]
    if ranked:
        _, name, section, matches = ranked[0]
        if len(matches) >= 2 and matches == query and query & section.title_words:
            return {"answer": section.body, "citations": [
                {"document": name, "section": section.heading}
            ], "top_documents": candidates}
    return {"answer": FALLBACK, "citations": [], "top_documents": candidates}


def create_app():
    api = FastAPI(title="Incident Runbook Search API")
    index = {}
    lock = Lock()

    @api.post("/documents")
    def index_document(doc: Document):
        """Replace one runbook atomically by filename."""
        sections = parse(doc)
        with lock:
            index[doc.name] = sections
        return {"document": doc.name, "sections": len(sections)}

    @api.post("/ask")
    def ask(query: Query):
        with lock:
            snapshot = index.copy()
        return search(snapshot, query.question)

    return api


app = create_app()
