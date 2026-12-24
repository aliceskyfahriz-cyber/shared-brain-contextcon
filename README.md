# Shared Brain — one memory for a fleet of personal agents

**ContextCon (Remember Everything) submission — Fahriz Jaelani, solo.**

Three personal AI agents — **Vision** (planner), **Friday** (home/WhatsApp
agent) and **Ultron** (local automation) — share **one Meko datapack** as
their context layer. A problem solved once is never solved twice, and every
decision carries its trace: who decided, what kind of memory it is, and why.

This is not a toy scenario. The three agents are real, run on different
machines (cloud, a home STB, a desktop PC), and until now shared context
through a hand-maintained Obsidian vault. Shared Brain reimplements that
pattern on Meko so the memory is searchable, scored, and shared by design
instead of by file sync.

## What the demo shows

`meko_local.py` runs the whole story against a **real Meko datapack**
(`contextcon-shared-brain`):

1. **Vision learns once** — saves a hard-won hardware lesson
   ("DRAM LED = memory-init stage failed, not dead RAM; cross-test the CPU
   memory controller first") and a standing decision
   ("income hunting is zero-budget only…").
2. **Friday recalls before acting** — a different agent, same datapack,
   semantic search returns Vision's lesson with a relevance score.
3. **Ultron checks the decision trace** — before spending anything, it
   recalls the zero-budget decision, including who made it and when.
4. **Reality changes, history doesn't** — Friday appends an *update*
   (the cross-test proved the CPU was at fault); Vision's next recall
   surfaces the update. Memories are append-only; corrections are new
   memories, never silent edits.

Assertions in the script fail loudly if any recall misses, so a green run
is proof, not a screenshot.

## Why local Meko

During the hackathon, **Meko Cloud datapack creation was broken for new
free accounts** — HTTP 500 in both the portal and the REST API, reported
as [yugabyte/meko#590](https://github.com/yugabyte/meko/issues/590) and
confirmed by other entrants. Rather than wait, this project pivoted to
the **official open-source local Meko build** (v1.20261215.0,
checksum-verified), which runs the same datapack model.

The agent code depends only on two verbs — `add_memory` / `search` —
which map 1:1 to Meko Cloud's MCP tools and REST endpoints
(`POST /keep-as-memory`, `GET /memories?datapack_id=…`). Moving to cloud
when provisioning is fixed is a store swap, not a rewrite. `demo.py`
shows the same agent logic against an in-memory mock with the identical
interface.

## Update 25 Dec 2026 — cloud datapack verified

Meko Cloud provisioning recovered overnight: the cloud datapack
`contextcon-shared-brain` (id `c667ca6b-738d-4100-9151-4dd3b10d5856`,
owner Fahriz Jaelani) was created via REST on 25 Dec 2026 00:27 WIB,
and verified end-to-end the same morning over the cloud MCP endpoint
(`https://mcp.mekodata.ai/mcp`):

- `memory_add` ×2 — Vision's `[Vision/lesson]` DRAM-LED lesson and
  `[Vision/decision]` zero-budget rule, both `event: ADD`.
- `memory_search` as Friday: "DRAM LED RAM sticks motherboard boot
  failure" → Vision's lesson, **score 0.668**.
- `memory_search` as Ultron: "zero-budget paid entry approval spending
  rule" → Vision's decision, **score 0.541**.
- `datapack_describe`: status `active`, `memory_count: 2`; REST
  `GET /memories` confirms both rows with author/conversation
  provenance.

Full transcript: `docs/cloud-verification.txt`. The local-Meko demo
below remains the reproducible offline path; the cloud datapack is the
same store model, now live — exactly the store swap this design
promised.

## Run it

Requirements: Python 3.9+, and Meko installed
(`curl -fsSL https://mekodata.ai/install.sh | sh`).

```bash
meko start                 # start local Meko
python3 meko_local.py      # creates datapack if missing, runs the demo
python3 demo.py            # offline version, no Meko needed
```

Optional env: `MEKO_HOME` (data dir), `MEKO_DATAPACK` (datapack name),
`MEKO_CLI` (path to `meko-cli`).

## Architecture

```
 Vision ──┐
 Friday ──┼── add_memory / search ──►  Meko datapack
 Ultron ──┘                            "contextcon-shared-brain"
                                       [author/kind] text, scored recall
```

- **Memory kinds:** `lesson` (solved problem), `decision` (standing rule
  with provenance), `update` (append-only correction), `fact`.
- **Decision trace:** every memory is prefixed `[author/kind]`, so a
  recall always answers *who* knew this and *what sort* of knowledge it is.
- **Recall-before-act:** agents search the datapack before solving or
  spending; that single habit is what turns three chatbots into one brain.

## Judging map

- **Meko as context layer (30%)** — real datapack, `add_memory`/`search`,
  scored semantic recall, append-only updates.
- **Impact (25%)** — never solve the same problem twice across machines;
  decisions stay enforceable because every agent can recall them.
- **Technical (20%)** — tiny, dependency-free Python; store interface
  mirrors Meko MCP/REST; assertions verify every recall.
- **Innovation (15%)** — a real multi-agent household fleet sharing one
  brain, with decision provenance as a first-class memory kind.
- **Presentation (10%)** — demo video walks the four steps above live.

## Files

- `meko_local.py` — the real thing: 3 agents on a local Meko datapack.
- `demo.py` — offline core with a mock store (same interface).
- `docs/demo-output.txt` — captured output of a verified run.

## License

MIT
