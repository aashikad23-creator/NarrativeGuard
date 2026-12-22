"""Optional deeper review: retrieved bible passages + graph state -> Claude."""
import json
import os


def deep_review(passages, state, scene):
    import anthropic

    prompt = (
        "You are a script continuity editor. Using only the canon below, list "
        "contradictions and out-of-character dialogue in the draft. Cite the canon "
        "for each. If there are none, say so.\n\n"
        f"<canon>\n{chr(10).join(passages)}\n</canon>\n"
        f"<state>\n{json.dumps(state)}\n</state>\n<draft>\n{scene}\n</draft>"
    )
    msg = anthropic.Anthropic().messages.create(
        model=os.getenv("NG_MODEL", "claude-sonnet-5-5"),
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.text for b in msg.content if b.type == "text")
