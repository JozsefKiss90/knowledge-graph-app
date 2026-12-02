# What single picture do the three capability-discovery notes add up to? {#capability-picture}

The three notes converge on **six candidate capabilities**. Each one pairs a documented gap in the alternatives with a data source that joins exactly and a tool that fits the current stack. None needs a new store or breaks an ADR.

- The alternatives lead on account-backed monitoring; no alternative documents work-programme structure or a research-field route into open calls.[](source:gap)
- The top data sources join on identifiers the graph already holds: project id, PIC, topic id and EuroSciVoc path.[](source:data)
- Of 166 tools in ten clusters, 36 rows were shortlisted, and the strongest ones are already inside Neo4j.[](source:tools)
- The most tempting additions are the barred ones: success rates, publications, email reminders and open-web search.

@answer scope="Synthesis of three research notes dated 2026-11-26 · the six-way grouping is this page's reading, not a verdict · now / later / no waits for CAPABILITY-MAP.md"
@meta locale=en
@source gap title="Alternatives gap research note" path=.scratch/capability-discovery/research/alternatives-gap.md
@source data title="Data sources research note" path=.scratch/capability-discovery/research/data-sources.md
@source tools title="Tool discovery research note" path=.scratch/capability-discovery/research/tool-discovery.md

## How do sources, tools and capabilities connect to the user's jobs? {#map}

@architecture id=capability-map title="From data sources and tools to candidate capabilities"
| role external | Data source |
| role backend | Tool or technique |
| role frontend | Candidate capability |
| role database | User job |
| esv | EuroSciVoc SKOS files | external |
| calltext | Ingested call text | external |
| results | Projects and Results index | external |
| bulk | CORDIS dropped fields | external |
| registry | PIC identity sources | external |
| wppdf | Work-programme PDFs | external |
| golden | Golden query set | backend |
| indexes | Neo4j search indexes | backend |
| docling | Docling table extraction | backend |
| hashes | Content hashes and manifests | backend |
| refresh | Scheduled refresh | backend |
| search | Ranked search in structure | frontend |
| fields | Full field hierarchy | frontend |
| evidence | Evidence beyond Horizon | frontend |
| orgs | Organisation identity | frontend |
| conditions | Complete call conditions | frontend |
| changed | What-changed feed | frontend |
| find | Find the right calls | database |
| worth | Judge if worth it | database |
| monitor | Monitor my fields | database |
| calltext > indexes | |
| golden > indexes | measures |
| indexes > search | | emphasis |
| esv > fields | |
| results > evidence | exact join | emphasis |
| bulk > orgs | VAT, NUTS |
| registry > orgs | PIC |
| wppdf > docling | |
| docling > conditions | untested | dashed |
| hashes > changed | |
| refresh > changed | |
| search > find | |
| fields > find | |
| evidence > worth | |
| orgs > worth | |
| conditions > worth | |
| changed > monitor | | emphasis |

