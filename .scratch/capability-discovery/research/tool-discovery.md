# Tool discovery for new domain capabilities

Written 2026-11-26. Input: `Agentic OS tool matrix.xlsx` (sheets `Matrix` and `Clusters`), clusters
4B, 4C, 0D, 3A, 3B, 3C, 5A, 5B, 5E, 6D. Product frame: `CLAUDE.md` §Product, `docs/plans/CONTEXT.md`,
ADR-0002 (the "not" list), ADR-0004 (curated tagging), ADR-0005 (grounded assistant), ADR-0006
(honesty contract), ADR-0008 (work-programme document sourcing).

How to read this file:

- "Decision class" and "Gate" are copied from the matrix columns of the same name. "Recorded" is the
  matrix column `Decision as recorded` where it adds something.
- "Licence (matrix)" is the matrix column `Licence file`. "Licence (primary)" is what the tool's own
  repo or model card says today. Where they differ, both are shown.
- Every external claim carries a source number, listed at the end. Anything I could not confirm from
  a primary source is marked **unverified** and repeated in the "Could not verify" section.
- The matrix was built for a different system (an agent "hub"), so its decision classes say how that
  system ranks a tool, not how this product should. They are reported, not endorsed.

## Stack facts that decide fit

Checked in this repo, not on the web:

- Backend image is `python:3.9` (`backend/Dockerfile.backend.prod`, `Dockerfile.backend.dev`).
- Neo4j driver is pinned `neo4j==5.28.1` / `neo4j>=5.26,<6.0` (`backend/requirements*.txt`).
- Neo4j server is pinned `neo4j:2026.02.2` in `docker-compose.dev.yml`, matching the Railway seed.
- The assistant's retrieval is hand-rolled keyword scoring over an in-memory call index
  (`backend/chatbot/call_search.py`: identifier match, structured filters, keyword relevance). No
  embedding, vector index or Neo4j full-text index is used on the live path.
- The LLM call goes through OpenRouter (`backend/chatbot/chatbot_api.py`).
- `pymupdf` is in `backend/requirements.txt` and `requirements.dev.txt`; the work-programme parsers
  that use it live in `.scratch/wp-doc-ingest/`. `sentence_transformers` and `torch` are in
  `requirements.dev.txt` only.
- Long jobs run as FastAPI `BackgroundTasks` (`cordis_routes.py`). The only scheduler is
  `cron-pinger/`, a container that curls `/health/db`.
- There is no Postgres, Redis or vector store in the stack.

Consequence: several otherwise good Python tools need **Python 3.10 or later**, and one needs the
**6.x Neo4j driver**. That upgrade is the single largest shared adoption cost below.

## Summary: strongest candidates

