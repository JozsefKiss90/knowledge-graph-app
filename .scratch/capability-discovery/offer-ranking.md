# Offer ranking across the four alternatives

Written 2026-11-26. Source: `research/alternatives-gap.md`, with join keys checked against
`research/data-sources.md`.

Each "Still does not do" line is read as an opening we can own. Each list is ranked by highest
gain, then lowest risk and cost, and the top four are kept. One further pick per alternative
ignores risk and cost. Gain, risk and cost ratings are judgement, not estimates.

One item tops three of the four lists: showing the funded track record on an open call. It is
already built and waits only on the Railway seed.

## 1. Official F&T portal

| # | Offer | List | Gain | Risk and cost |
|---|---|---|---|---|
| 1 | Funded track record on the call page | Still does not do | Highest: this is the join | Low: built, needs the seed |
| 2 | Exact call/topic → funded projects for closed calls | Offers | High: shows what a predecessor topic really funded | Low to medium: topic and call ids are already exact join keys per `data-sources.md`; must be labelled apart from subject-area evidence (ADR-0001) |
| 3 | In-app "what changed" on a watched call (subscriptions without the email) | Offers | High: the monitoring trigger | Medium: needs a diff between ingests; in scope by ADR-0002 #3 |
| 4 | Export of call search results | Still does not do | Medium | Very low: the CSV helper exists |

**Ignoring risk and cost:** account-backed saved searches with notifications. The note calls
this the alternatives' biggest practical lead; it needs user accounts, and email delivery is out
by ADR-0002 #3. Success rates from the Horizon Dashboard come second, barred by ADR-0006 #4.

## 2. Raw CORDIS

| # | Offer | List | Gain | Risk and cost |
|---|---|---|---|---|
| 1 | Start from an open call and reach prior funded work | Still does not do | Highest | Low: built, needs the seed |
| 2 | Organisations as a first-class view (who wins, who to partner with) | Still does not do | High | Low: B2 and the org dossier are built |
| 3 | Link out from each funded project to its CORDIS deliverables and results pages | Offers | Medium | Very low: a URL per project, no ingest |
| 4 | Download of evidence results (projects, organisations) as CSV | Offers | Medium | Very low |

**Ignoring risk and cost:** the collaboration network (who wins with whom) on the organisation
view. It is the strongest partner-finding read, but a heavy graph over about 101k projects, and
it risks reading as an impact claim.

## 3. Homegrown apparatus (Excel, NCP digests, forwarded emails)

| # | Offer | List | Gain | Risk and cost |
|---|---|---|---|---|
| 1 | A query surface: "what is fundable in field X now" | Still does not do | Highest: the Tuesday question | Low: field explorer, Find-calls and assistant are built; the field relevance calibration is still unverified |
| 2 | A ready-made spreadsheet of calls, with evidence columns | Gives | High: meets the incumbent in its own format | Low: extends the same CSV helper |
| 3 | Call alerts, not news alerts: "new or closing in my fields since your last visit" | Still does not do | High | Low to medium: in-app only, a last-visit marker in the browser is enough |
| 4 | A shortlist that keeps call and evidence together | Still does not do | Medium to high | Low: shortlist and call compare exist, though browser-only |

**Ignoring risk and cost:** total flexibility — custom columns, notes, PI assignment and status
on the shortlist. It would replace the spreadsheet outright, but it is pipeline management, out
by ADR-0002 #3.

## 4. Generic grant-alert databases

| # | Offer | List | Gain | Risk and cost |
|---|---|---|---|---|
| 1 | Subject-area track record with organisations and awarded euros on the opportunity | Still do not do | Highest | Low: built, needs the seed |
| 2 | Share a shortlist or saved view by link (the in-scope slice of office distribution) | Offer | High: advisor to PI is the core relationship | Low to medium: state in the URL, no accounts |
| 3 | "Similar opportunities" on a call | Offer | Medium | Very low: related calls (B3) is built and staged |
| 4 | Filters on stated applicant criteria (action type, budget, TRL) | Offer | Medium to high | Medium: TRL data is thin outside CL3 and CL4; must filter on stated criteria, never rule on eligibility (ADR-0002 #4) |

**Ignoring risk and cost:** AI recommendation from a researcher profile. It attacks the
relevance pain head-on, but needs accounts and profiles, and publication-based matching is out
by ADR-0002 #2.

## What the ranking rests on

- **Baseline not audited:** the note took our current features from docs and filenames. The only
  repo check made here confirmed that topic and call ids exist in the CORDIS pipeline; whether
  "what changed" is absent from the monitoring home was not checked.
- **Competitor claims:** everything about the generic databases is vendor-claimed, and the live
  F&T portal screens were not seen.
