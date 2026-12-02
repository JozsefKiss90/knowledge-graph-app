# Product vision and brand identity

Proposal, written 2026-11-26. Not yet decided; see "Open decisions" at the end.

Inputs: `CLAUDE.md` §Product, `GLOSSARY.md`, ADR-0001 to 0008,
`.scratch/capability-discovery/offer-ranking.md` and
`.scratch/capability-discovery/research/tool-discovery.md`.

## How to use this document

It serves three readers:

- **Marketing** takes copy from sections 1, 6 and 7. Only lines whose status is **Live** may be
  stated as fact in public.
- **Collaborators** (research offices, National Contact Points, data providers) read sections 1 to 5
  and section 8.
- **Research managers** can use section 5 on its own, as a standard of practice that does not depend
  on the product.

Status labels used throughout:

| Label | Meaning |
|---|---|
| **Built** | In the app today. The awarded half shows data once the production seed lands, and becomes **Live** then. |
| **Next** | Top-four item in the offer ranking. Not built. |
| **Target** | Depends on adopting a tool from the tool-discovery shortlist. Untested on our data. |
| **By decision only** | Needs user accounts or a change to an ADR. Not planned. |

Working name in this document: **Twofold** (see 6.1). "EU Graphs" is not used, for the two reasons
given there.

## 1. Vision

**One sentence.** Every decision to commit months of proposal effort to a European research call is
made with the funded track record in view.

**The longer form.** European research funding is published in two halves that never meet. One half
is the money on offer: the calls open now. The other is the money already awarded: the real projects,
organisations and euros behind this kind of work. Twofold shows both in one place, so a research
office can find the right call and see at once who has actually been funded to do it. It informs the
decision. It never makes it.

**Mission.** Turn a leap of faith into a calibrated bet, for the people who steer scarce proposal
effort.

**Category.** European research-funding intelligence. Here intelligence means evidence that makes
you better informed, not a system that judges for you. The word appears in public only once the
awarded half is Live.

## 2. Who it serves, and the job

- **Primary: the research-office professional.** A grant advisor or research manager at a university
  or research organisation, who steers a portfolio of researchers and thinks in fields.
- **Served alongside: the PI** they support, whose single-topic view is a filtered case of the same
  portfolio.

The job has two stages:

1. **Monitoring, every week.** "Something changed in my field. What is fundable now?"
2. **Deliberation, a few times a year.** "Is this one worth committing to?"

Monitoring earns the return visit. Deliberation is where the product pays for itself.

## 3. The product at full integration

This is the target state with every shortlisted tool adopted and every top-four offer shipped. The
left column is wording a user could read. The middle column is internal and never appears in public
copy.

| What the user gets | What stands behind it | Status |
|---|---|---|
| Open calls laid out in the shape of the work programme: Pillar, Programme, Destination, Call | The drill-down and call detail | Built |
| A funded track record in this area on every call: funded projects, awarded euros, organisations | CORDIS ingest joined to calls by curated subject-area tagging | Built |
| Organisations read two ways: who wins this kind of work, and who you could team up with | Organisation view and dossier | Built |
| A field-first way in: start from your research field, not from the programme | Research-field explorer | Built |
| Shortlisted calls side by side, each with its evidence | Call-level compare | Built |
| An assistant that answers from the data, cites it, and never rules | Grounded assistant (ADR-0005) | Built |
| Related calls on a call page | Related calls by shared research fields, staged for the second wave | Built |
| For a closed predecessor topic, the exact projects it funded, labelled apart from subject-area evidence | Exact join on topic and call identifiers | Next |
| "What changed" on the calls you watch, and what is new or closing in your fields since your last visit | A diff between ingests using content hashes; scheduled refresh (APScheduler); an operator-side page watcher (changedetection.io) | Next, then Target |
| Take it with you: calls and evidence as a spreadsheet, a shortlist or view shared by link | The existing CSV helper; view state in the link | Next |
| One step from any funded project to its deliverables and results on CORDIS | A link per project | Next |
| Ask in your own words and get ranked calls, each returned with its place in the programme and its track record | Full-text and vector indexes in the existing database, a multilingual embedding model (BGE-M3 or multilingual-E5), hybrid retrieval (neo4j-graphrag) | Target |
| The complete research-field hierarchy, with labels in six languages | The official EuroSciVoc files loaded with rdflib | Target |
| Call conditions you can filter and compare: action type, EU contribution per project, technology readiness level | Table extraction from work-programme PDFs (Docling); done by hand so far for Clusters 3 and 4 | Target |
| Every figure answers "says who, as of when" | Source manifests and checksums on every ingested source | Target |
| Data that is checked before you see it | Typed ingest contracts (Pydantic), schema checks on the curated tagging, a post-ingest health report | Target |
| A promise you can audit: the assistant is tested on every release for citations that exist and for wording it must never use | A judged query set with Recall@k and MRR; Ragas or DeepEval; promptfoo assertions for banned wording | Target |