1. **Neo4j full-text and vector indexes, already in the database you run** (4B Neo4j, 4C "BM25 /
   full-text baseline"). Pain 1. Vector indexes are available in Community Edition and use HNSW
   through Lucene [S1]; full-text indexes return a Lucene relevance score [S2]. No new service. This
   replaces the in-memory keyword scorer with ranked search that sits on the graph, which is the
   "relevance within structure" wedge.
2. **A multilingual open embedding model, BGE-M3 or multilingual-E5** (0D). Pain 1. Both are MIT on
   their model cards and cover about 100 languages [S3][S4]. Runs through `sentence-transformers`
   (Apache-2.0 [S5]), which is already a dev dependency. Cost: `torch` in the production image, or
   embed offline at ingest and ship only vectors.
3. **neo4j-graphrag-python, retrievers only** (4B). Pain 1 and the grounded assistant. Official
   first-party package, Apache-2.0 [S6]; `HybridCypherRetriever` combines a vector index, a full-text
   index and a Cypher traversal [S7], so a hit can come back with its Destination and its funded
   track record in one query. Cost: current release needs Python ≥3.10 and driver `neo4j>=6.3.1`
   [S8]; releases up to at least 1.10.0 accepted driver 5.x [S9].
4. **Docling** (3B). Ingest. MIT, Python ≥3.10, extracts table structure from PDFs [S10]. Aimed at
   the gap ADR-0008 names: the per-topic "Specific conditions" table (TRL, EU contribution per
   project). Whether it reads those particular tables correctly is untested.
5. **A retrieval and answer eval gate: golden JSONL + Recall@k/MRR, with Ragas or DeepEval, and
   promptfoo for assertions** (5E). Ops, protecting pain 1 and ADR-0002 #4 / ADR-0006. This is how
   the unverified lift calibration in the field explorer, and "the assistant never states odds",
   become checks rather than hopes. Ragas runs on Python 3.9 [S11].
6. **APScheduler 3.x** (6D). Ops, feeding the monitoring home ("what changed in my fields"). MIT,
   stable line 3.11.3 supports Python ≥3.8 and runs inside the FastAPI process [S12]. Note the
   repo's default branch is the 4.0 pre-release, which its README says not to use in production
   [S13].
7. **changedetection.io, ops-side only** (3C). Ingest trigger. Apache-2.0, self-hosted, REST API,
   watches PDF text and JSON API responses [S14][S15]. Tells the operator a new work-programme PDF
   or portal change has landed. Must not become user-facing email reminders (ADR-0002 #3).
8. **rdflib + the official EuroSciVoc SKOS files** (5A). Pain 1, field-first entry (B5).
   BSD-3-Clause pure Python, parses RDF/XML and Turtle [S16]; EuroSciVoc is published in exactly
   those formats, in SKOS, in six languages [S17]. Gives the full field hierarchy and labels from
   the authority rather than only the fields that happen to appear on ingested projects.

One licence item to look at regardless of new work: **PyMuPDF is AGPL-3.0** with a commercial
alternative from Artifex [S18], and it is already in `backend/requirements.txt`.

## Shortlist counts

| Cluster | Tools in matrix | Shortlisted | Why the rest were dropped |
|---|---|---|---|
| 4B Knowledge graphs and GraphRAG | 11 | 4 (5 rows; "Neo4j GraphRAG" duplicates the package row) | Rest build a graph by LLM extraction (conflicts with ADR-0004/0006) or replace Neo4j. |
| 4C Retrieval substrate and stores | 15 | 2 | Rest add a second store or a RAG framework for something Neo4j already does. |
| 0D Embeddings and rerankers | 10 | 4 | Rest are managed alternatives not checked, or non-commercial licences. |
| 3A Web search and source harvesting | 19 | 1 (conditional) | Product ingests from official APIs; open-web search breaks ADR-0005; scholarly APIs break ADR-0002 #2. |
| 3B Document processing | 14 | 4 | Rest overlap Docling/PyMuPDF, carry heavier licences or models, or are unrelated (Obsidian, desktop apps). |
| 3C Research/news/opportunity monitoring | 12 | 1 | Rest are open-web research agents, social trend monitors or feed readers. |
| 5A Ontology modelling and glossary | 13 | 3 | Rest are OWL tooling and upper ontologies; the graph is a property graph and its one vocabulary is SKOS. |
| 5B Constraint and graph validation | 11 | 3 | Rest are RDF/SHACL stores and validators, or scripts for an Obsidian wiki. |
| 5E Evals, rubrics and harness gates | 32 | 12 rows (3 tools + 9 technique rows in 3 groups) | Rest are annotation apps, agent/skill harnesses, wiki checks, or stale. |
| 6D Scheduling and durable workflows | 29 | 2 | Rest need a separate server or broker, are no-code automation builders, or are primitives of another system. |
| **Total** | **166** | **36 rows** | |

Tool counts per cluster match between the `Clusters` sheet and a count of `Matrix` rows.

## 4B Knowledge graphs and GraphRAG (11 in matrix, 4 shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit with FastAPI + Neo4j, and cost |
|---|---|---|---|---|
| **Neo4j** (incumbent) | Pain 1: native vector index (HNSW, up to 4096 dimensions, cosine or Euclidean) and full-text index with Lucene score, both queryable from Cypher next to the Pillar → Programme → Destination → Call structure [S1][S2]. | Core v1 / None | Matrix: GPL. Primary: GPL-3.0 for the `neo4j/neo4j` repo [S19]. | Already the store. Vector indexes exist in Community Edition; storing vectors as native `VECTOR` properties needs block format, which is Enterprise/Aura only, so Community stores them as float lists [S1]. `db.index.vector.queryNodes()` is deprecated from 2026.04 in favour of the `SEARCH` clause [S1]; the pinned server is 2026.02.2, so new code should be written with that migration in mind. Cost: an index definition, an embedding step at ingest, cache invalidation as for any mutation. Edition availability of full-text indexes: **unverified** (the page states no restriction). |
| **neo4j/neo4j-graphrag-python** (and the duplicate row "Neo4j GraphRAG") | Pain 1 and the grounded assistant (ADR-0005): `VectorCypherRetriever` / `HybridCypherRetriever` return a matched call plus a traversal, so retrieval can carry structure and evidence [S7]. | Core later / None. Recorded: "Core later / evaluate" | Matrix: Apache-2.0. Primary: Apache-2.0, parts under PSF-2.0 [S6]. | Python, first-party, "long-term support and maintenance directly from Neo4j" [S6]. **Cost:** v1.24.0 requires Python ≥3.10 and `neo4j>=6.3.1,<7` [S8]; the backend is on Python 3.9 and driver 5.x. Version 1.10.0 required `neo4j>=5.17,<6` [S9], so an older release fits the current driver but still needs checking against Python 3.9 (**unverified**). Use the retrievers only. The package's knowledge-graph builder is marked experimental [S6] and creates entities by LLM extraction, which ADR-0004 and ADR-0006 #1 rule out for the evidence graph. `Text2CypherRetriever` exists [S6]; treat it as higher risk for a grounded assistant because the query itself is generated. |
| **Neo4j GDS** | Pain 2 supporting read and B3 related calls: node similarity over shared EuroSciVoc fields. Ops: graph projections for analysis. | Core later / None | Matrix: none recorded ("Catalogued, not re-checked"). Primary: OpenGDS is GPL-3.0; the Neo4j-built GDS download is "under the constraints of its license" [S20]. | Plugin on the Neo4j server; installable on Community Edition [S21]. Community GDS includes all algorithms, limits concurrency to 4 CPU cores and the model catalog to 3 models [S22]. GDS 2.27 is the line for Neo4j 2026.02 [S23]. Cost: plugin on the Railway container plus memory for projections (Railway install path **unverified**). **ADR flag:** centrality or PageRank over organisations would be a count dressed as importance (ADR-0006 #3) and reads as "who wins" scoring (ADR-0002 #4). Similarity is the only use that stays inside the contract, and its score must not be shown as a fit percentage. |
| **Neo4j MCP** | Ops/dev only: inspect the graph from an agent after an ingest. Not a product surface. | Core v1 / None | Matrix: MIT (`neo4j-contrib/mcp-neo4j`). Primary: MIT [S24]. | Python server; `--read-only` / `NEO4J_READ_ONLY=true` disables writes [S25]. Matrix vs primary: the matrix row points at the Labs repo, whose README says it carries no SLA and directs to the official product server `neo4j/mcp` (Go) [S24][S26]. Zero product cost; point it at a read-only user. |

Dropped: LightRAG, Microsoft GraphRAG, Graphiti, RAG-Anything (each builds its graph by LLM
extraction from text [S27][S28][S29]; the evidence graph here is built from CORDIS records and
curated queries, and ADR-0004 records that automatic tagging was tried and mis-tagged). Microsoft
GraphRAG's README also says the code "is not an officially supported Microsoft offering" and that
indexing "can be an expensive operation" [S28]. FalkorDB replaces Neo4j and the matrix gates it on
"Licence check" (SSPL). NetworkX (BSD-3-Clause [S30]) is fine for an offline script but adds nothing
over Cypher and GDS.

## 4C Retrieval substrate and stores (15 in matrix, 2 shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **BM25 / full-text baseline** | Pain 1: ranked keyword search over call title, scope and expected outcome, and the baseline any embedding work must beat. | Core v1 / None | Matrix: none (a capability, not a product). | Implemented as a Neo4j full-text index, which is "powered by the Apache Lucene indexing and search library" and returns a relevance score [S2]. No new component. Cost: one index and a rewrite of the keyword layer in `call_search.py`. |
| **DuckDB** | Ingest/ops: offline profiling and de-duplication of CORDIS extraction files before they are written to Neo4j; checking curated-query coverage. | Core v1 / None | Matrix: MIT. Primary: MIT [S31]. | In-process, no server, reads CSV, Parquet and JSON directly, has a Python client [S31]. Fits as a dev/ops tool only. Not a second production store: ADR-0003 keeps both halves in one graph. |

Dropped: Qdrant (three rows), mcp-server-qdrant and Pinecone (a separate vector store duplicates the
Neo4j vector index and splits the join across two systems); LlamaIndex and Haystack (framework
layers over a retrieval path that is small and custom); Postgres, Postgres MCP and SQLite (no
relational store in the stack; only worth adding with DBOS, see 6D); Tantivy and OpenSearch (second
search engine); ArcticDB (time-series store, "Licence check" gate, BSL).

## 0D Embeddings and rerankers (10 in matrix, 4 shortlisted)

All ten rows are recorded as Decision class "Optional / benchmark", Gate "None", recorded decision
"Benchmark", with no repository and no licence in the matrix ("Catalogued, not re-checked"). The
matrix names families, not exact models; the specific models below are my choice of representative
and that mapping is not in the matrix.

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence (primary) | Fit and cost |
|---|---|---|---|---|
| **BGE-M3** (`BAAI/bge-m3`) | Pain 1: semantic search over calls so a query in an advisor's own words finds calls the keyword scorer misses. | Optional / benchmark / None | MIT [S3] | 1024 dimensions (inside Neo4j's 4096 limit [S1]), inputs up to 8192 tokens, "more than 100 working languages", dense plus sparse output [S3]. Runs via `sentence-transformers` or FlagEmbedding (MIT [S32]). Cost: `torch` in the image, or embed at ingest on the local machine and store vectors only; query-time embedding still needs the model or an API. |
| **E5** (`intfloat/multilingual-e5-large`) | Same as BGE-M3; a second candidate for a side-by-side test. | Optional / benchmark / None | MIT [S4] | 100 languages; inputs must be prefixed `query: ` / `passage: ` [S4]. Same runtime cost. |
| **local cross-encoder** (for example `BAAI/bge-reranker-v2-m3`) | Pain 1: re-order the top results of a hybrid search. | Optional / benchmark / None | Apache-2.0 for that model [S33]; `sentence-transformers` is Apache-2.0 [S5]. | Python, loads through the `CrossEncoder` class in `sentence-transformers` [S5]. Adds per-query latency on CPU. Only worth it if the eval gate (5E) shows a lift. |
| **OpenAI embeddings** | Same capability with no model in the image. | Optional / benchmark / None | Proprietary API. | `text-embedding-3-small` is 1536 dimensions, 8192 input tokens, and can be shortened with the `dimensions` parameter [S34]. The `openai` package is already in `requirements.txt`, but the assistant calls OpenRouter; whether OpenRouter serves embeddings is **unverified**, so this may need a second provider key. Sends call text to a third party; call text is public. |

**ADR flags for this whole cluster.** A similarity or rerank score must never surface as a fit
percentage or winnability score (ADR-0002 #4). Embedding similarity must not be used to create
call-to-project evidence links automatically: ADR-0004 keeps that bridge hand-curated. The dead
Min-Similarity slider was removed for a reason (ADR-0006 #2); do not bring back a control until the
scores behind it are real.

Dropped: Jina embeddings and Jina reranker (current open models `jina-embeddings-v3` and
`jina-reranker-v2-base-multilingual` are CC-BY-NC-4.0 [S35][S36], so not usable commercially without
a separate agreement); Qwen embeddings (Apache-2.0, 100+ languages [S37], but the smallest model is
0.6B parameters, heavier than needed for a few thousand call texts); Cohere reranker, Voyage
embeddings, Voyage reranker (managed APIs, not checked).

## 3A Web search and source harvesting (19 in matrix, 1 shortlisted)

Every row in this cluster carries the gate "Guarded: site terms and personal data".

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **Crawl4AI** (conditional) | Ingest only, and only for an official source that has no API or dump, for example a programme page listing work-programme PDFs. | Optional / benchmark / Guarded: site terms and personal data | Matrix: Apache-2.0. Primary: Apache-2.0 **plus an appended "Attribution Requirement"** in the LICENSE file; the README says attribution is "recommended" in one line and "you must include" it in the next [S38]. Report both; read the licence before use. | Python library [S38], callable from an ingest job. Cost: a headless browser in the ingest environment. The existing sources (Funding & Tenders API, CORDIS extraction API) do not need it. Site terms of any target were not checked. |

**ADR flags.**

- **Crossref, OpenAlex, Semantic Scholar** are scholarly metadata and literature APIs by the matrix's
  own description. Using them is the publications/citation graph that ADR-0002 #2 calls "nailed
  shut". Do not adopt.
- **Exa, Tavily, Brave Search, SearXNG, Jina Reader Search**: wiring open-web search into the
  assistant breaks ADR-0005 (grounded only, "does not answer from the open web").
- **Agent-Reach, Apify MCP, YouTube transcripts**: social and consumer-web sources, no relation to
  the two halves; Apify is recorded "Delay / guarded".

Dropped for other reasons: Firecrawl (AGPL-3.0; self-hosting needs Redis, PostgreSQL and a browser
service [S39]) and its MCP server; Scrapling, ScrapeGraphAI, ScrapeGraph MCP, Maxun (general
scrapers with no source to point them at); Defuddle (JavaScript library; page clean-up is not an
ingest step here).

## 3B Document processing (14 in matrix, 4 shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **Docling** | Ingest (ADR-0008): structured extraction of the per-topic "Specific conditions" table from work-programme PDFs, the source of TRL and EU contribution per project. Feeds call detail and call-level compare (pain 2 context). | Core v1 / None. Recorded: "Core v1 candidate" | Matrix: MIT. Primary: codebase MIT; "for individual model usage, please refer to the model licenses" [S10]. | Python, local execution, table structure in the output model (`TableItem`) [S10][S40]. Cost: Python ≥3.10 (3.9 dropped in 2.70.0) and `torch` as a dependency [S10]. Because parsing runs offline in the ingest recipe, it can live in a separate ingest environment and never touch the API image. Accuracy on these PDFs is untested; run it against the CL3/CL4 pilot outputs before committing. |
| **PyMuPDF** (incumbent) | Ingest: text-layer extraction, already the base of the work-programme parsers. | Core v1 / None. Recorded: "Core v1 candidate" | Matrix: AGPL-3.0. Primary: AGPL v3, "free for open-source projects", with commercial licensing from Artifex [S18]. | Already used. **Licence flag:** it is listed in `backend/requirements.txt`. If the parsers only run offline, removing it from the served backend's requirements is a cheap way to narrow the question; whether AGPL obligations apply to this deployment is a legal question this research does not answer. |
| **content hashes / checksums** | Ops, ADR-0006 #7 (provenance): hash each source PDF and each CORDIS extraction so re-ingest can tell "unchanged" from "changed" and every figure can answer "says who, as of when". Also the honest basis for a "what changed" feed. | Core v1 / None | None (a technique). | Standard library `hashlib`. Cost: a property on source nodes and a compare step in the ingest recipe. |
| **YAML / JSONL source manifests** (with the matrix build items `source_manifest.py`, `source_manifest.schema.json`) | Ops: one record per ingested source with URL, checksum, extraction method and ingest time. | Core v1 / None for the format; Build / None (recorded "Build v1") for the script and schema | None (a format; the two build items are internal designs of the matrix's own project, not downloadable tools). | Fits as a convention next to `curated_queries/<source>.json`. Cost: write the manifest in the existing promote step. |

Matrix and primary source disagree on two dropped tools:

- **Marker**: matrix says Apache-2.0. The code is Apache-2.0, but the model weights use a modified
  OpenRAIL-M licence that is free only for research, personal use and startups under $5M
  funding/revenue [S41].
- **MinerU**: matrix says Apache-2.0. The repo's licence is Apache-2.0 "subject to the additional
  terms below": a separate commercial licence above 100M monthly active users or USD 20M monthly
  revenue, and an attribution obligation for online services [S42].

Dropped: Marker and MinerU (licence terms above, and overlap with Docling); Unstructured,
MarkItDown, pandoc (general converters that do not target table structure); PaddleOCR (the source
PDFs have a text layer per ADR-0008, so OCR is not needed); PdfCraft (desktop app, "Licence check"
gate, no licence file per the matrix); Obsidian Importer (unrelated).

## 3C Research, news and opportunity monitoring (12 in matrix, 1 shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **changedetection.io** | Ingest/ops trigger behind the monitoring home: watch the pages and endpoints where new work-programme PDFs and amendments appear, and tell the operator to run the ingest. | Core later / None | Matrix: Apache-2.0. Primary: Apache-2.0 [S14]. | Self-hosted Python app with a Docker Compose setup; tracks text changes in PDF files and changes in JSON API responses [S14]; REST API under `/api/v1/` with an API-key header and endpoints for watches, history and snapshots [S15]. Cost: one more container on Railway. Behaviour against the Funding & Tenders portal (a JavaScript application) is untested. **ADR flag:** keep it operator-facing. Its notification channels (email, Slack and others [S14]) pointed at end users would be the external reminders ADR-0002 #3 excludes. In-app "what changed" should come from diffing ingests (see content hashes, 3B), not from this tool. |

**ADR flags.**

- **PaperQA** ("cited answers from scientific PDFs" in the matrix) is literature work: ADR-0002 #2.
- **GPT Researcher, Open Deep Research, STORM, last30days** research the open web and write a
  report. That breaks ADR-0005 for the assistant, and report-writing drifts toward ADR-0002 #1.
  The matrix also records STORM as having no commits since September 2025.

Dropped for other reasons: Miniflux and RSSHub (feed plumbing; RSSHub is AGPL-3.0 per the matrix);
TrendRadar and Karakeep (social trend monitor and bookmark app; GPL and AGPL per the matrix); the
internal build items "News-window digest skill" and "Opportunity-scan job" (designed for freelance
boards and trend feeds, not EU calls).

## 5A Ontology modelling and glossary (13 in matrix, 3 shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **rdflib** | Pain 1, field-first entry (B5): load the official EuroSciVoc taxonomy (full hierarchy and labels) into the graph as Research Field nodes. | Core later / None | Matrix: BSD. Primary: BSD-3-Clause [S16]. | Pure Python; parsers for RDF/XML and Turtle; ships a `SKOS` namespace [S16]. EuroSciVoc is published by the Publications Office in RDF/XML and Turtle, formalised in SKOS, with labels in English, French, German, Italian, Polish and Spanish [S17]. Cost: a small one-off loader. The 7.x line is the one to use below Python 3.11 (8.0 in development needs 3.11) [S16]. EuroSciVoc reuse terms: **unverified** (not stated on the page read). |
| **LinkML** | Ops: one schema file for Call, CordisProject, Organisation and Research Field that generates Pydantic models and JSON Schema, so ingest contracts and API models stop drifting apart. | Core later / None | Matrix: Apache-2.0. Primary: Apache-2.0 [S43]. | Python; models are authored in YAML; the repo contains generators for Pydantic, JSON Schema, SHACL and OWL among others [S43][S44]. Which Pydantic version the generator targets is **unverified** (its doc page mixes Pydantic 1 and 2 idioms [S45]). No Neo4j generator was found in the generator list [S44], so graph constraints would still be hand-written. Cost is moderate and the payoff is in the refactor path, not a user-visible capability. Lowest priority of the three. |
| **Vale** | Ops, ADR-0006 #5: enforce the `_Avoid_` lists in `docs/plans/CONTEXT.md` (for example "committed" for advertised money, "odds", "graph" in user-facing text) in CI. | Core later / None | Matrix: MIT. Primary: MIT [S46]. | Single Go binary, runs offline, lints Markdown and HTML with a real parser, and supports `substitution` rules [S46]. For source code its docs say it lints **comments**; `.js`/`.jsx` are supported file types [S47]. Whether it can check UI strings inside JSX is **unverified**, and that is where the binding copy lives. As is, it covers docs and ADRs; UI copy would need the strings in a file format Vale parses, or a small custom check. |

Dropped: owlready2, RDF/OWL, Protégé, ROBOT (OWL modelling; nothing here is modelled in OWL); Open
Ontologies (change management for an ontology the product does not have); OntoGPT (LLM-based
ontology extraction, the same objection as ADR-0004); Contextive (IDE plug-in; last commit April
2026 per the matrix); FIBO, BFO, gist (finance and upper ontologies, recorded "Reference / concept").

## 5B Constraint and graph validation (11 in matrix, 3 shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **Pydantic v2** (incumbent) | Ingest/ops, ADR-0006 #1 and #3: typed contracts on parsed CORDIS records and merged call records, so a missing budget stays missing instead of becoming zero. | Core v1 / None | Matrix: MIT. Primary: MIT [S48]. | Already installed (`pydantic==2.11.3`) and used by FastAPI. Cost: none to adopt, only to extend from request models to ingest records. |
| **JSON Schema** | Ops, ADR-0004: validate `curated_queries/<source>.json` and source manifests in CI, so the curated map (the stated moat) cannot be committed malformed. | Core v1 / None | None (a standard). | Pydantic generates JSON Schema [S48]. Cost: a schema file and one test. |
| **graph_health.py** (matrix build item, taken as a pattern) | Ops, post-ingest gate: orphan projects, calls with no Destination, organisations with no country, awarded amounts missing or non-positive, `HAS_FUNDED_PROJECT` links whose source has no curated query file. | Build / None. Recorded: "Build v1" | None (an internal design of the matrix's own project; nothing to download). | Written as Cypher checks run through the existing driver, alongside `verify_restore.ps1` and the `_verify_cordis_*.py` scripts. Cost: a script and a pass/fail report after each seed. |

Dropped: SHACL, pySHACL, `shacl_validate.py`, `ontology.schema.json` (SHACL validates RDF graphs
[S16]; the store is a Neo4j property graph, so this would mean exporting to RDF to validate);
Oxigraph and Apache Jena (RDF stores); "Custom Markdown parser/link linter" and `frontmatter_lint.py`
(checks for an Obsidian wiki).

## 5E Evals, rubrics and harness gates (32 in matrix, 12 rows shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **Golden JSONL datasets, Recall@k, MRR, NDCG** (4 rows; "Retrieval harness" is the matrix's name for the combination) | Ops gate on pain 1: a file of real advisor queries with the calls that should come back, scored on every change to search, to the field-to-calls relevance bar, or to an embedding model. | Core v1 / None for Golden JSONL, Recall@k, MRR. Optional / benchmark / None (recorded "Optional") for NDCG | None (formats and metrics). | A pytest file. No dependency. Cost: writing 30 to 50 judged queries, which needs a domain person. This is the prerequisite for every 0D decision above. |
| **Graph harness, Graph metrics** (2 rows) | Ops gate on ingest: node and relationship counts per type, constraint presence, traversal fixtures, orphan and duplicate ratios, run after each dump/seed. | Core v1 / None (both) | None (techniques). | Same implementation as `graph_health.py` in 5B. Cost: one script. |
| **Answer harness, Citation correctness, Faithfulness** (3 rows) | Ops gate on the assistant (ADR-0005, ADR-0002 #4, ADR-0006 #4): every cited call exists in the graph, every claim is supported by what was retrieved, and no answer contains odds, eligibility rulings or a single "pick this one". | Core v1 / None (all three) | None (techniques). | Implemented with one of the three tools below. |
| **Ragas** | Faithfulness and retrieval metrics for the assistant. | Core v1 / None | Matrix: Apache-2.0. Primary: Apache-2.0 [S11]. Matrix notes the repo moved to `vibrantlabsai/ragas`; confirmed [S11]. | Python, `requires-python >=3.9` [S11], so it runs on the current image. Offers LLM-based and traditional metrics [S11]. LLM-judged metrics cost tokens per run. Dev dependency only. |
| **DeepEval** | Same job, pytest-style: faithfulness, contextual precision/recall, and G-Eval for a custom "no verdict language" criterion. | Core v1 / None. Recorded: "Core v1 candidate" | Matrix: Apache-2.0. Primary: Apache-2.0 [S49]. | Python, "similar to Pytest but specialized for unit testing LLM apps" [S49]. Its `pyproject.toml` requires Python ≥3.10 [S49], so on the current 3.9 image Ragas is the one that installs. Pick Ragas or DeepEval, not both. |
| **promptfoo** | Regression assertions on assistant output in CI, including plain string and regex checks for banned wording ("% chance", "you qualify", "success rate"). | Core v1 / None | Matrix: MIT. Primary: MIT; the README states it "is now part of OpenAI" and "remains open source and MIT licensed" [S50]. | Node CLI (`npx promptfoo`), also `pip install promptfoo`; "evals run 100% locally" [S50]. The frontend already brings Node. Cost: a YAML config and an HTTP provider pointing at the chatbot endpoint. Cheapest way to make the honesty contract executable. |

Dropped: Agent harness, Source harness, Wiki harness, Ontology harness, `eval_result.schema.json`,
`rag-eval-harness`, Thumbs-down-to-rule skill, skill-creator, evals-skills, SkillEvaluator (harnesses
and skills for the matrix's own agent system); Hit rate (covered by Recall@k); Label Studio, Kiln,
Argilla (annotation apps, too heavy for a 50-row golden set; Argilla is recorded as stale); Inspect
AI, autoevals, OpenAI Evals (model-evaluation frameworks; OpenAI Evals recorded as stale);
approvaltests and pytest snapshots (reasonable, but nothing product-specific to say).

## 6D Scheduling and durable workflows (29 in matrix, 2 shortlisted)

| Tool | Capability for this product | Decision class / Gate (matrix) | Licence | Fit and cost |
|---|---|---|---|---|
| **APScheduler** | Ops behind monitoring: scheduled refresh of call state from the Funding & Tenders API and periodic CORDIS top-up, so "what's new/closing in your fields" does not depend on someone remembering to run a route. | Core later / **None** (this row does not carry the cluster's default gate "Operator approval for cron changes") | Matrix: MIT. Primary: MIT [S12]. | In-process Python, asyncio support, cron-style triggers, optional persistent job stores (SQLAlchemy, MongoDB, Redis) [S51]. Stable release on PyPI is 3.11.3, `requires-python >=3.8` [S12]. **Matrix vs primary:** the matrix does not say that the repo's default branch is 4.0, which its README labels a pre-release, "do NOT use this release in production" [S13]. Pin `<4`. Costs: with more than one uvicorn worker each process would run the schedule, so run a single scheduler process; jobs are lost on restart without a job store, which is acceptable for idempotent refreshes; CORDIS extraction is asynchronous and slot-capped (ADR-0003), so jobs must be re-entrant; every job must invalidate `cordis_cache` in a `finally`. |
| **DBOS Transact** (conditional) | Ops: make the CORDIS ingest (create extraction → poll → download → parse → write) resumable from the last completed step after a crash, with cron scheduling built in. | Optional / benchmark / Operator approval for cron changes | Matrix: MIT. Primary: MIT [S52]. | Python library, decorators on ordinary functions, "durable workflows built on top of Postgres" [S52]. **Cost:** requires a Postgres database, which this stack does not have, and Python ≥3.10 [S52]. The matrix note "fits the existing Compose stack" refers to the matrix's own stack, not this one. Worth it only if ingest failures mid-run become a real operating problem; today ingest is a manual, supervised recipe. |

Not in the matrix but relevant: the deployment already runs a cron container (`cron-pinger/`). A
second cron container that calls an ingest route is the zero-dependency alternative to APScheduler.
I did not research Railway's cron feature.

**ADR flag.** Scheduling here means refreshing data. Scheduled user-facing emails or deadline
reminders are excluded by ADR-0002 #3.

Dropped: Temporal (MIT, but a separate server that executes the workflows [S53]); Prefect and Dagster
(orchestrators with their own server and UI [S54]); Kestra, Windmill, Trigger.dev, Hatchet (separate
platforms); Celery, RQ, Dramatiq (need a broker; the matrix records Dramatiq as GPL, the repo says
LGPL-3.0 [S55]); n8n, n8n-mcp, n8n-skills, Dify, Langflow, Flowise, Activepieces, Pipedream (no-code
automation and agent builders; n8n, Dify, Pipedream carry source-available or conditional licences
per the matrix, and wiring them to users drifts toward the CRM pipeline of ADR-0002 #3); Inngest
(SSPL, "Licence check" gate); `--no-agent`, `work_dir`, `context_from`, "Cron / scheduled
automations", Workflow-to-skill converter (primitives of the matrix's own agent system); Claude cloud
and desktop scheduled tasks, Modal (not part of a product runtime).

## Suggested order, if any of this is taken up

This is sequencing by dependency, not a recommendation to build.

1. Golden query set and Recall@k/MRR test (5E). Nothing else in pain 1 can be judged without it.
2. Neo4j full-text index as the new baseline (4B/4C), measured against the current keyword scorer.
3. Post-ingest graph health script and JSON Schema check on curated queries (5B/5E).
4. promptfoo assertions for the assistant's banned wording (5E).
5. Python 3.10+ upgrade of the backend image. This unlocks neo4j-graphrag, Docling and DBOS.
6. Embedding model trial (0D) on the vector index, kept only if it beats step 2 on the golden set.
7. Docling trial on the CL3/CL4 work-programme PDFs (3B), in the offline ingest environment.
8. APScheduler or a second cron container for scheduled refresh (6D), once the Railway seed is live.

## Could not verify

- **Neo4j full-text indexes in Community Edition.** The page describes them with no edition
  restriction but does not state availability by edition [S2].
- **Neo4j Python driver 6.x against server 2026.02.2.** The driver README defers to a compatibility
  page I did not read [S56].
- **neo4j-graphrag older releases on Python 3.9.** Only the driver requirement of 1.7.0 and 1.10.0
  was read [S9].
- **GDS install on the Railway Neo4j container**, and which algorithm families GDS documents beyond
  centrality and community detection (the introduction page did not list similarity or embeddings
  explicitly) [S22].
- **EuroSciVoc licence and reuse terms.** Not on the page read [S17].
- **LinkML's Pydantic target version** [S45].
- **Vale on JSX string literals and JSX text.** Docs confirm comment linting only [S47].
- **OpenRouter embedding support**, which decides whether "OpenAI embeddings" needs a second key.
- **Exact models behind the 0D rows.** The matrix lists families with no repository; I mapped them to
  `BAAI/bge-m3`, `intfloat/multilingual-e5-large`, `BAAI/bge-reranker-v2-m3` and
  `text-embedding-3-small`. Cohere and Voyage were not checked at all.
- **Retrieval quality of any embedding model or reranker on EU funding text.** No primary source
  exists; it needs the golden set.
- **Docling's accuracy on the work-programme "Specific conditions" tables**, and
  **changedetection.io's behaviour on the Funding & Tenders portal.** Both untested.
- **Site terms** of any page a crawler or watcher would target. Not checked.
- **Tools not shortlisted** were dropped on the matrix's own description plus, for the ones cited
  above, a README or licence check. The rest were not independently verified.
- **Matrix "Stars" and "Last commit" values** were not re-checked row by row. For the 35 repositories
  I queried, none is archived and all were pushed to between September and November 2026 [S57].

Reading notes on the inputs:

- The workbook has four sheets, not two: `Needs`, `Matrix`, `Clusters`, `Axes`. `Matrix` has 805
  data rows and 25 columns; `Clusters` has 57 rows. Both match the description.
- `CONTEXT.md` is at `docs/plans/CONTEXT.md`. `CLAUDE.md` describes it as being at the repo root;
  there is no file there.

## Sources

All fetched 2026-11-26.

- [S1] Neo4j Cypher Manual, Vector indexes: https://neo4j.com/docs/cypher-manual/current/indexes/semantic-indexes/vector-indexes/
- [S2] Neo4j Cypher Manual, Full-text indexes: https://neo4j.com/docs/cypher-manual/current/indexes/semantic-indexes/full-text-indexes/
- [S3] BAAI/bge-m3 model card: https://huggingface.co/BAAI/bge-m3
- [S4] intfloat/multilingual-e5-large model card: https://huggingface.co/intfloat/multilingual-e5-large
- [S5] sentence-transformers repo (now under the `huggingface` organisation; `UKPLab/sentence-transformers` redirects): https://github.com/huggingface/sentence-transformers
- [S6] neo4j-graphrag-python README and LICENSE.txt: https://github.com/neo4j/neo4j-graphrag-python
- [S7] neo4j-graphrag user guide, retriever configuration: https://github.com/neo4j/neo4j-graphrag-python/blob/main/docs/source/user_guide_rag.rst
- [S8] neo4j-graphrag `pyproject.toml` (v1.24.0): https://github.com/neo4j/neo4j-graphrag-python/blob/main/pyproject.toml
- [S9] PyPI metadata for neo4j-graphrag 1.24.0, 1.10.0, 1.7.0: https://pypi.org/pypi/neo4j-graphrag/json
- [S10] Docling README and `pyproject.toml`: https://github.com/docling-project/docling
- [S11] Ragas README and `pyproject.toml`: https://github.com/vibrantlabsai/ragas
- [S12] APScheduler on PyPI (3.11.3, MIT, Python ≥3.8): https://pypi.org/project/APScheduler/
- [S13] APScheduler README, default branch (4.0 pre-release warning): https://github.com/agronholm/apscheduler
- [S14] changedetection.io README: https://github.com/dgtlmoon/changedetection.io
- [S15] changedetection.io API documentation: https://changedetection.io/docs/api_v1/index.html
- [S16] RDFLib README: https://github.com/RDFLib/rdflib
- [S17] EU Vocabularies, EuroSciVoc: https://op.europa.eu/en/web/eu-vocabularies/euroscivoc
- [S18] PyMuPDF README, Licensing section: https://github.com/pymupdf/PyMuPDF
- [S19] neo4j/neo4j repository licence (GPL-3.0 per GitHub API): https://github.com/neo4j/neo4j
- [S20] Neo4j Graph Data Science repo, LICENSE.txt and README: https://github.com/neo4j/graph-data-science
- [S21] GDS manual, Installation: https://neo4j.com/docs/graph-data-science/current/installation/
- [S22] GDS manual, Introduction (editions): https://neo4j.com/docs/graph-data-science/current/introduction/
- [S23] GDS manual, Supported Neo4j versions: https://neo4j.com/docs/graph-data-science/current/installation/supported-neo4j-versions/
- [S24] mcp-neo4j (Neo4j Labs) README: https://github.com/neo4j-contrib/mcp-neo4j
- [S25] mcp-neo4j-cypher README: https://github.com/neo4j-contrib/mcp-neo4j/tree/main/servers/mcp-neo4j-cypher
- [S26] Official Neo4j MCP server: https://github.com/neo4j/mcp
- [S27] LightRAG README: https://github.com/HKUDS/LightRAG
- [S28] Microsoft GraphRAG README: https://github.com/microsoft/graphrag
- [S29] Graphiti README: https://github.com/getzep/graphiti
- [S30] NetworkX LICENSE.txt: https://github.com/networkx/networkx/blob/main/LICENSE.txt
- [S31] DuckDB README and repository licence: https://github.com/duckdb/duckdb
- [S32] FlagEmbedding repository licence: https://github.com/FlagOpen/FlagEmbedding
- [S33] BAAI/bge-reranker-v2-m3 model card: https://huggingface.co/BAAI/bge-reranker-v2-m3
- [S34] OpenAI embeddings guide: https://developers.openai.com/api/docs/guides/embeddings
- [S35] jinaai/jina-embeddings-v3 model card: https://huggingface.co/jinaai/jina-embeddings-v3
- [S36] jinaai/jina-reranker-v2-base-multilingual model card: https://huggingface.co/jinaai/jina-reranker-v2-base-multilingual
- [S37] Qwen/Qwen3-Embedding-0.6B model card: https://huggingface.co/Qwen/Qwen3-Embedding-0.6B
- [S38] Crawl4AI LICENSE and README: https://github.com/unclecode/crawl4ai
- [S39] Firecrawl README: https://github.com/firecrawl/firecrawl
- [S40] Docling document model: https://github.com/docling-project/docling/blob/main/docs/concepts/docling_document.md
- [S41] Marker README, Commercial usage: https://github.com/datalab-to/marker
- [S42] MinerU LICENSE.md: https://github.com/opendatalab/MinerU/blob/master/LICENSE.md
- [S43] LinkML README and repository licence: https://github.com/linkml/linkml
- [S44] LinkML generators directory: https://github.com/linkml/linkml/tree/main/packages/linkml/src/linkml/generators
- [S45] LinkML Pydantic generator docs: https://linkml.io/linkml/generators/pydantic.html
- [S46] Vale README: https://github.com/vale-cli/vale
- [S47] Vale docs, source code formats: https://docs.vale.sh/formats/code
- [S48] Pydantic README, repository licence and JSON Schema docs: https://github.com/pydantic/pydantic (JSON Schema: https://github.com/pydantic/pydantic/blob/main/docs/concepts/json_schema.md)
- [S49] DeepEval README and `pyproject.toml`: https://github.com/confident-ai/deepeval
- [S50] promptfoo README: https://github.com/promptfoo/promptfoo
- [S51] APScheduler 3.x README: https://github.com/agronholm/apscheduler/blob/3.x/README.rst
- [S52] DBOS Transact (Python) README and `pyproject.toml`: https://github.com/dbos-inc/dbos-transact-py
- [S53] Temporal README: https://github.com/temporalio/temporal
- [S54] Prefect README: https://github.com/PrefectHQ/prefect
- [S55] Dramatiq README, License section: https://github.com/Bogdanp/dramatiq
- [S56] Neo4j Python driver README: https://github.com/neo4j/neo4j-python-driver
- [S57] GitHub REST API, `GET /repos/{owner}/{repo}` for each repository named above (licence SPDX id, language, `pushed_at`, `archived`): https://api.github.com/
