# Path 1: New capabilities (discovery only)

Written 2026-11-26. Runs first. Independent of the refactor path; its only hand-off is
`CAPABILITY-MAP.md`, which Path 2 (`.scratch/refactor/PLAN.md`) reads.

Skills used: `research`, `grill-me` only. No specs or tickets come out of this path.

## Goal

A clear picture of which domain capabilities are possible, what each needs, and which
seams the refactor must prepare for them.

## Context to load

- `CLAUDE.md`, `docs/plans/CONTEXT.md`
- `docs/adr/`, especially ADR-0002 (the "not" list) and ADR-0006 (honesty contract)
- `Agentic OS tool matrix.xlsx` in the repo root (805 tools, 57 clusters)

## Skill notes

- `research` spins up a background agent and writes one Markdown file per question,
  from primary sources.
- `grill-me` is user-invoked only (type the slash command yourself) and writes nothing
  on its own, so the prompt below ends by asking for a decision file.

## Step 1: three `/research` runs in parallel

Output folder: `.scratch/capability-discovery/research/`

### 1a. Tool discovery

```
/research Tool discovery for new domain capabilities. Read "Agentic OS tool matrix.xlsx"
(Matrix + Clusters sheets). Shortlist tools from clusters 4B, 4C, 0D, 3A, 3B, 3C, 5A, 5B,
5E, 6D that could power capabilities for this product as defined in CLAUDE.md. For each:
what capability it enables, decision class and gate from the matrix, licence, and whether
it fits the current FastAPI + Neo4j stack. Verify every claim against the tool's own
repo/docs. Save as .scratch/capability-discovery/research/tool-discovery.md.
```

Cluster key: 4B knowledge graphs and GraphRAG, 4C retrieval substrate and stores,
0D embeddings and rerankers, 3A web search and source harvesting, 3B document
processing, 3C research/news/opportunity monitoring, 5A ontology modelling and glossary,
5B constraint and graph validation, 5E evals and harness gates, 6D scheduling and
durable workflows.

### 1b. Domain data sources

```
/research Which public EU funding data sources beyond the Funding & Tenders portal and
CORDIS could extend this product (other programmes, organisation registries, results and
outputs data)? For each: API or dump, licence, update cadence, the join key to our Call,
CordisProject and Organisation nodes. Primary sources only. Save as
.scratch/capability-discovery/research/data-sources.md.
```

### 1c. Alternatives gap

```
/research What do the four alternatives named in CLAUDE.md offer today that we do not,
and what do they still not do? First-party product pages and docs only. Save as
.scratch/capability-discovery/research/alternatives-gap.md.
```

## Step 2: one `/grill-me` session over the findings

```
/grill-me Read .scratch/capability-discovery/research/*.md. Build a candidate list of new
capabilities and grill me on each: which pain (relevance or worth-it) and which user it
serves, whether it breaks ADR-0002 or ADR-0006, what data and tools it needs, and what it
requires from the codebase. When we finish, write CAPABILITY-MAP.md in
.scratch/capability-discovery/ with a verdict per capability (now / later / no) and a
"seams the refactor must provide" list.
```

## Deliverables

- [x] `research/tool-discovery.md` (2026-11-26)
- [x] `research/data-sources.md` (2026-11-26)
- [x] `research/alternatives-gap.md` (2026-11-26)
- [ ] `CAPABILITY-MAP.md`

## Outcome

A ranked, scope-checked capability list, plus a seam list that becomes an input to the
refactor path. Implementation of any capability waits until the refactor has landed.
