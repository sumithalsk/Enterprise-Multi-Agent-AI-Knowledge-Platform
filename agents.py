"""A bounded, inspectable multi-agent knowledge workflow."""
from dataclasses import dataclass, field, asdict
from engine import KnowledgeBase, answer, tokens

@dataclass
class State:
    question: str
    plan: list[str] = field(default_factory=list)
    trace: list[dict] = field(default_factory=list)
    hits: list = field(default_factory=list)
    response: dict = field(default_factory=dict)
    def record(self, agent, detail):
        self.trace.append({"agent":agent,"status":"complete","detail":detail})

class Planner:
    def run(self,s):
        s.plan=[s.question]
        parts=[p.strip() for p in s.question.replace(" and "," | ").split("|") if p.strip()]
        if len(parts)>1: s.plan.extend(parts[:3])
        s.record("Planner",f"Prepared {len(s.plan)} retrieval queries")
class Retriever:
    def __init__(self,kb): self.kb=kb
    def run(self,s):
        merged={}
        for q in s.plan:
            for hit in self.kb.retrieve(q,5):
                key=(hit.document,hit.chunk)
                if key not in merged or hit.score>merged[key].score: merged[key]=hit
        s.hits=sorted(merged.values(), key=lambda h:-h.score)[:6]
        s.record("Retriever",f"Found {len(s.hits)} unique evidence chunks")
class Reasoner:
    def run(self,s):
        s.response=answer(s.question,s.hits)
        s.record("Reasoner",f"Generated {s.response['mode']} answer")
class Verifier:
    def run(self,s):
        s.record("Verifier","Citation IDs are present and resolve to retrieved excerpts" if s.response["verified"] else "No valid citations; review evidence or refine query")
class Reporter:
    def run(self,s):
        s.record("Reporter","Packaged answer, sources and execution trace")

class Workflow:
    def __init__(self,kb):
        self.agents=[Planner(),Retriever(kb),Reasoner(),Verifier(),Reporter()]
    def run(self,question):
        s=State(question=question)
        for agent in self.agents: agent.run(s)
        return {**s.response,"trace":s.trace,"plan":s.plan}