@steps id=capability-steps
| s-search | Ranked search in structure | Gap: the portal search is flat, and generic databases add AI semantic search without any programme hierarchy. Today the assistant scores keywords in memory (`call_search.py`). A Neo4j full-text index is the new baseline; embeddings stay only if they beat it. | capability-map | search |
| s-fields | Full field hierarchy | Gap: no alternative documents a EuroSciVoc filter on open calls. The official SKOS files give the whole hierarchy and six languages. The join is exact: the last segment of `ResearchField.code` equals `skos:notation`. | capability-map | fields |
| s-evidence | Evidence beyond Horizon | Gap: Digital Europe, Creative Europe and Erasmus+ have calls here but no funded track record. The portal's own Projects and Results index carries those programmes and joins on project id, PIC, topic id and call id. | capability-map | evidence |
| s-orgs | Organisation identity | Gap: the portal has organisation profiles and a live partner search. Our parser drops `vatNumber`, NUTS and the SME flag from records it already downloads. Keeping them unlocks the VAT join; PIC resolves to ROR through OpenAIRE. | capability-map | orgs |
| s-conditions | Complete call conditions | TRL and EU contribution per project sit in the per-topic "Specific conditions" table (ADR-0008). Docling extracts table structure, but its accuracy on these PDFs is untested. It runs offline, outside the API image. | capability-map | conditions |
| s-changed | What-changed feed | Gap: every alternative documents saved searches, subscriptions and notifications; ours live in browser `localStorage`. An in-app feed from diffing ingests is in scope. Email and deadline reminders are not (ADR-0002 #3). | capability-map | changed |

## Which gaps are open to us, and which are barred? {#gaps}

The gap note's matrix has 24 capability rows. In two of them no alternative documents anything: navigation by work-programme structure, and a research-field route into open calls.[](source:gap)

| Gap in the alternatives' favour | Who documents it | Open to us? |
| --- | --- | --- |
| Saved searches tied to an account | Portal, CORDIS, generic databases | In scope {good:Open} |
| "What changed" on a watched call | Portal, generic databases | In scope, in-app only {good:Open} |
| Exact call to funded projects, closed calls | Portal, CORDIS | In scope; read against ADR-0001 {caution:Decide} |
| Export, RSS, sharing a view | CORDIS, generic databases | In scope; CSV helper exists {good:Open} |
| Distribution to colleagues | Generic databases | Sharing yes, assignment no {caution:Partial} |
| Live partner announcements | Portal | Link-out only {caution:Partial} |
| Email alerts and deadline reminders | All four | ADR-0002 #3 {bad:Barred} |
| Proposal counts and success rates | Horizon Dashboard | ADR-0006 #4 {bad:Barred} |
| Profile-based recommendation | Generic databases | ADR-0002 #2 {bad:Barred} |

@callout level=warning title="Two corrections to our own framing"
| The Commission publishes success rates in the Horizon Dashboard. Our copy may say we do not show odds; it must not imply nobody publishes them. |
| The builder already writes an exact `FUNDED_UNDER` link where a project's call or topic matches. Surfacing it for closed calls is a product decision, not a data gap. |

## Which data sources are worth joining? {#sources}

The data note ranks 15 sources by value multiplied by ease of join. Six clear the bar; two look attractive and breach the honesty contract.[](source:data)

| Source | Join | Use and caveat |
| --- | --- | --- |
| F&T Projects and Results index | Exact: project id, PIC, topic id, call id {good:Top} | Awards for non-Horizon programmes; one record per language, so deduplicate; API terms unverified |
| CORDIS bulk fields | Exact, same id space | VAT, NUTS, SME flag, grant DOI; prerequisite for three other sources {good:Free} |
| Participant Register | Exact: PIC | Registry facts only, never an eligibility ruling |
| OpenAIRE, organisations only | Exact: PIC | PIC to ROR and Wikidata; anything past identity breaches ADR-0002 #2 {caution:Narrow} |
| EuroSciVoc | Exact: notation | Hierarchy, definitions, six languages; CC BY 4.0 |
| Financial Transparency System | Exact on VAT, once stored | Yearly commitments, not awards; never sum with CORDIS euros {caution:Label} |
| Horizon Dashboard, ERC proposals | Exact in principle | Success rates; no ingest {bad:Barred} |
| Kohesio, keep.eu, TED | Fuzzy or absent | Regional funds and tenders; not research funding {bad:Skip} |

@facts
| Projects and Results records, live count | 2,133,105 including per-language duplicates |
| Participant Register records, live count | 1,360,303 |
| Sources ranked | 15 |

## In what order do the tools depend on each other? {#order}

This is sequencing by dependency, taken from the tool note. It is not a build recommendation.[](source:tools)

@steps id=tool-order
| t1 | Golden query set | Write 30 to 50 judged advisor queries and score Recall@k and MRR. Nothing in search can be judged without it. |
| t2 | Neo4j full-text index | Replace the in-memory keyword scorer and measure it against the golden set. No new service. |
| t3 | Graph health and schema checks | Run Cypher checks after each seed; validate `curated_queries` files with JSON Schema. |
| t4 | Banned-wording assertions | Use promptfoo to fail any assistant answer that states odds, eligibility or a single pick. |
| t5 | Python 3.10 upgrade | The backend image is `python:3.9`. The upgrade unlocks neo4j-graphrag, Docling and DBOS. |
| t6 | Embedding model trial | Try BGE-M3 or multilingual-E5 on the vector index. Keep it only if it beats the full-text baseline. |
| t7 | Docling trial | Test on the CL3 and CL4 work-programme PDFs in the offline ingest environment. |
| t8 | Scheduled refresh | Add APScheduler 3.x, pinned below 4, or a second cron container, once the Railway seed is live. |

@callout level=note title="Dropped on principle"
| Tools that build a graph by LLM extraction conflict with curated tagging (ADR-0004). |
| Open-web search in the assistant breaks grounding (ADR-0005). |
| Scholarly APIs such as OpenAlex and Crossref are the publications graph that ADR-0002 #2 rules out. |
| A second vector store would split the join across two systems. |

## Which use cases does each capability serve? {#use-cases}

| Use case | Capability | Evidence it is wanted |
| --- | --- | --- |
| "Something changed in my field" | What-changed feed, scheduled refresh | Every alternative ships notifications |
| "What is fundable in field X?" | Ranked search, full field hierarchy | Newsletters are push-only, with no query surface |
| "Is this call worth committing to?" | Evidence beyond Horizon, complete call conditions | Research Professional links an opportunity to previous winners |
| "Who could I partner with?" | Organisation identity | Portal partner search and organisation profiles |
| "Send this to my PIs" | Share a view, export | Pivot-RP and GrantForward admin tools |

## What must be settled before the grilling session? {#open}

@callout level=open-question title="Unverified items that decide feasibility"
| No readable page licenses third-party use of the `api.tech.ec.europa.eu/search-api` endpoints. This is the main open question for the top-ranked source. |
| Full-text index availability in Neo4j Community Edition is not stated by edition. |
| Whether generic databases carry Horizon topics at topic level is not stated on any first-party page. |

- [ ] Confirm the terms of use for the F&T search API before building on the Projects and Results index.
- [ ] Decide whether PyMuPDF, which is AGPL-3.0, can leave `backend/requirements.txt` since the parsers run offline.
- [ ] Keep `vatNumber`, NUTS, SME flag and grant DOI in `cordis_parser.py` on the next ingest.
- [ ] Name a domain person to judge the golden query set.
- [ ] Check user-facing copy for any claim that nobody publishes success rates.
- [ ] Decide whether user accounts are in this phase; saved searches and the change feed depend on it.
