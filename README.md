# NarrativeGuard
Screenplay continuity and story-bible AI co-writer.

## Features
- Knowledge graph of character state, relationships and timeline
- Checks as you type: dead characters, location, secrets not yet learned, banned phrases, world rules
- What-if branches that only accept scenes passing the checks
- Optional AI review (retrieval over the bible + Claude) for subtler voice and canon problems

## Run
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload                       # open http://localhost:8000
    python -m pytest
For AI review, set `ANTHROPIC_API_KEY` (and optionally `NG_MODEL`).

## Scene syntax
    @location Lighthouse
    MARA: Dialogue line.
    !moves Jon Harbor
    !learns Mara sent_signal
    !dies Jon

See `examples/bible.yaml` for the bible format.

## Limits and roadmap
This is a prototype: state is in memory, one user, rule checks use keyword matching, retrieval is TF-IDF, and the graph is not yet visualised.
Next: persistent storage, embeddings, LLM fact extraction from prose bibles, graph view, PDF/Fountain import.
