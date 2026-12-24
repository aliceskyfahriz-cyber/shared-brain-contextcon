#!/usr/bin/env python3
"""Shared Brain on real (local, open-source) Meko — ContextCon.

Three personal agents (Vision / Friday / Ultron) share ONE Meko datapack
as their context layer, so a problem solved once is never solved twice
and every decision carries its trace (author + kind + text).

Why local Meko: Meko Cloud datapack creation was broken for new free
accounts during the hackathon (yugabyte/meko#590 — HTTP 500 in portal
and REST). The official open-source local build runs the same datapack
model, so this demo uses it end-to-end. The agent code only depends on
two verbs — add_memory / search — which map 1:1 to Meko Cloud's MCP
tools and REST endpoints, so swapping to cloud is a store change, not
a rewrite.

Run:
    meko start                      # official local Meko
    python3 meko_local.py           # creates the datapack if missing

Env:
    MEKO_HOME        Meko data dir (passed through to meko-cli)
    MEKO_DATAPACK    datapack name (default: contextcon-shared-brain)
    MEKO_CLI         path to meko-cli (default: ~/.local/bin/meko-cli)
"""
import os
import subprocess
import sys

DATAPACK = os.environ.get("MEKO_DATAPACK", "contextcon-shared-brain")
CLI = os.environ.get("MEKO_CLI", os.path.expanduser("~/.local/bin/meko-cli"))


def cli(*args, check=True):
    out = subprocess.run([CLI, *args], capture_output=True, text=True, timeout=120)
    if check and out.returncode != 0:
        raise RuntimeError(
            f"meko-cli {args[0]} failed: {out.stderr.strip() or out.stdout.strip()}"
        )
    return out


class LocalMeko:
    """Real Meko datapack behind add/search verbs (same shape as MCP tools)."""

    def __init__(self, datapack=DATAPACK):
        self.datapack = datapack
        existing = cli("datapacks").stdout
        if datapack not in existing:
            cli("create_datapack", datapack)
            print(f"[Meko] created datapack '{datapack}'")
        else:
            print(f"[Meko] using existing datapack '{datapack}'")

    def add(self, author, kind, text):
        return cli(
            "add_memory", "--datapack", self.datapack, f"[{author}/{kind}] {text}"
        ).stdout.strip()

    def search(self, query):
        return cli(
            "search", "--datapack", self.datapack, "--source", "memory", query
        ).stdout.strip()


class Agent:
    """A personal agent whose memory is the shared datapack, not a silo."""

    def __init__(self, name, store):
        self.name, self.store = name, store

    def remember(self, kind, text):
        self.store.add(self.name, kind, text)
        print(f"[{self.name}] saved {kind}: {text}")

    def recall(self, query):
        hits = self.store.search(query)
        print(f"[{self.name}] recall '{query}' ->\n{hits}")
        return hits


def main():
    brain = LocalMeko()
    vision, friday, ultron = (Agent(n, brain) for n in ("Vision", "Friday", "Ultron"))

    print("\n--- 1. Vision solves something once and writes it to the shared brain")
    vision.remember(
        "lesson",
        "PC DRAM LED means the memory-init stage failed, not dead RAM sticks; "
        "cross-test the CPU memory controller before blaming RAM",
    )
    vision.remember(
        "decision",
        "Income hunting is zero-budget only; a paid entry needs income already "
        "received plus explicit approval (decision by Fahriz, 19 Dec 2026)",
    )

    print("\n--- 2. Friday hits the same symptom later: recall before acting")
    hits = friday.recall("DRAM LED RAM sticks")
    assert "DRAM LED" in hits, "shared recall failed"

    print("\n--- 3. Ultron checks the decision trace before spending anything")
    hits = ultron.recall("zero-budget paid entry approval")
    assert "zero-budget" in hits, "decision recall failed"

    print("\n--- 4. Reality changes: Friday appends an update, nobody edits history")
    friday.remember(
        "update",
        "Update on the DRAM LED lesson: cross-test proved the CPU was at fault; "
        "same board and RAM boot fine with a Ryzen 5 9600X (14 Dec 2026)",
    )
    hits = vision.recall("DRAM LED cross-test CPU 9600X")
    assert "[Friday/update]" in hits, "update recall failed"

    print(
        "\nOK: 3 agents, 1 real Meko datapack — solved once, recalled by the "
        "others, updated without rewriting history."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
