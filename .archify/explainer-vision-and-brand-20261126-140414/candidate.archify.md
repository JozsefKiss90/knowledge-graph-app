# What does the vision and brand proposal say? {#vision-brand}

The proposal names the product **Twofold** and gives it one promise: show the calls open now and the funded track record in one place. It informs the decision to commit proposal effort and never makes it.

- Of 17 offers in the full-integration picture, 7 are built, 4 are next and 6 are targets that are untested on our data.[](source:vision)
- Four high-gain offers stay outside the vision, because they need user accounts or a change to an ADR.
- Eight practices turn the product's rules into a standard a research office can adopt without the product.
- "EU Graphs" is dropped: "graph" is a banned mechanism word, and the brand must never look like an EU service.

@answer scope="Proposal dated 2026-11-26, not decided · public copy may state only Live lines as fact · the awarded half becomes Live when the production seed lands"
@meta locale=en
@source vision title="Product vision and brand identity (proposal)" path=.scratch/product-vision/VISION-AND-BRAND.md
@source ranking title="Offer ranking for the four alternatives" path=.scratch/capability-discovery/offer-ranking.md
@source tools title="Tool discovery research note" path=.scratch/capability-discovery/research/tool-discovery.md

## How do the two halves meet? {#join}

@architecture id=two-halves title="Money on offer and money awarded, joined for two jobs"
| role external | Official source |
| role backend | The join |
| role frontend | What the user sees |
| role database | User job |
| portal | Funding and Tenders portal | external |
| cordis | CORDIS | external |
| tagging | Subject-area tagging | backend |
| calls | Open calls by programme | frontend |
| fields | Research-field explorer | frontend |
| record | Funded track record | frontend |
| orgs | Organisations view | frontend |
| compare | Call-level compare | frontend |
| monitor | Monitoring | database |
| decide | Deliberation | database |
| portal > calls | on offer |
| cordis > tagging | awarded |
| calls > tagging | |
| tagging > record | | emphasis |
| tagging > orgs | |
| tagging > fields | |
| record > compare | |
| calls > monitor | |
| fields > monitor | |
| record > decide | | emphasis |
| orgs > decide | |
| compare > decide | |

@steps id=join-steps
| s-portal | Funding and Tenders portal | Publishes the money on offer: the calls open now. Budgets here are indicative. | two-halves | portal |
| s-cordis | CORDIS | Records the money awarded: real projects, organisations and euros. | two-halves | cordis |
| s-tagging | Subject-area tagging | Curated by hand. It links each call to funded work in the same area, not to projects the call itself funded. | two-halves | tagging |
| s-record | Funded track record | Funded projects and awarded euros on every call. It shows who won and how much, never odds. | two-halves | record |
| s-orgs | Organisations view | One list read two ways: who wins this kind of work, and who you could team up with. | two-halves | orgs |
| s-monitor | Monitoring | Every week: "Something changed in my field. What is fundable now?" This earns the return visit. | two-halves | monitor |
| s-decide | Deliberation | A few times a year: "Is this one worth committing to?" This is where the product pays for itself. | two-halves | decide |

## Who is it for, and what is the vision? {#vision}

@facts
| Vision | Every decision to commit months of proposal effort to a European research call is made with the funded track record in view. |
| Mission | Turn a leap of faith into a calibrated bet, for the people who steer scarce proposal effort. |
| Category | European research-funding intelligence. The word appears in public only once the awarded half is Live. |
| Primary user | The research-office professional: a grant advisor or research manager who steers a portfolio and thinks in fields. |
| Also served | The PI they support, whose single-topic view is a filtered case of the same portfolio. |

## What is built, what is next, and what is only a target? {#status}

```mermaid title="Status of the 17 offers in the full-integration table (counted from the proposal)"
pie
  "Built" : 7
  "Next" : 4
  "Target" : 6
```

Count: 7 + 4 + 6 = 17. "What changed" is counted as Next; its scheduled refresh and page watcher are Target.

