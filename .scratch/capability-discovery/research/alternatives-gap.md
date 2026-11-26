# Alternatives gap: what the four named alternatives offer that we do not, and what they still do not do

Checked: 2026-11-26. These products change; re-check before relying on any single line.

Evidence labels used throughout:

- **[F]** the first-party page or document was fetched and read directly.
- **[S]** the first-party page could not be fetched (JavaScript-rendered or HTTP 403); the claim rests on a search-engine summary of that first-party URL. Treat as weaker.
- **vendor-claimed, not observed**: marketing or documentation says so; the feature sits behind a login or paywall and was not seen working.
- **not documented**: the feature is absent from the documented feature list I read. This is absence of evidence, not proof of absence.

Scope tags: "out of scope by ADR-0002 #n" marks a competitor feature that our "What it is NOT" list rules out. "Barred by ADR-0006 #n" marks one the honesty contract rules out.

## Summary

1. The official sources already hold both halves. The Funding & Tenders (F&T) portal has calls, a projects-and-results search, partner search and the Horizon Dashboard; CORDIS has the awards. What they do not document is the two halves shown together on a call, or any navigation by work-programme structure. Our join and our structure remain the difference. Data exclusivity is not.
2. The biggest practical lead the alternatives have is **account-backed monitoring**: saved searches, subscriptions and notifications delivered by email on a chosen frequency. The F&T portal, CORDIS and every generic database document this. We keep shortlists and saved views in the browser only.
3. The Horizon Dashboard publishes **evaluated proposals including success rates**. Our docs say CORDIS has awards, not applications, which is true of CORDIS, but the Commission does publish proposal-side figures elsewhere. We deliberately do not show them (ADR-0006 #4); our copy should not imply nobody does.
4. For **closed** calls, exact call-to-project linkage exists in the official sources (CORDIS filters by call ID and topic ID; the portal's projects search filters by call and topic). We show subject-area adjacency by design (ADR-0001).
5. The generic databases win on breadth (tens of thousands of opportunities, thousands of funders, millions of awarded grants), on AI recommendation from a researcher profile, and on tools for a research office to distribute opportunities to staff. None documents Horizon work-programme structure. Research Professional documents a "previous winners" link on an opportunity, which is the closest thing found to our per-call evidence.
6. The homegrown bundle (NCP services, newsletters, Excel) gives something no product does: a named human who advises and pre-checks a proposal, and curated digests in the national language. It has no query surface, no evidence and no persistence beyond the advisor's own spreadsheet.

## What we offer today (baseline)

From the docs, plus a light look at filenames under `frontend/src/components/GraphPage/`. Not a code audit.

| Capability | Reference |
|---|---|
| Drill-down Pillar → Programme → Destination → Call, search, call detail | `CLAUDE.md` §Product "Core features & buckets"; `NestedGraphController.js` |
| Find-calls panel with facets | `GraphPage/FindCalls/` |
| Funded track record on a call or area: funded projects + awarded euros (A2), organisations as diagnostic and directory (B2) | `docs/plans/CONTEXT.md` (Evidence, Organisation); `GraphPage/CordisEvidence/` |
| Research-field (EuroSciVoc) explorer as the field-first way in (B5) | `GraphPage/CordisFields/` |
| Monitoring home: open-calls table, deadline runway, calls over time, offer/funded strip | `GraphPage/Dashboard/` |
| Compare, including call-level compare with evidence | `GraphPage/CompareDrawer/` |
| Timeline filter | `GraphPage/TimelineScrubber/` |
| Grounded assistant that cites and acts on the data | ADR-0005; `components/ChatBot/` |
| Organisation dossier, organisation shortlist, bookmarked calls, saved views | `OrgDossier.jsx`, `GraphPage/utils/orgShortlist.js`, `BookmarkedCalls.js`, `Dashboard/SavedViews.jsx` |
| CSV export helper | `GraphPage/utils/exportCsv.js` |
| Second wave, built and staged: funding trend, related calls, country overlay, hop-on | `CLAUDE.md` "Launch surface"; `CountryActivity/`, `HopOn/` |

Limits that matter for this comparison:

- Shortlists, bookmarks and saved views are stored in browser `localStorage` (seen in `orgShortlist.js`, `BookmarkedCalls.js`). No user accounts, no cross-device persistence, no notification delivery were found in the docs or filenames.
- Evidence is subject-area adjacency, never "the projects this call funded" (ADR-0001, `docs/plans/CONTEXT.md`).
- Awards only; no funded-rate or odds (ADR-0006 #4). EU-funded only (ADR-0006 #6).
- CORDIS data is an ingested snapshot, not live (ADR-0003, ADR-0006 #7).
- The evidence half is gated on ingest reaching production (`CLAUDE.md` "Current phase").

Note: the task and `CLAUDE.md` refer to `CONTEXT.md` at the repo root. The file is at `docs/plans/CONTEXT.md`.

## 1. The official EU Funding & Tenders portal

### Offers that we do not

- **Account-backed saved searches with notifications.** Saved searches exist for calls for proposals, calls for tenders, organisations, projects & results, FAQs and person profiles, and can have notifications switched on. [F] https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/127205385/Content+centre
- **Subscriptions to individual items.** Subscribing to a call for proposals, organisation or project sends a notification when that item changes. Emails go to the EU Login address; frequency for normal-priority notifications is asap, daily or weekly. [F] same page. Email delivery is out of scope by ADR-0002 #3 ("no external email/deadline reminders"); an in-app "what changed" is in scope.
- **RSS feed of funding opportunities.** [F] https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/OM/pages/1867921/Search+funding+opportunities+%E2%80%94+Find+a+call
- **Authoritative, live topic pages.** Call conditions, legal framework and key documents, standard application form, deadline, call and topic updates, and the link into the submission system. [F] same page. Submission is out of scope by ADR-0002 #1; we link out.
- **All programmes, not only Horizon Europe**, plus calls for tenders, prizes, cascade calls issued by funded projects, and calls for expression of interest. [S] https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/8912926/Find+a+call and portal search pages.
- **Partner search as a live marketplace.** Search organisations and persons by programme, topic, country, city, organisation type and by whether they have published announcements. Organisation profiles show project and announcement counts, programmes and roles, main collaboration partners, a projects list and a contact button. Topic pages carry a "Partner search announcements" section where organisations post requests or offers (500 characters) and can be contacted through a form. [F] https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/8912929/Find+partners
- **Projects & results search across programmes**, with filters reported as programming period, programme, call, topic, type of action, country and project status. [S] https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/projects-results . This gives exact call-to-project linkage for closed calls.
- **Horizon Dashboard: proposal-side statistics.** Evaluated proposals including success rates, funded projects and participants by country, region, research domain and organisation type; organisation profile with projects, EU funding received, collaborations and departments. Landing page [S] https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/horizon-dashboard ; statistics scope [F] https://research-and-innovation.ec.europa.eu/statistics/framework-programme-facts-and-figures_en ; organisation profile [F] https://ec.europa.eu/newsroom/rtd/items/714261/en and https://ec.europa.eu/newsroom/rtd/items/686105 (2020 and 2021 items, describing FP7/H2020). Success rates are barred for us by ADR-0006 #4.
- **Country profiles** for Horizon Europe, Horizon 2020 and FP7. [F] https://research-and-innovation.ec.europa.eu/statistics/framework-programme-facts-and-figures_en
- **Mobile app "EU funding & me".** Listing describes browsing funding opportunities, exploring EU-funded projects on a map, personalised alerts, notifications and news. Published by the Publications Office of the EU; first version September 2025. [F] https://apps.apple.com/app/id6733238007
- **Applicant-side notifications** (proposal reminders, reporting, amendments). [F] https://webgate.ec.europa.eu/funding-tenders-opportunities/display/IT/Overview+of+notifications . Out of scope by ADR-0002 #1 and #3.

### Still does not do

- **Funded track record on the topic page: not documented.** The documented topic-page contents are conditions, documents, forms, deadline, updates, partner announcements and submission. No funded-projects or awarded-euros section is listed. [F] Online Manual and Find partners pages above. Calls, projects & results and the Dashboard are separate areas of the portal.
- **Navigation by work-programme structure: not documented.** Search is a text box plus a filter panel; only one programme can be selected per search; results are topic cards sorted by opening date, title, ID or deadline. No Pillar → Destination hierarchy is described. [F] https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/8912926/Find+a+call
- **Research-field (EuroSciVoc) filter on calls: not documented.** The call search matches titles, identifiers, descriptions, keywords and tags, plus a quick search by EU priorities. [F] Online Manual page above.
- **Side-by-side comparison of calls: not documented** in any page read.
- **AI or natural-language assistant for finding calls: not documented.** A targeted search of Commission pages found none, and the two "find a call" manuals describe text and keyword matching only. Unverified against the live interface.
- **Export of call search results (CSV/Excel): not documented** in the Find a call how-to. [F]
- **Public, documented API for calls: none found.** No first-party API reference for the calls search turned up. ADR-0008 relies on the F&T API for call state, so an endpoint exists; its official documentation and terms are unverified.
- **Partner search caps results at 10,000** and relies on self-registered names, which may be in English or the local language. [F] Find partners page.

## 2. Raw CORDIS

### Offers that we do not

- **Live, full-text search over the whole repository** with Boolean operators, an editable query, and filters reported as field of science (EuroSciVoc), dates, total cost, EU contribution, call ID, topic ID, organisation name, country, region, programme and collection. Services [F] https://cordis.europa.eu/about/services ; filter list [S] https://cordis.europa.eu/about/search . Call ID and topic ID filters give exact call-to-project linkage for closed calls.
- **Saved searches with weekly email, and email subscriptions by domain of interest** (login required). [F] https://cordis.europa.eu/about/services . Email delivery out of scope by ADR-0002 #3.
- **RSS feeds** for new or modified content. [F] same page.
- **Download of search results** in XML, CSV or JSON, and a Data Extraction Tool for registered users. [F] same page.
- **REST API for automated extractions**, free, API key, OpenAPI docs, unspecified usage limits. [F] https://cordis.europa.eu/about/dataextractions-api
- **SPARQL endpoint over the EURIO knowledge graph**, with federated-query guidance. [F] https://cordis.europa.eu/datalab
- **Bulk datasets** per framework programme on data.europa.eu, produced monthly. [F] https://cordis.europa.eu/about/services ; cadence [S] https://data.europa.eu/data/datasets/cordis-eu-research-projects-under-horizon-europe-2021-2027
- **Visualisations**: Collaboration Network and Project Map. [F] https://cordis.europa.eu/datalab
- **Embeddable widgets** built from CORDIS data (login required). [F] same page.
- **Depth per project that we do not ingest**: report summaries, public deliverables, Results in Brief written by science writers, daily news, thematic Results Packs and Projects Info Packs. [F] https://cordis.europa.eu/about/content
- **Project publications.** [F] same page. Out of scope by ADR-0002 #2.
- **Coverage back to FP1.** [F] same page. Our trend surface covers FP7 → H2020 → Horizon Europe per `CLAUDE.md`.
- **Currency.** CORDIS is the live source; ours is a snapshot of it (ADR-0003).

### Still does not do

- **No open calls.** "Call" appears only as a field on a project. The projects page links out to the F&T portal for funding opportunities. [F] https://cordis.europa.eu/about/content and https://cordis.europa.eu/projects
- **Organisations are not a content type.** They appear inside project data; no standalone organisation page type is listed. [F] https://cordis.europa.eu/about/content . The Commission's organisation profile lives in the Horizon Dashboard, a different tool.
- **No proposal-side data.** The documented content types are all about funded projects. [F] same page.
- **AI or assistant search: not documented.** The Datalab and projects pages list none; a footer link mentions semi-automatic project classification only. [F]
- **Subject-area link from a forthcoming or open call to prior funded work: not documented.** The tools filter funded projects; they do not start from an open call.
- **Bulk datasets can lag the live site** because of the monthly cycle. [S] data.europa.eu entry above.

## 3. The advisor's homegrown apparatus (Excel watchlist + NCP and newsletter digests + forwarded emails)

There is no product page. This describes the first-party components an advisor assembles.

### What the bundle gives that we do not

- **A human adviser.** National Contact Points offer advice on whether a programme fits, legal and financial rules, and proofreading of a draft proposal. [F] https://english.rvo.nl/subsidies-financing/horizon-europe ; [F] https://www.ffg.at/en/europe/heu/legal-financial ; [F] https://www.horizoneurope.ukri.org/ . Proposal checking is out of scope by ADR-0002 #1. Advice on fit shades into ADR-0002 #4; we show criteria and evidence and do not rule.
- **Curated digests pushed to the inbox**, often in the national language:
  - FFG (Austria): free newsletter every two weeks on funding opportunities, services, events and news; German only. [F] FFG page above.
  - RVO (Netherlands): interest form for news, events and changes to work programmes. [F] RVO page above.
  - Enterprise Ireland: roughly monthly Horizon Europe newsletter, latest listed November 2026. [F] https://horizoneurope.ie/newsletters
  - UKRI (UK): news updates and event invitations by email; the site now centralises what UKRO, UKRI and Innovate UK Business Connect offered. [F] https://www.horizoneurope.ukri.org/
  - NCP Flanders: "myOverview" personal dashboard with news in the user's domains and event announcements, for stakeholders located in Flanders only. [F] https://ncpflanders.be/
  - European Research Executive Agency: per-cluster and per-strand Horizon Europe newsletters. [F] https://rea.ec.europa.eu/subscribe-our-newsletters_en
  - DG Research and Innovation: news of the day, weekly digests, thematic newsletters, an RSS feed. [F] https://research-and-innovation.ec.europa.eu/news/stay-connected_en
- **A ready-made spreadsheet of calls.** NCP Flanders publishes an Excel overview of all Horizon Europe and Digital Europe call topics. [F] https://ncpflanders.be/ . This is the Excel watchlist's seed, supplied by an NCP.
- **Events, info days and brokerage** where partners are met in person. [F] RVO, UKRI and NCP Flanders pages; NCP Portal event listings [S] https://horizoneuropencpportal.eu/
- **NCP-run partner search tools and guides** per cluster, for example a Cluster 5 tool and a Cluster 2 service. [S] https://horizoneuropencpportal.eu/ncp-networks/cluster-5/greenet-partner-search-tool , https://horizoneuropencpportal.eu/ncp-networks/cluster-2/partner-search
- **Policy and programme context** before it reaches a call text: work-programme changes, association news, presidency events. [F] newsletter pages above.
- **Total flexibility.** The advisor's spreadsheet holds whatever columns the office needs, including internal notes, PI assignments and status. Pipeline, status and assignment are out of scope by ADR-0002 #3.

### What the bundle still does not do

- **No query surface.** Newsletters and feeds are push-only; nothing in the pages read lets an advisor ask "what is fundable in field X now". The documented offerings are newsletters, events, advice and static tools.
- **No funded-track-record evidence: not documented** in any NCP or Commission newsletter page read. The evidence stays in CORDIS and the Dashboard, to be looked up separately.
- **No general alert list on the central NCP Portal.** The portal's support page is reported to say it has no notification or mailing list for general users; subscription is per network page. [S] https://horizoneuropencpportal.eu/support (HTTP 403 on direct fetch). Unverified.
- **Fragmented and uneven.** Each service has its own form, cadence, language and eligibility (Flanders-only, German-only). [F] pages above.
- **News alerts are not call alerts.** The DG Research and Innovation alerts cover policy news, publications and events. [F] stay-connected page.
- **Nothing persists except by hand.** The join between a newsletter item, the call page and the track record is made by the advisor in the spreadsheet. This is an inference from the components; no first-party source states it.

## 4. Generic grant-alert databases

Products examined: Pivot-RP and Research Professional (Clarivate / Ex Libris), Funding Institutional (Elsevier), GrantForward. All sit behind institutional subscriptions, so everything below is **vendor-claimed, not observed** unless a public document shows it.

### Offer that we do not

- **Breadth across funders.** Pivot-RP: more than 34,000 active opportunities, 20,000+ funders monitored, 5 million+ previously awarded grants. [F] https://clarivate.com/academia-government/scientific-and-academic-research/research-funding-analytics/pivot-rp-funding/ . GrantForward: over 30,000 sponsors. [F] https://www.grantforward.com/ . Funding Institutional: a 2024 guide screenshot shows 38,922 opportunities. [F] https://supportcontent.elsevier.com/RightNow%20Next%20Gen/Funding%20Institutional/FI_QuickGuideSept2024.pdf
- **Saved searches with email alerts.** Research Professional: weekly email, sent on Sundays. [F] https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/030Funding/ . Pivot-RP: alerts for new matches. [F] https://knowledge.exlibrisgroup.com/Pivot/Product_Documentation/Pivot-RP_Overview . Funding Institutional: daily, weekly or monthly. [F] Elsevier guide. GrantForward: saved searches. [F] grantforward.com. Email delivery out of scope by ADR-0002 #3.
- **Tracking an opportunity with change and deadline alerts.** Pivot-RP [F] https://knowledge.exlibrisgroup.com/Pivot/Product_Documentation/Viewing_and_Managing_Funding_Opportunities ; Funding Institutional [F] Elsevier guide. Deadline reminders out of scope by ADR-0002 #3; in-app change notices in scope.
- **Calendar feeds.** Research Professional: iCal download and WebCal subscription for a saved search or bookmark folder (Networked subscribers). [F] RP funding page. Pivot-RP: subscribe to deadlines in a personal calendar. [F] Pivot page above. This is close to a reminder; read against ADR-0002 #3 before considering.
- **AI recommendation from a researcher profile.** Pivot-RP Funding Advisor, AI semantic search, AI-written titles and summaries. [F] Clarivate product page. GrantForward recommendation from research interests, publications and profile. [F] grantforward.com. Funding Institutional has a "Suggestions" menu item. [F] Elsevier guide. Profile matching built on publications leans on ADR-0002 #2.
- **Tools for an office to distribute opportunities.** Pivot-RP admins: curated lists, recurring newsletters, announcements, public groups, default filters, usage reports, a search widget for the institution's website. [F] Pivot-RP Overview. GrantForward admins: curated searches, funding newsletters, widgets, usage reports. [F] https://www.grantforward.com/support/administrator . Funding Institutional: share by email or link, assign tracked items to groups. [F] Elsevier guide. This serves our primary user, the advisor with a portfolio of PIs, directly.
- **Internal and limited-submission opportunities** managed by the institution. [F] Pivot-RP Overview; Elsevier guide; GrantForward admin page. Close to pipeline management; out of scope by ADR-0002 #3.
- **Awarded-grants search.** Pivot-RP [S] https://knowledge.exlibrisgroup.com/Pivot/Product_Documentation/Awarded_Grants ; Funding Institutional searches opportunities, awarded grants and funders [F] Elsevier guide; GrantForward award search [F] grantforward.com; Research Professional Awards, which needs a Funding Insight subscription [S] https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/060Awards
- **A link from an open opportunity to its previous winners.** Research Professional documents this where past winners are known. [S] same Awards page. This is the nearest thing found to our per-call evidence, and it is exact rather than thematic.
- **Opportunity-page aids.** A Funding Institutional screenshot shows "Similar Opportunities" and "Should I apply?" tabs on an opportunity. [F] Elsevier guide, page 8. Their contents are unverified. A "should I apply" judgement would be out of scope by ADR-0002 #4.
- **Filters by applicant eligibility**: country of applicant institution, nationality, applicant type, career stage, award amount. [F] https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/050Advanced_Opportunities_Search_Criteria . We show criteria; ruling on eligibility is out of scope by ADR-0002 #4, filtering on stated criteria is not.
- **Research policy news with daily topic emails**, including a Horizon Europe topic. [F] https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/040News
- **Collaborator discovery from scholarly profiles.** [F] Clarivate product page; Pivot page above. Publication-based; out of scope by ADR-0002 #2.
- **Hand-offs into proposal systems** (Cayuse from Pivot-RP, "Send to Pure" in Funding Institutional). [F] Pivot-RP Overview; Elsevier guide. Out of scope by ADR-0002 #1.
- **Exports and downloads** of opportunities in several formats. [F] RP funding page; Pivot page above.

### Still do not do

- **Horizon work-programme structure: not documented.** None of the product pages or help pages read mentions Pillars, Clusters, Destinations, or any hierarchy within a funder's programme. Search is keyword, funder, discipline and eligibility filters. [F] pages above.
- **EU or Horizon Europe coverage is not stated on the product pages.** Pivot-RP's page speaks of "global" funders; GrantForward's inventory page shows US states and an "International" sponsor type; Research Professional's awards list is reported to include the European Research Council. [F]/[S] pages above. That they carry Horizon Europe calls is likely but unverified from first-party pages.
- **CORDIS as an awards source: not documented** for any of the four.
- **Subject-area track record shown on the opportunity, with organisations and awarded euros: not documented.** Research Professional's previous-winners link is the partial exception noted above.
- **Organisation view of who wins in an area, read as a partner directory: not documented.** Collaborator features are built on researcher profiles and publications.
- **Research Professional documents no AI recommendation**; its alert is a fixed weekly email. [F] RP funding page.
- **GrantForward's stated scope is US-centred**: "federal grants, foundation grants, and limited submission opportunities". [F] GrantForward admin page.
- **Not open.** All require an institutional subscription; Pivot-RP allows searching without an account only from a subscribing institution's network. [F] Pivot-RP Overview.

## Cross-alternative gap matrix

Y = documented. P = partial. N = not documented in the sources read. "?" = could not verify. Scope column: whether the capability is open to us.

| Capability | F&T portal | CORDIS | Homegrown bundle | Generic DBs | Us today | Scope for us |
|---|---|---|---|---|---|---|
| Open calls, authoritative and live | Y | N | P (digests) | Y (curated copy) | Y (ingested) | in scope |
| Navigation by work-programme structure | N | N | N | N | Y | core |
| Research-field (EuroSciVoc) route into open calls | N | N (projects only) | N | N | Y (B5) | core |
| Funded track record shown on an open call | N | N | N | P (RP previous winners) | Y (subject-area) | core |
| Exact call/topic → funded projects (closed calls) | Y [S] | Y [S] | N | P | N (adjacency by design) | in scope, see ADR-0001 |
| Organisations that win in an area, as a directory | P (profiles, not per area) | P (inside projects) | N | N | Y (B2) | core |
| Live partner announcements per topic, with contact | Y | N | P (NCP tools, events) | N | N | in scope as link-out; hosting announcements is a new product |
| Proposal counts and success rates | Y (Dashboard) | N | N | N | N | barred by ADR-0006 #4 |
| Saved searches tied to an account | Y | Y | N | Y | N (browser only) | in scope |
| "What changed" on a watched call | Y | P (content updates) | P (newsletters) | Y | P (monitoring home; no per-item change feed found) | in scope |
| Email alerts and deadline reminders | Y | Y | Y | Y | N | out of scope by ADR-0002 #3 |
| RSS or calendar feed | Y (RSS) | Y (RSS) | Y (RSS) | Y (iCal/WebCal) | N | RSS in scope; calendar reminders read against ADR-0002 #3 |
| Export of results | N (calls) | Y | Y (Excel from NCP) | Y | P (CSV helper exists) | in scope |
| Public API / bulk data / SPARQL | ? | Y | N | N | N | in scope, not a user need stated in docs |
| Call-level side-by-side compare with evidence | N | N | P (by hand in Excel) | N | Y | core |
| Grounded assistant over calls and evidence | N | N | Y (a human NCP) | P (AI recommendation, semantic search) | Y | in scope (ADR-0005) |
| Profile-based recommendation | N | N | N | Y | N | publication-based matching out of scope by ADR-0002 #2 |
| Distribution to colleagues (share, groups, newsletters) | N | N | Y (forwarded email) | Y | N | sharing a view in scope; assignment workflow out of scope by ADR-0002 #3 |
| Funders beyond the EU | N | N | P | Y | N | not our category |
| Project deliverables, reports, results articles | P (results platform) | Y | N | N | N | in scope as link-out |
| Publications and scholarly profiles | P | Y | N | Y | N | out of scope by ADR-0002 #2 |
| Proposal submission, status, pipeline | Y | N | P (Excel) | P (hand-offs, internal competitions) | N | out of scope by ADR-0002 #1 and #3 |
| Human advice and proposal pre-check | N | N | Y | N | N | out of scope by ADR-0002 #1 and #4 |
| Mobile app | Y | N | N | N | N | in scope, not prioritised |

## Could not verify

- **Live F&T portal screens.** The portal is JavaScript-rendered and returned only its title to direct fetches; a browser session was not available. The call-search filter panel, the Horizon Dashboard landing text, the projects-and-results filters and the mobile-app news item are [S] only. The public eProcurement wiki (`wikis.ec.europa.eu`) redirected to an error page.
- **Whether the F&T topic page links to funded projects or to Dashboard figures for that topic.** Not in the documented section list; not seen live.
- **Whether the Horizon Dashboard lets a user filter success rates down to a single topic or destination**, and its current Horizon Europe views. The only guide fetched is dated 2018 and covers Horizon 2020; the newsroom items are from 2020 and 2021.
- **Any AI or assistant feature on the F&T portal or CORDIS.** None documented in the pages read; not confirmed absent on the live sites.
- **An official, documented public API for F&T calls**, and its terms of use.
- **Horizon Europe NCP Portal.** Every direct fetch returned HTTP 403. Its newsletter, calendar, tools and the "no general mailing list" statement are [S] only.
- **KoWi and the former UKRO subscriber services.** No first-party page was retrieved for KoWi. The UKRO address now redirects to the UKRI Horizon Europe site, which does not mention a subscriber-only portal.
- **Elsevier Funding Institutional headline numbers and awarded-grant features.** The product URLs resolved to a generic Elsevier research-solutions page with no product detail. Feature claims here come from the September 2024 quick start guide; counts of awarded grants and funders are unverified.
- **Contents of Funding Institutional's "Similar Opportunities" and "Should I apply?" tabs.** Seen only as tab labels in a screenshot.
- **Research Professional Awards and Pivot-RP Awarded Grants pages.** [S] only. Pivot-RP's awarded-grants count differs between sources (3 million in documentation, 5 million+ on the product page).
- **Whether any generic database carries Horizon Europe topics at topic level, and how current they are.** Not stated on any first-party page read.
- **EU-specific grant-alert products.** None with first-party documentation was confirmed as used by European research offices. Names that surfaced in search (euagenda.eu funding calls, Call4Europe) were not examined.
- **Our own baseline** was taken from docs and filenames, not from running the app. In particular, whether the monitoring home shows per-item "what changed" and which non-Horizon programmes appear in the UI were not checked.

## Sources

All accessed 2026-11-26.

EU Funding & Tenders portal and Commission

- Online Manual, Search funding opportunities: https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/OM/pages/1867921/Search+funding+opportunities+%E2%80%94+Find+a+call
- IT How To, Find a call: https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/8912926/Find+a+call
- IT How To, Content centre: https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/127205385/Content+centre
- IT How To, Find partners: https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/8912929/Find+partners
- IT How To, Funding and Tenders Portal: https://webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/8912922/Funding+and+Tenders+Portal
- IT How To, Overview of notifications: https://webgate.ec.europa.eu/funding-tenders-opportunities/display/IT/Overview+of+notifications
- Horizon Dashboard landing page [S]: https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/horizon-dashboard
- Projects & results [S]: https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/projects-results
- Quick Guide to Horizon Dashboard (2018): https://ec.europa.eu/info/funding-tenders/opportunities/docs/manuals/horizon_dashboard_quick_guide.pdf
- Novelties in the Horizon Dashboard (2020): https://ec.europa.eu/newsroom/rtd/items/686105
- Organisation profiles enhanced (2021): https://ec.europa.eu/newsroom/rtd/items/714261/en
- Framework programme facts and figures: https://research-and-innovation.ec.europa.eu/statistics/framework-programme-facts-and-figures_en
- "EU funding & me" App Store listing: https://apps.apple.com/app/id6733238007
- DG Research and Innovation, Stay connected: https://research-and-innovation.ec.europa.eu/news/stay-connected_en
- REA, Subscribe to our newsletters: https://rea.ec.europa.eu/subscribe-our-newsletters_en

CORDIS

- Services: https://cordis.europa.eu/about/services
- Datalab: https://cordis.europa.eu/datalab
- Data Extraction Tool REST API: https://cordis.europa.eu/about/dataextractions-api
- Content: https://cordis.europa.eu/about/content
- Projects & results: https://cordis.europa.eu/projects
- Search help [S]: https://cordis.europa.eu/about/search
- Horizon Europe projects dataset [S]: https://data.europa.eu/data/datasets/cordis-eu-research-projects-under-horizon-europe-2021-2027

NCP network and national services

- Horizon Europe NCP Portal [S, 403 on fetch]: https://horizoneuropencpportal.eu/ and https://horizoneuropencpportal.eu/support
- NCP Portal partner-search pages [S]: https://horizoneuropencpportal.eu/ncp-networks/cluster-5/greenet-partner-search-tool , https://horizoneuropencpportal.eu/ncp-networks/cluster-2/partner-search
- UKRI Horizon Europe: https://www.horizoneurope.ukri.org/
- NCP Flanders: https://ncpflanders.be/
- FFG: https://www.ffg.at/en/europe/heu/legal-financial
- RVO: https://english.rvo.nl/subsidies-financing/horizon-europe
- Enterprise Ireland newsletters: https://horizoneurope.ie/newsletters

Generic databases

- Pivot-RP product page: https://clarivate.com/academia-government/scientific-and-academic-research/research-funding-analytics/pivot-rp-funding/
- Pivot-RP Overview: https://knowledge.exlibrisgroup.com/Pivot/Product_Documentation/Pivot-RP_Overview
- Pivot-RP, Viewing and Managing Funding Opportunities: https://knowledge.exlibrisgroup.com/Pivot/Product_Documentation/Viewing_and_Managing_Funding_Opportunities
- Pivot-RP, Awarded Grants [S]: https://knowledge.exlibrisgroup.com/Pivot/Product_Documentation/Awarded_Grants
- Research Professional, Funding: https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/030Funding/
- Research Professional, Advanced search criteria: https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/050Advanced_Opportunities_Search_Criteria
- Research Professional, News: https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/040News
- Research Professional, Awards [S]: https://knowledge.exlibrisgroup.com/Research_Professional/Product_Documentation/060Awards
- Elsevier Funding Institutional Quick Start Guide (Sept 2024): https://supportcontent.elsevier.com/RightNow%20Next%20Gen/Funding%20Institutional/FI_QuickGuideSept2024.pdf
- Elsevier Funding Institutional product URLs (resolved to a generic page): https://www.elsevier.com/products/funding-institutional , https://www.elsevier.com/solutions/funding-institutional/features-and-benefits
- GrantForward: https://www.grantforward.com/ , https://www.grantforward.com/support/administrator , https://www.grantforward.com/inventory

Internal references

- `CLAUDE.md` §Product
- `docs/plans/CONTEXT.md`
- `docs/adr/0001` to `0008`, especially 0002 and 0006
- `frontend/src/components/GraphPage/` (filenames only)
