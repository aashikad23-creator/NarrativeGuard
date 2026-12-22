"""Story bible -> knowledge graph, continuity rules and what-if branches."""
import copy
import re
import networkx as nx
import yaml


def load_bible(text):
    b = yaml.safe_load(text)
    if not isinstance(b, dict) or not isinstance(b.get("characters"), dict):
        raise ValueError("Bible needs a 'characters' mapping")
    g = nx.MultiDiGraph()
    for name, c in b["characters"].items():
        c = c or {}
        g.add_node(name.upper(), alive=c.get("alive", True), location=c.get("location"),
                   knows=set(c.get("knows", [])), never_says=c.get("never_says", []),
                   voice=c.get("voice", ""))
    for a, rel, z in b.get("relationships", []):
        g.add_edge(a.upper(), z.upper(), rel=rel)
    g.graph.update(facts=b.get("facts", {}), rules=b.get("rules", []), timeline=[])
    return g


def check_scene(graph, scene):
    """Apply a scene to a copy of the graph. Returns (new_graph, issues).

    Directives: @location X | !dies A | !moves A X | !learns A fact_id
    Dialogue:   NAME: line
    """
    g, issues, here = copy.deepcopy(graph), [], None

    def flag(n, kind, msg):
        issues.append({"line": n, "type": kind, "message": msg})

    for n, raw in enumerate(scene.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        for rule in g.graph["rules"]:
            if re.search(rule["forbid"], line, re.I):
                flag(n, "world rule", rule["message"])
        if line.startswith("@location "):
            here = line[10:].strip()
        elif line.startswith("!"):
            verb, *args = line[1:].split(maxsplit=2)
            who = args[0].upper() if args else ""
            if who not in g or (verb != "dies" and len(args) < 2):
                flag(n, "syntax", f"Unknown character or missing value: {line}")
                continue
            c = g.nodes[who]
            if not c["alive"]:
                flag(n, "timeline", f"{who} is dead and cannot act")
                continue
            if verb == "dies":
                c["alive"] = False
            elif verb == "moves":
                c["location"] = args[1]
            elif verb == "learns":
                c["knows"].add(args[1])
            else:
                flag(n, "syntax", f"Unknown directive: {verb}")
                continue
            g.graph["timeline"].append(line)
        elif m := re.match(r"^([A-Z][A-Z .'-]*):\s*(.+)$", line):
            who, said = m[1].strip(), m[2]
            if who not in g:
                flag(n, "unknown", f"{who} is not in the bible")
                continue
            c = g.nodes[who]
            if not c["alive"]:
                flag(n, "timeline", f"{who} is dead but speaks")
            if here and c["location"] and c["location"].lower() != here.lower():
                flag(n, "location", f"{who} is at {c['location']}, not {here}")
            for phrase in c["never_says"]:
                if re.search(rf"\b{re.escape(phrase)}\b", said, re.I):
                    flag(n, "voice", f"{who} never says “{phrase}”")
            for fid, fact in g.graph["facts"].items():
                if fid not in c["knows"] and any(k.lower() in said.lower() for k in fact["keywords"]):
                    flag(n, "knowledge", f"{who} does not yet know: {fact['text']}")
    return g, issues


class Studio:
    """Holds canon plus named branches. Only clean scenes can be committed."""

    def __init__(self, bible_text):
        self.bible = bible_text
        self.branches = {"canon": load_bible(bible_text)}

    def fork(self, source, name):
        if name in self.branches:
            raise ValueError(f"Branch '{name}' already exists")
        self.branches[name] = copy.deepcopy(self.branches[source])

    def commit(self, branch, scene):
        new, issues = check_scene(self.branches[branch], scene)
        if not issues:
            self.branches[branch] = new
        return issues

    def state(self, branch):
        g = self.branches[branch]
        return {
            "characters": {n: {"alive": d["alive"], "location": d["location"],
                               "knows": sorted(d["knows"])} for n, d in g.nodes(data=True)},
            "relationships": [[a, d["rel"], z] for a, z, d in g.edges(data=True)],
            "timeline": g.graph["timeline"],
        }
