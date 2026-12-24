#!/usr/bin/env python3
"""Shared Brain — ContextCon prototype core (offline mock of the Meko layer).

Three agents (Vision / Friday / Ultron) share one memory datapack.
The MemoryStore interface mirrors what the Meko MCP/REST layer provides
(add memory, search memory, decision trace); MockMeko stands in until the
real datapack provisioning is fixed (yugabyte/meko#590), then MekoStore
plugs in without changing agent logic.
"""
from dataclasses import dataclass, field

@dataclass
class Memory:
    author: str
    kind: str          # fact | decision | lesson
    text: str
    tags: list = field(default_factory=list)

class MockMeko:
    """In-memory stand-in for a Meko datapack (same verbs as MCP tools)."""
    def __init__(self): self.memories = []
    def add(self, m: Memory): self.memories.append(m); return len(self.memories)
    def search(self, query: str):
        q = set(query.lower().split())
        return [m for m in self.memories if q & set(m.text.lower().split())]

class Agent:
    def __init__(self, name, store): self.name, self.store = name, store
    def remember(self, kind, text, tags=None):
        self.store.add(Memory(self.name, kind, text, tags or []))
        print(f"[{self.name}] saved {kind}: {text}")
    def recall(self, query):
        hits = self.store.search(query)
        for h in hits:
            print(f"[{self.name}] recall <- ({h.author}/{h.kind}) {h.text}")
        return hits

def main():
    brain = MockMeko()
    vision, friday, ultron = (Agent(n, brain) for n in ("Vision", "Friday", "Ultron"))

    # 1. Vision solves something once...
    vision.remember("lesson", "PC DRAM LED means memory-init stage failed, not dead RAM sticks; cross-test CPU first")
    vision.remember("decision", "Income hunting is zero-budget only; paid entries need received income plus approval")

    # 2. ...Friday never solves it twice: recall before acting.
    hits = friday.recall("DRAM LED RAM")
    assert hits and hits[0].author == "Vision", "shared recall failed"

    # 3. Ultron checks a decision trace before spending.
    hits = ultron.recall("zero-budget paid entries")
    assert hits and hits[0].kind == "decision", "decision trace failed"

    print("\nOK: 3 agents, 1 shared brain — solved once, recalled by the others.")

if __name__ == "__main__":
    main()
