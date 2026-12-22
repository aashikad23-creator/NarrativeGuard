from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .llm import deep_review
from .rag import retrieve
from .story import Studio, check_scene

ROOT = Path(__file__).parent
app = FastAPI(title="NarrativeGuard")
studio = Studio((ROOT.parent / "examples/bible.yaml").read_text())


class Bible(BaseModel):
    text: str


class Scene(BaseModel):
    text: str
    branch: str = "canon"


class Fork(BaseModel):
    source: str
    name: str


def graph(branch):
    if branch not in studio.branches:
        raise HTTPException(404, "No such branch")
    return studio.branches[branch]


@app.get("/")
def home():
    return FileResponse(ROOT / "static/index.html")


@app.post("/bible")
def upload(b: Bible):
    global studio
    try:
        studio = Studio(b.text)
    except Exception as e:
        raise HTTPException(400, f"Could not read bible: {e}")
    return studio.state("canon")


@app.get("/state/{branch}")
def state(branch: str):
    graph(branch)
    return studio.state(branch)


@app.post("/check")
def check(s: Scene):
    return {"issues": check_scene(graph(s.branch), s.text)[1]}


@app.post("/commit")
def commit(s: Scene):
    graph(s.branch)
    issues = studio.commit(s.branch, s.text)
    return {"committed": not issues, "issues": issues}


@app.post("/fork")
def fork(f: Fork):
    graph(f.source)
    try:
        studio.fork(f.source, f.name)
    except ValueError as e:
        raise HTTPException(409, str(e))
    return {"branches": list(studio.branches)}


@app.post("/review")
def review(s: Scene):
    graph(s.branch)
    try:
        return {"review": deep_review(retrieve(studio.bible, s.text), studio.state(s.branch), s.text)}
    except Exception as e:
        raise HTTPException(503, f"AI review unavailable: {e}")