Four further offers ranked highest on gain alone. They stay outside the vision until decided:

| Offer | What blocks it |
|---|---|
| Saved searches tied to an account, with notifications | Needs user accounts; email delivery is out by ADR-0002 #3 |
| A collaboration network: who wins with whom | Heavy to compute; risks reading as an impact claim (ADR-0006 #3) |
| Notes, assignment and status on the shortlist | Pipeline management, out by ADR-0002 #3 |
| Recommendation from a researcher profile | Needs accounts; matching on publications is out by ADR-0002 #2 |

## 4. What it will never be

1. **Not a proposal-writing or submission tool.** It points to the official portal and never
   imitates it.
2. **Not a publications or citation index.** Funding, not scholarship.
3. **Not a grants-alert CRM.** A shortlist and "what changed", yes. Pipelines, reminders and email
   campaigns, no.
4. **Not an adjudicator.** It surfaces, ranks by relevance and cites. It gives no eligibility ruling,
   no winnability score and no single "pick this one".

## 5. A standard for research management

These eight practices are the product's rules turned outward. A research office can adopt them with
or without the product.

1. **Evidence before effort.** No proposal starts until someone has looked at what has been funded
   in the area, by whom and for how much.
2. **Keep the two halves apart in every sentence.** Money on offer is indicative. Money awarded is
   real. Never report one under the other's name.
3. **Awards are not odds.** A list of winners says nothing about how many applied. Do not quote a
   success rate you cannot source.
4. **Counts are not impact.** Number of projects, awarded euros and importance are three different
   things. Report each as what it is.
5. **Say who, and as of when.** Every figure passed to a researcher carries its source and its date.
6. **An empty result is a finding with a scope.** "No EU-funded projects found in this area" is not
   "nobody works on this".
7. **Advise, do not rule.** Give the researcher the evidence and a ranked shortlist. The commitment
   is theirs.
8. **Monitor by field, decide by call.** Watch your fields continuously, so that deliberation starts
   from a shortlist and not from a search box.

## 6. Brand identity

### 6.1 Name

"EU Graphs" conflicts with two decisions already recorded in `CLAUDE.md`: mechanism words such as
"graph" are banned in user-facing wording, and the brand must never appear to be an EU service.
"knowledge-graph-app" stays the internal codename.

The name and tagline together must carry the domain (European research funding) and the join
promise (what is on offer, who is really funded).

| Candidate | Reads as | Weakness |
|---|---|---|
| **Twofold** (recommended) | Two halves, seen together. Short, neutral, makes no claim | Carries the domain only through the tagline |
| Precedent | The funded track record that precedes a call | Legal overtone; could hint at prediction |
| Calls & Awards | Exactly what it shows | Generic; hard to protect or search for |

Trademark and domain availability have not been checked for any of the three.

### 6.2 Tagline and descriptor

- **Descriptor (always with the name):** European research funding, on offer and awarded.
- **Tagline:** See the call. See who has been funded.
- **Alternate tagline:** Open calls and the funded track record behind them, in one place.

### 6.3 Positioning statement

For research-office professionals and the PIs they support, who must decide where to spend scarce
proposal effort, Twofold is European research-funding intelligence that shows open calls and the
real funded track record in one place. The official sources keep those two halves apart.

### 6.4 Personality

| Trait | Means | Does not mean |
|---|---|---|
| Evidential | Shows the source and the date | Dense or academic |
| Plain | Short words, real numbers, honest empty states | Casual or chatty |
| Calm | No urgency, no countdown pressure | Passive: it still ranks and recommends |
| Independent | Adjacent to the official sources, credits them | Official, or critical of them |
| Respectful | Treats the reader as the expert who decides | Deferential about the facts |

### 6.5 Voice

- State what the data shows, then where it comes from.
- Use numbers only when they are real, and name the unit: "awarded euros", "funded projects".
- Recommend and cite. Never rule.
- Empty states say what was looked for, where, and what the absence does not prove.
- No superlatives about the product. Describe what it does.

| Say | Never say |
|---|---|
| on offer, advertised, indicative budget | committed, allocated, spent (for money on offer) |
| awarded, funded projects, awarded euros | disbursed, proof, stats |
| funded track record in this area | "behind this call" as ownership, success rate, odds, chance |
| research field | topic, tag, keyword (for fields) |
| organisation, coordinator, who you could team up with | institution, winner ranking |
| in one place | in one graph, knowledge graph, any mechanism word |
| research-office professional, PI | admin, applicant, grantee |
| ranked by relevance | match score, fit percentage |

### 6.6 Visual direction

- **The core device is a pair.** Two colours, used the same way everywhere: one for money on offer,
  one for money awarded. A reader should learn the pairing once and read every screen by it.
- **Indicative and real look different.** Awarded figures are drawn solid. Advertised figures are
  drawn as outline or hatch, so an indicative budget cannot be mistaken for a grant at a glance.
- **Build on the existing blue-glass interface** (`--lc-*` and `--d2-*` tokens). It already reads as
  calm and official-adjacent.
- **Stay clear of EU insignia.** No ring of stars, no flag blue with flag yellow as the identity
  pair, no imitation of Commission page furniture.
- **Source and date are part of the design.** Each evidence surface has a fixed place for "source"
  and "as of".
- **The logo** follows from the pair: two parts that read as one mark. Not designed yet.

## 7. Messaging

### 7.1 Boilerplate

**One line.** Twofold shows European research funding in two halves, the calls open now and the
projects already funded, in one place.

**Short (about 50 words).** A Horizon Europe proposal takes months. Twofold helps research offices
decide where that effort goes. It lays out open calls in the shape of the work programme and puts the
funded track record next to each one: the projects, the organisations and the awarded euros. It
shows the evidence and leaves the decision to you.

**Long (about 110 words).** The official sources publish European research funding in two places.
One lists the calls on offer. The other records what was awarded. A research office that wants to
know whether a call is worth months of work has to join them by hand. Twofold makes that join. Find
calls by programme structure or by research field, then see who has been funded in that area, for
how much, and who you could team up with. Compare shortlisted calls side by side with their
evidence. Every figure is a real award with its source and date. Twofold gives no odds and no
verdicts. It is independent of the European Commission and links to the official portal for
everything that follows.

All three depend on the awarded half being Live.

### 7.2 By audience

| Audience | Lead with | Proof to show |
|---|---|---|
| Research-office professional | "What is fundable in my fields this week, and is it worth it?" | Field-first entry, the monitoring home, evidence one step from every call |
| Research manager or director | Proposal effort directed by evidence across the whole portfolio | Section 5 as a house standard; compare with evidence |
| PI | "Who has been funded to do this, and who could I work with?" | Funded track record on a call; the organisation view |
| National Contact Point or network | A query surface that complements advice and newsletters | It links out to the official portal and credits CORDIS |

### 7.3 Against the alternatives

State these as differences, without disparaging the source.

| Alternative | What it does well | What Twofold adds |
|---|---|---|
| Official Funding & Tenders portal | Authoritative, live, and where every application is made | The funded track record on the call, and navigation by programme structure |
| CORDIS | The full record of funded projects | A way in from an open call, and organisations as a view of their own |
| Spreadsheet, newsletters and forwarded emails | Flexible, familiar, in the local language | A query surface, and a join that persists |
| Subscription grant databases | Breadth across many funders | Horizon structure, awarded euros and organisations on the call, open without a subscription |

Do not write that nobody publishes success rates: the Commission's Horizon Dashboard does. Twofold
leaves them out by choice.

## 8. Collaboration

What the product needs from others, and what it offers back.

| With | We ask for | We offer |
|---|---|---|
| Research offices | 30 to 50 real questions, each with the calls a good answer should return. This judged set is what every search improvement is measured against. Also weekly use and critique of the monitoring home | Early access, and a search tuned to how advisors actually ask |
| Subject specialists | Review of the curated subject-area tagging per programme | Named credit; tagging that stays hand-checked (ADR-0004) |
| National Contact Points | A check that our wording and link-outs sit well beside their advice | A field-first query surface to point clients to |
| Data providers and the Commission | Clarity on reuse terms for the calls API and EuroSciVoc | Attribution on every surface; no imitation of official services |
| Contributors | Work that keeps the contract: real data, honest empty states, no verdicts | A documented domain: `GLOSSARY.md` and the ADRs |

## Open decisions and things not verified

- **The name.** Twofold is a proposal. Availability is unchecked.
- **"Intelligence" in public copy** waits for the production seed.
- **Every Target line is untested on our data.** In particular: retrieval quality of any embedding
  model on EU funding text, Docling on the "Specific conditions" tables, and changedetection.io
  against the portal.
- **Hybrid retrieval and Docling need Python 3.10 or later**, and the current hybrid retrieval
  release needs the 6.x database driver. The backend is on Python 3.9 and driver 5.x.
- **Licences to settle before any commercial use:** PyMuPDF is AGPL-3.0 and is in the served
  backend's requirements; EuroSciVoc reuse terms were not found.
- **"Six languages" and "your own words in any language"** come from the vocabulary's and the
  models' own documentation, not from a test.
- **Exact call-to-project evidence** needs a decision on how it sits beside ADR-0001's subject-area
  evidence.