| What the user gets | Status |
| --- | --- |
| Open calls in the shape of the work programme | {good:Built} |
| A funded track record on every call | {good:Built} |
| Organisations read two ways | {good:Built} |
| A field-first way in | {good:Built} |
| Shortlisted calls side by side, with evidence | {good:Built} |
| An assistant that cites the data and never rules | {good:Built} |
| Related calls on a call page (second wave) | {good:Built} |
| The exact projects a closed predecessor topic funded | {caution:Next} |
| "What changed" on watched calls and in your fields | {caution:Next} |
| Spreadsheet export and a view shared by link | {caution:Next} |
| One step from a funded project to its results on CORDIS | {caution:Next} |
| Ask in your own words and get ranked calls | Target |
| The complete research-field hierarchy, in six languages | Target |
| Call conditions you can filter and compare | Target |
| Every figure answers "says who, as of when" | Target |
| Data that is checked before you see it | Target |
| An assistant tested on every release | Target |

@callout level=warning title="What the labels promise"
| Built means in the app today. The awarded half shows data only once the production seed lands. |
| Next means a top-four item in the offer ranking, not built. Target depends on a shortlisted tool that is untested on our data. |

## What stays out? {#out}

The product will never be four things:

@list ordered=true
| **Not a proposal-writing or submission tool.** It points to the official portal and never imitates it. |
| **Not a publications or citation index.** Funding, not scholarship. |
| **Not a grants-alert CRM.** A shortlist and "what changed", yes. Pipelines, reminders and email campaigns, no. |
| **Not an adjudicator.** It surfaces, ranks by relevance and cites. It gives no eligibility ruling, no winnability score and no single pick. |

Four offers ranked highest on gain alone.[](source:ranking) They wait for a decision:

| Offer | What blocks it |
| --- | --- |
| Saved searches with notifications | Needs user accounts; email delivery is out by ADR-0002 #3 {bad:Blocked} |
| A collaboration network: who wins with whom | Heavy to compute; risks reading as an impact claim (ADR-0006 #3) {caution:Risky} |
| Notes, assignment and status on the shortlist | Pipeline management, out by ADR-0002 #3 {bad:Blocked} |
| Recommendation from a researcher profile | Needs accounts; matching on publications is out by ADR-0002 #2 {bad:Blocked} |

## What standard can a research office adopt? {#standard}

These eight practices are the product's rules turned outward. They hold with or without the product.

@list ordered=true
| **Evidence before effort.** No proposal starts until someone has looked at what was funded in the area, by whom and for how much. |
| **Keep the two halves apart in every sentence.** Money on offer is indicative. Money awarded is real. |
| **Awards are not odds.** A list of winners says nothing about how many applied. |
| **Counts are not impact.** Number of projects, awarded euros and importance are three different things. |
| **Say who, and as of when.** Every figure passed to a researcher carries its source and its date. |
| **An empty result is a finding with a scope.** "No EU-funded projects found in this area" is not "nobody works on this". |
| **Advise, do not rule.** Give the researcher the evidence and a ranked shortlist. The commitment is theirs. |
| **Monitor by field, decide by call.** Watch your fields continuously, so deliberation starts from a shortlist. |

## What is the brand? {#brand}

@facts
| Name | Twofold (recommended). "knowledge-graph-app" stays the internal codename. |
| Descriptor | European research funding, on offer and awarded. |
| Tagline | See the call. See who has been funded. |
| Alternate tagline | Open calls and the funded track record behind them, in one place. |

| Candidate | Reads as | Weakness |
| --- | --- | --- |
| Twofold {good:Recommended} | Two halves, seen together. Short, neutral, makes no claim | Carries the domain only through the tagline |
| Precedent | The funded track record that precedes a call | Legal overtone; could hint at prediction {caution:Prediction} |
| Calls & Awards | Exactly what it shows | Generic; hard to protect or search for |

@callout level=open-question title="Availability is unchecked"
| Trademark and domain availability have not been checked for any of the three names. |

| Trait | Means | Does not mean |
| --- | --- | --- |
| Evidential | Shows the source and the date | Dense or academic |
| Plain | Short words, real numbers, honest empty states | Casual or chatty |
| Calm | No urgency, no countdown pressure | Passive: it still ranks and recommends |
| Independent | Adjacent to the official sources, credits them | Official, or critical of them |
| Respectful | Treats the reader as the expert who decides | Deferential about the facts |

## Which words does the voice use, and how does it look? {#voice}

| Say | Never say |
| --- | --- |
| on offer, advertised, indicative budget | committed, allocated, spent (for money on offer) |
| awarded, funded projects, awarded euros | disbursed, proof, stats |
| funded track record in this area | "behind this call" as ownership, success rate, odds, chance |
| research field | topic, tag, keyword (for fields) |
| organisation, coordinator, who you could team up with | institution, winner ranking |
| in one place | in one graph, knowledge graph, any mechanism word |
| research-office professional, PI | admin, applicant, grantee |
| ranked by relevance | match score, fit percentage |

The visual direction follows from the pair:

- **Two colours, used the same way everywhere:** one for money on offer, one for money awarded.
- **Indicative and real look different.** Awarded figures are solid. Advertised figures are outline or hatch.
- **Build on the existing blue-glass interface** (`--lc-*` and `--d2-*` tokens).
- **Stay clear of EU insignia.** No ring of stars, and no flag blue with flag yellow as the identity pair.
- **Source and date are part of the design.** Each evidence surface has a fixed place for both.
- **The logo** is two parts that read as one mark. It is not designed yet.

## What does each audience hear? {#messaging}

| Audience | Lead with | Proof to show |
| --- | --- | --- |
| Research-office professional | "What is fundable in my fields this week, and is it worth it?" | Field-first entry, the monitoring home, evidence one step from every call |
| Research manager or director | Proposal effort directed by evidence across the whole portfolio | The eight practices as a house standard; compare with evidence |
| PI | "Who has been funded to do this, and who could I work with?" | Funded track record on a call; the organisation view |
| National Contact Point or network | A query surface that complements advice and newsletters | It links out to the official portal and credits CORDIS |

State the differences without disparaging the source:

| Alternative | What it does well | What Twofold adds |
| --- | --- | --- |
| Official Funding & Tenders portal | Authoritative, live, and where every application is made | The funded track record on the call, and navigation by programme structure |
| CORDIS | The full record of funded projects | A way in from an open call, and organisations as a view of their own |
| Spreadsheet, newsletters and forwarded emails | Flexible, familiar, in the local language | A query surface, and a join that persists |
| Subscription grant databases | Breadth across many funders | Horizon structure and awarded euros on the call, open without a subscription |

@callout level=warning title="Do not claim that nobody publishes success rates"
| The Commission's Horizon Dashboard publishes them. Twofold leaves them out by choice. |

## What does the product ask of collaborators, and offer back? {#collaboration}

| With | We ask for | We offer |
| --- | --- | --- |
| Research offices | 30 to 50 real questions, each with the calls a good answer should return; weekly use of the monitoring home | Early access, and a search tuned to how advisors ask |
| Subject specialists | Review of the curated subject-area tagging per programme | Named credit; tagging that stays hand-checked (ADR-0004) |
| National Contact Points | A check that our wording and link-outs sit well beside their advice | A field-first query surface to point clients to |
| Data providers and the Commission | Clarity on reuse terms for the calls API and EuroSciVoc | Attribution on every surface; no imitation of official services |
| Contributors | Work that keeps the contract: real data, honest empty states, no verdicts | A documented domain: `GLOSSARY.md` and the ADRs |

## What is still open or unverified? {#open}

Tick each item once it is decided or tested.[](source:tools)

- [ ] Decide the name. Twofold is a proposal, and availability is unchecked.
- [ ] Land the production seed before "intelligence" appears in public copy.
- [ ] Test every Target line on our data: embedding retrieval on EU funding text, Docling on "Specific conditions" tables, changedetection.io against the portal.
- [ ] Upgrade the backend from Python 3.9 and driver 5.x. Hybrid retrieval and Docling need Python 3.10 or later, and the current release needs driver 6.x.
- [ ] Settle licences before any commercial use: PyMuPDF is AGPL-3.0 in the served backend, and EuroSciVoc reuse terms were not found.
- [ ] Test the "six languages" claim. It comes from the vocabulary's and the models' documentation, not from a test.
- [ ] Decide how exact call-to-project evidence sits beside ADR-0001's subject-area evidence.
