# Path 2: Refactoring and optimisation

Written 2026-11-26. Discovery runs after Path 1 (`.scratch/capability-discovery/PLAN.md`);
implementation (specs, tickets, code) happens before any new capability is built.

Skills used: `research`, `improve-codebase-architecture`, `codebase-design`, `grill-me`,
`code-review`.

## Goal

Make the front and back ends cheaper to change and faster, behind a safety net, before
any feature work lands.

## Context: the repo as of 2026-11-26

- Backend: FastAPI + Neo4j, about 7,100 lines of Python. `cordis_routes.py` is 1,782
  lines. `requirements.txt` pulls torch, transformers and BERTopic into the API image.
- Frontend: about 26,800 lines of plain JavaScript on Create React App
  (`react-scripts` 5), which is deprecated. `NodeDetail.js` is 2,007 lines. MUI,
  Bootstrap and Tailwind are all installed. `HoveredNodeInfo` exists twice.
- Safety net: 16 test files, no CI workflow, eight files with uncommitted changes.
- No coding-standards file in the repo.

## Skill notes

- `code-review` reviews a diff, not a codebase. It needs a fixed point (tag, commit or
  branch) and checks the changes against documented standards and a spec. It therefore
  runs after each slice, and Step 3 writes the standards it checks against.
- `improve-codebase-architecture` and `grill-me` are user-invoked only: type the slash
  command yourself.
- `improve-codebase-architecture` loads the `codebase-design` vocabulary itself, writes
  an HTML report to the temp directory, then grills on the one candidate you pick.
  Re-run it per candidate.
- `grill-me` writes nothing on its own, so its prompt ends by asking for a decision file.

## Step 0: baseline

Commit the working changes and tag `pre-refactor`. This is the fixed point for the
first `code-review`.

## Step 1: two `/research` runs in parallel

Output folder: `.scratch/refactor/research/`

### 1a. Tool discovery

```
/research Tool discovery for the refactor. From "Agentic OS tool matrix.xlsx" clusters 0G,
5F, 4A, 3D, 5D and 6F, shortlist tools for linting, tests, CI, structural search, impact
analysis and performance measurement that fit a FastAPI + Neo4j backend and a React
frontend. Note which are already present (.serena, playwright-cli). Verify against each
tool's own docs. Save as .scratch/refactor/research/tool-discovery.md.
```

Cluster key: 0G SCM, CI/CD and code-quality toolchain, 5F code review and change-risk
verification, 4A engineering graph and code intelligence, 3D browser and app operation,
5D formal methods and deep testing, 6F observability, cost and delivery metrics.

### 1b. Migration facts and performance baseline

```
/research Migration facts from official docs only: the supported path off react-scripts 5,
adding TypeScript incrementally, consolidating three UI libraries, the Neo4j Python driver
and Cypher profiling guidance, FastAPI project structure guidance. Also record a
performance baseline method (bundle size, API latency, slow Cypher). Save as
.scratch/refactor/research/migration-facts.md.
```

## Step 2: `/improve-codebase-architecture`, once per side

```
/improve-codebase-architecture Backend: backend/routes/new_pipeline, backend/chatbot,
backend/routes. Read .scratch/capability-discovery/CAPABILITY-MAP.md and weight candidates
that provide the seams it lists.
```

```
/improve-codebase-architecture Frontend: frontend/src/components, starting with NodeDetail,
GraphPage and the duplicated HoveredNodeInfo. Same weighting.
```

Record each accepted candidate in `REFACTOR-PLAN.md` (Step 4), since the HTML report
lives in the temp directory.

## Step 3: `/codebase-design` for the chosen modules and the standards

```
/codebase-design For each candidate we accepted, design the interface twice and recommend
one. Then write docs/CODING_STANDARDS.md (backend and frontend) from those decisions and
the research notes, so code-review has a standards axis.
```

## Step 4: `/grill-me` on the whole refactor

```
/grill-me Grill me on the refactor plan: order of slices, the test safety net each slice
needs first, performance targets against the baseline, what is out of scope, and how each
slice stays shippable. Write the decisions to .scratch/refactor/REFACTOR-PLAN.md.
```

## Step 5: `/code-review` after every implemented slice

```
/code-review pre-refactor .scratch/refactor/<slice-spec>.md
```

From the second slice on, use the previous slice's tag as the fixed point.

## Deliverables

- [ ] tag `pre-refactor`
- [ ] `research/tool-discovery.md`
- [ ] `research/migration-facts.md`
- [ ] architecture reports, with accepted candidates recorded in `REFACTOR-PLAN.md`
- [ ] `docs/CODING_STANDARDS.md`
- [ ] `REFACTOR-PLAN.md`
- [ ] one review report per slice

## Outcome

A sequenced, decision-complete refactor plan. Specs and tickets are outside the five
skills above; the installed `to-spec` and `to-tickets` skills turn `REFACTOR-PLAN.md`
into `.scratch/` issues.
