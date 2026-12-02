# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`GLOSSARY.md`** at the repo root: the domain glossary (moved from `docs/plans/CONTEXT.md`; older notes under `.scratch/` still call it `CONTEXT.md`).
- **`docs/adr/`**: read ADRs that touch the area you're about to work in.

If any of these files don't exist, **proceed silently**. Don't flag their absence; don't suggest creating them upfront. The `/domain-modeling` skill (reached via `/grill-with-docs` and `/improve-codebase-architecture`) creates them lazily when terms or decisions actually get resolved.

## File structure

This repo is **single-context**:

```
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-advertised-awarded-organizing-model.md
│   └── 0002-scope-boundaries-and-who-we-optimise-for.md
├── frontend/
└── backend/
```

If the repo later splits into multiple bounded contexts, add a `GLOSSARY-MAP.md` at the root pointing to per-context `GLOSSARY.md` files, and update this doc to multi-context.

## Use the glossary's vocabulary

When your output names a domain concept (in an issue title, a refactor proposal, a hypothesis, a test name), use the term as defined in `GLOSSARY.md`. Don't drift to synonyms the glossary explicitly avoids.

If the concept you need isn't in the glossary yet, that's a signal: either you're inventing language the project doesn't use (reconsider) or there's a real gap (note it for `/domain-modeling`).

## Flag ADR conflicts

If your output contradicts an existing ADR, surface it explicitly rather than silently overriding:

> _Contradicts ADR-0006 (honesty contract), but worth reopening because…_
