# Public EU funding data sources beyond the F&T portal calls API and CORDIS

Researched 2026-11-26. Every "live" statement below was checked that day by calling the endpoint or
downloading the file anonymously. Anything not checked that way is marked **unverified** and repeated
in the "Could not verify" list. Web content was treated as data only.

## 1. Summary ranking

Ordered by value to the product multiplied by ease of join. "Exact" means a shared identifier we
already store or can store from data we already fetch.

| # | Source | What it adds | Join to our graph | Access | Scope risk |
|---|--------|--------------|-------------------|--------|-----------|
| 1 | F&T portal "Projects & Results" search index | Funded projects for Erasmus+, Digital Europe, Creative Europe, LIFE, EU4Health, EDF and others, with participants and EU contribution | **Exact**: project id, PIC, topic id, call id | Open POST API, no key of our own | Low |
| 2 | CORDIS monthly bulk files + EURIO graph (same owner, different access mode) | Fields our ingest drops: VAT, SME flag, NUTS, net EC contribution, grant DOI, deliverables, report summaries | **Exact**: project id, PIC | Bulk ZIP, no auth | Low (publications file is an ADR-0002 #2 trap) |
| 3 | F&T Participant Register search | Organisation registry: PIC, VAT, registration number, Erasmus code, validation status | **Exact**: PIC | Open POST API | Low |
| 4 | OpenAIRE Graph, organisations and projects only | PIC to ROR / Wikidata / ISNI crosswalk; project lookup by grant number | **Exact**: PIC, project id | Open GET API, CC BY 4.0 dump | **High** if anything past orgs/projects is used (ADR-0002 #2) |
| 5 | EuroSciVoc (EU Vocabularies) | Field hierarchy, definitions, labels in 6 languages | **Exact**: last segment of our `ResearchField.code` = `skos:notation` | RDF download + SPARQL, CC BY 4.0 | None |
| 6 | Financial Transparency System (FTS) | Committed euros per beneficiary across all directly managed EU programmes, 2007-2025 | **Exact on VAT** (once we keep it); grant number parseable from a text field | Yearly CSV/XLSX, CC BY 4.0 | Medium (commitments are not awards-per-project; label carefully) |
| 7 | ROR | Stable org identity, hierarchy, aliases | No PIC in ROR. Exact via the OpenAIRE or Wikidata bridge, otherwise fuzzy | Open API + monthly dump, CC0 | None |
| 8 | Kohesio (cohesion policy projects) | 2.28 M regional-fund projects, 825 k beneficiaries | **Fuzzy** (name + country); partial bridge via Wikidata QIDs | Open REST API, Socrata dataset CC0 | Medium (programme sprawl; not research funding) |
| 9 | keep.eu (Interreg) | Interreg projects and partners since 2000 | **Fuzzy** | API key on request, Excel/CSV export | Medium (same as Kohesio) |
| 10 | Erasmus+ project lists | Decentralised Erasmus+ projects not in source 1 | Unverified (columns not confirmed) | Excel/CSV download | Low |
| 11 | Horizon Dashboard | Proposals, success rates, funded projects by topic | Exact in principle (topic id) | Qlik UI with manual Excel export, no API found | **High**: success rates breach ADR-0006 #4 |
| 12 | ERC dashboard | ERC funded projects and evaluated proposals | Redundant with CORDIS for funded projects | Manual Excel export | **High** for the proposals view (ADR-0006 #4) |
| 13 | TED (tenders) | Procurement notices | **Absent** to calls and projects; fuzzy to orgs | Open API, bulk XML | Out of scope: tenders are not grants |
| 14 | ETER / RISIS OrgReg | Higher-education institution facts | Fuzzy or via ROR (unverified) | CSV on Zenodo CC BY 4.0; OrgReg needs registration | Low, but low value |
| 15 | GLEIF LEI, BRIS, national registers | Company identity | Fuzzy; BRIS has no bulk or API that we found | GLEIF open API; BRIS search UI only | Low value for a research-office user |

Short reading of the table:

- The biggest single win is **source 1**. It is the same search service the portal itself uses, it
  already carries the programmes this repo has builders for (`dep_builder.py`, `crea_builder.py`,
  `erasmus_builder.py`), and it joins on identifiers we already hold. It closes the "awarded" half for
  programmes CORDIS does not cover.
- **Source 2 is a prerequisite for sources 3, 6 and 7.** Our ingest discards `vatNumber`, `rcn`,
  NUTS and SME flags that CORDIS already delivers. Keeping them costs nothing and unlocks the VAT join.
- **Sources 3 + 4 together give organisation identity**: PIC resolves to VAT, registration number,
  ROR, Wikidata and ISNI without any name matching.
- Sources 11 and 12 look attractive and are the ones most likely to breach the honesty contract.

## 2. Our join keys

What our nodes actually carry, read from the code rather than assumed.

### `Call`

Written by `backend/routes/new_pipeline/base_cluster_builder.py` (`_resolve_call_id`, lines 181-190;
`_build_call_props`, lines 220-301; `MERGE (c:Call {id:$id})`, lines 343 and 385).

- `id`: first non-empty of `call_id`, `identifier`, `topic_id`, `topic_id_from_budget`, `unique_key`.
  In practice a **topic identifier** such as `HORIZON-CL5-2021-D2-01-11`.
- `identifier`, `topic_id`: topic identifier.
- `call_identifier`: the parent call, such as `HORIZON-CL5-2021-D2-01`.
- `callccm2Id`: the portal's internal numeric call id.
- `programme`, `destination`, `type_of_action`, `url`, `funding_link`.
- No organisation identifiers. No EuroSciVoc codes (only field *titles* copied into
  `related_topics`/`keywords` by `cordis_tagger.py`, lines 183-190).

### `CordisProject`

Written by `backend/routes/new_pipeline/cordis/cordis_builder.py` (lines 121-128, `MERGE` on line 172),
parsed by `cordis_parser.py` (lines 136-153). Model described in `CORDIS_PLANS/00-data-backbone.md` §3.

- `id`: the CORDIS project `id`, which is the **grant agreement number** (fixture
  `project-rcn-100000_en.json` has `id: 261352`, `rcn: 100000`; the parser takes `id` first).
- `masterCall`: call identifier. `topicCode`: topic identifier. `frameworkProgramme`: `HORIZON`,
  `H2020`, `FP7`.
- `acronym`, `title`, `status`, `startDate`, `endDate`, `ecContribution`, `totalCost`,
  `fundingScheme`, `objective`.
- **Not stored**: `rcn`, `subCall` (parsed, then dropped by the builder), grant DOI.
- Links to `Call`: `FUNDED_UNDER` where `masterCall`/`topicCode` equals `call.call_id`,
  `call.identifier` or `call.topic_id` (builder lines 194-201), and `HAS_FUNDED_PROJECT` by curated
  subject area (`cordis_tagger.py` line 171).

### `CordisOrganisation`

The label is `CordisOrganisation`, not `Organisation` (builder line 184).

- `id`: the CORDIS organisation `id`. In real records this is the **9-digit PIC** (fixture values
  `906446474`, `999990170`; the bulk file calls the same column `organisationID`).
- `name` (legal name), `shortName`, `country`, `city`, `orgType` (HES/PRC/REC/PUB/OTH).
- `country` is the CORDIS code, which is `UK` and `EL` rather than ISO `GB` and `GR` in the fixture.
  Any join that uses country must normalise this.
- **Not stored, though present in the CORDIS record we already download**: `vatNumber`
  (e.g. `GB287461957`), organisation `rcn`, street, postal code, URL, geolocation. The parser reads
  only the fields listed above (`cordis_parser.py` lines 103-113).
- `PARTICIPATED_IN` carries `role`, `ecContribution`, `order`.

### `ResearchField`

- `code`: the EuroSciVoc path as CORDIS prints it, e.g. `/23/49/345/1045/1625`. `title`: the label.

### Consequence

Available today for exact joins: **topic id, call id, grant agreement number, PIC, EuroSciVoc path**.
Available after a one-line parser change: **VAT number, NUTS code, SME flag, grant DOI**.
Not available: ROR, Wikidata QID, national registration number, LEI.

## 3. Sources

### 3.1 F&T portal "Projects & Results" search index

- **What**: the search index behind the portal's EU-funded-projects pages.
  Portal page: https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/projects-results
- **Access**: `POST https://api.tech.ec.europa.eu/search-api/prod/rest/search?apiKey=SEDIA_NONH2020_PROD&text=<q>&pageSize=<n>&pageNumber=<n>`.
  JSON response. No account or personal key; the `apiKey` value is the one the portal's own front end
  sends. Confirmed live: `text=***` returned `totalResults: 2133105`.
- **Fields confirmed in a live record**: `projectId`, `acronym`, `callIdentifier`,
  `topicAbbreviation`, `programAbbreviation` (e.g. `ERASMUS2027`), `programmePeriod`, `pics` (list),
  `participants` (JSON with `role`, `pic`, `legalName`, postal address), `euContributionAmount`,
  `overallBudget`, `startDate`, `endDate`, `ecSignatureDate`, `status`, `typeOfAction`, `nutsCode`,
  `implementingBody`, `objective`, `summaries`, `deliverables`, `publications`, `language`.
- **Coverage confirmed by query**: records with `programAbbreviation` of `HORIZON`, `H2020`,
  `ERASMUS2027`, `CREA2027`, `LIFE2027`, `EU4H`, `DIGITAL`, `EDF`, `PPPA2027`, `ERDFTA`, and
  `INNOVFUND` in a URL. The full programme list and the earliest year are unverified.
- **Caveat confirmed**: one project appears once per language. Project `101069359` returned 24
  records. Deduplicate on `projectId` or filter on `language`.
- **Licence**: Commission content defaults to CC BY 4.0 under Decision 2011/833/EU
  (https://commission.europa.eu/legal-notice_en). Terms specific to this API are **unverified**: the
  portal's API support page is a JavaScript app and returned no text to our fetch.
- **Cadence**: unverified. Live records showed ingest dates within the last two weeks
  (`es_SortDate: 2026-11-17`).
- **Join**: `projectId` = `CordisProject.id` (**exact**, confirmed: `101069359` is in both).
  `pics[]` = `CordisOrganisation.id` (**exact**). `topicAbbreviation` = `Call.topic_id` and
  `callIdentifier` = `Call.call_identifier` (**exact**).
- **Scope**: serves worth-it for the non-Horizon programmes, which currently have calls but no
  evidence. No ADR breach if euros are labelled as awarded EU contribution and the `publications`
  field is ignored (ADR-0002 #2).

### 3.2 CORDIS bulk files and the EURIO knowledge graph

Same data owner as our current source, different access mode. Listed because it changes what joins
are possible.

- **Access**: monthly ZIPs, no auth. Dataset page:
  https://data.europa.eu/data/datasets/cordis-eu-research-projects-under-horizon-europe-2021-2027
  (metadata read via `https://data.europa.eu/api/hub/search/datasets/<id>`). Files such as
  `https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip` (38 MB, `Last-Modified` 10 Nov 2026,
  downloaded and opened). Equivalent H2020 and FP7 datasets exist
  (https://data.europa.eu/data/datasets/cordish2020projects).
- **Columns confirmed by opening the CSVs**:
  - `organization.csv`: `projectID`, `organisationID`, `vatNumber`, `name`, `shortName`, `SME`,
    `activityType`, `street`, `postCode`, `city`, `country`, `nutsCode`, `geolocation`,
    `organizationURL`, `rcn`, `order`, `role`, `ecContribution`, `netEcContribution`, `totalCost`,
    `endOfParticipation`, `active`.
  - `project.csv`: `id`, `acronym`, `status`, `title`, dates, `totalCost`, `ecMaxContribution`,
    `topics`, `ecSignatureDate`, `frameworkProgramme`, `masterCall`, `subCall`, `fundingScheme`,
    `objective`, `rcn`, `grantDoi`, `keywords`, `legalBasis`.
  - `euroSciVoc.csv`: `euroSciVocCode`, `euroSciVocPath`, `euroSciVocTitle`, `projectID`.
  - `projectDeliverables.csv` (separate ZIP): `deliverableType`, `description`, `url`, `projectID`.
  - Also `topics.csv`, `legalBasis.csv`, `policyPriorities.csv`, `webLink.csv`.
- **Licence**: "European Commission reuse notice" on most distributions; CC BY 4.0 on the EURIO
  named graphs (https://data.europa.eu/data/datasets/named-graphs-from-eurio-knowledge-graph).
- **Cadence**: monthly per the dataset description. The EURIO dump is listed as annual.
- **EURIO SPARQL**: documented at https://cordis.europa.eu/about/sparql with `eurio:vatNumber` and
  `eurio:identifier` (grant agreement id). Our direct query to the endpoint got an HTTP 302, so the
  endpoint itself is **unverified**.
- **Join**: all **exact** (it is the same id space).
- **Scope**: worth-it. Adds results/outputs data (deliverables, report summaries) and the VAT, NUTS
  and SME fields. The publications file must not be ingested (ADR-0002 #2). Results counts must not
  be presented as impact (ADR-0006 #3).

### 3.3 F&T Participant Register search (PIC registry)

- **What**: the organisation search behind the portal's participant register.
- **Access**: `POST https://api.tech.ec.europa.eu/search-api/prod/rest/search?apiKey=SEDIA_PERSON&text=<q>`.
  Confirmed live: `text=***` returned `totalResults: 1360303`.
- **Fields confirmed in a live record**: `pic`, `name`, `vat`, `registrationNum`, `country` (portal
  code, not ISO), `city`, `organisationType`, `legalEntityStatus`, `validationStatus`,
  `deprecatedPics`, `erasmusCode`, `kohesioId` (present, empty in the sample), `noOfProjects`,
  `partnerSearchEnabled`, `lastModified`.
- **Licence / terms**: as 3.1; API-specific terms **unverified**. No bulk download found.
- **Cadence**: unverified; the sample record was modified 2026-05-20.
- **Join**: `pic` = `CordisOrganisation.id` (**exact**). `deprecatedPics` helps merge duplicate
  organisations.
- **Scope**: worth-it (partner directory, B2). The record is organisation-level, so no personal
  data concern. `validationStatus` and `legalEntityStatus` must be shown as registry facts, never as
  an eligibility ruling (ADR-0002 #4).

### 3.4 OpenAIRE Graph (organisations and projects only)

- **Access**: `GET https://api.openaire.eu/graph/v3/organizations?pid=<PIC>` and
  `GET https://api.openaire.eu/graph/v3/projects?code=<grant number>`. No auth for standard use;
  rate limits apply, numbers not published on the page
  (https://graph.openaire.eu/docs/apis/graph-api/). The documentation examples still show `/v1/`
  paths, which returned HTTP 405 on the day; `/v3/` answered. Offset paging stops at 10 000 results;
  cursor paging or the dump is needed beyond that.
- **Confirmed live**: `organizations?pid=999990170` returned one organisation with `pids` of scheme
  `PIC`, `ROR` (`https://ror.org/03x94j517`), `wikidata`, `ISNI`, `GRID`, `fundref`.
  `projects?code=101004730` returned the project with `callIdentifier`, `fundings`, `granted`.
- **Bulk**: full dump on Zenodo, DOI 10.5281/zenodo.3516917, tar of gzipped JSON lines, files up to
  10 GB each, licensed CC BY 4.0 (http://graph.openaire.eu/docs/downloads/full-graph/). Release
  cadence not stated on that page.
- **Coverage**: 3.9 M projects from many funders (`numFound: 3927154` on an unfiltered call).
- **Join**: `pids[PIC]` = `CordisOrganisation.id` (**exact**). `code` = `CordisProject.id`
  (**exact**, but filter on funder EC because codes are only unique per funder).
- **Scope**: worth-it, as an identity crosswalk only. **High ADR-0002 #2 risk**: the project record
  comes with citation counts, "influential results" and publication links. Take the organisation
  `pids` and nothing else. How complete the PIC coverage is across our organisations is unverified.

### 3.5 EuroSciVoc (EU Vocabularies)

- **Access**: RDF/XML and Turtle downloads
  (`http://publications.europa.eu/resource/distribution/euroscivoc/rdf/skos_ap_eu/EuroSciVoc-skos-ap-eu.rdf`),
  listed at https://op.europa.eu/en/web/eu-vocabularies/euroscivoc. SPARQL at
  `https://publications.europa.eu/webapi/rdf/sparql`, no auth, confirmed live.
- **Licence**: CC BY 4.0 per the data.europa.eu record
  (https://data.europa.eu/data/datasets/euroscivoc-the-european-science-vocabulary).
- **Cadence**: irregular versioned releases; the catalogue lists versions 1.3 to 1.6, last modified
  2024-10-02.
- **Coverage**: more than 1 000 categories, 6 languages (EN, FR, DE, IT, PL, ES).
- **Join**: **exact**. Confirmed by SPARQL: the concept labelled "electrochemistry" has
  `skos:notation "373"`, and CORDIS codes the same field as `/23/53/373`. The last path segment of
  `ResearchField.code` is the notation; the full path is the ancestor chain.
- **Scope**: relevance (B5 field explorer: proper hierarchy, definitions, translated labels). No ADR
  risk.

### 3.6 Financial Transparency System (FTS)

- **Access**: yearly files at
  `https://ec.europa.eu/budget/financial-transparency-system/download/<year>_FTS_dataset_en.csv`
  and `.xlsx`. No auth. Confirmed live for 2024 (CSV 107 MB) and 2025 (XLSX 15 MB). Help page:
  https://ec.europa.eu/budget/financial-transparency-system/help.html
- **Licence**: CC BY 4.0 on the annual datasets (https://data.europa.eu/data/datasets/fts).
- **Cadence**: the catalogue says each year is published in June of the following year and lists
  the dataset as quarterly. The 2024 and 2025 files carried `Last-Modified` dates in September and
  October 2026, so the files are revised after first publication.
- **Coverage**: 2007-2025. Direct management by the Commission and executive agencies, the European
  Development Fund, and indirect management from 2020. Not shared management (that is Kohesio).
  Procurement below EUR 15 000 is not published.
- **Columns confirmed from the 2024 CSV header**: `Year`, `Reference of the Legal Commitment (LC)`,
  `Name of beneficiary`, `Main registration number of beneficiary`, `VAT number of beneficiary`,
  `Coordinator`, `Address`, `City`, `Postal code`, `Beneficiary country`, `NUTS2`,
  `Beneficiary's contracted amount (EUR)`, commitment amounts, `Call ID`, `Project ID`,
  `Project Acronym`, `Subject of grant or contract`, `Programme name`, `Beneficiary type`,
  `Project start date`, `Project end date`, `Type of contract`, `Management type`.
- **What the rows look like (sampled 4 437 Horizon Europe rows from two slices of the 2024 file)**:
  `Call ID` and `Project ID` were "N/A" on every sampled Horizon row. The grant number sits at the
  start of `Subject of grant or contract`, e.g. `101168124 - PREPSHIELD - ...`. VAT was filled on
  about 91 % of sampled rows. Country is a name ("Italy"), not a code.
- **Join**: organisation by **VAT, exact**, but only after we store `vatNumber` (section 2). Project
  by **parsing the leading number from the subject text**: exact when present, pattern confirmed on
  a sample only. Name matching is the fallback and is fuzzy; FTS names carry suffixes such as
  `*IMTL`. No join to `Call`.
- **Scope**: worth-it, as an organisation-level "all EU direct funding, beyond research" view. Two
  honesty risks: FTS amounts are **commitments per year**, not project awards, so they must not be
  summed with CORDIS euros or labelled "awarded" without that qualifier (ADR-0006 #3 and #5); and
  the help page warns that for consortia sometimes only the invoicing party is shown.

### 3.7 ROR

- **Access**: `GET https://api.ror.org/v2/organizations?query=<q>` and `?affiliation=<string>` for
  matching. Confirmed live, no auth. Monthly dump on Zenodo, DOI 10.5281/zenodo.6347574, JSON and
  CSV (https://ror.readme.io/docs/data-dump).
- **Licence**: CC0 1.0.
- **Rate limits**: documented as 2 000 requests per 5 minutes with a client ID and 50 without, but
  the page states that registration is paused and no limit is currently enforced
  (https://ror.readme.io/docs/client-id).
- **Identifiers carried (seen live)**: `grid`, `wikidata`, `isni`, `fundref`. **No PIC and no VAT.**
- **Join**: **absent** directly. **Exact** through OpenAIRE (3.4) or Wikidata, which has both
  `P5785` "EU Participant Identification Code" and `P6782` "ROR ID" (properties confirmed; how many
  items carry both is unverified). Otherwise **fuzzy**: the affiliation matcher returned the right
  record at score 1.0 for a name + city + country string, alongside a second 1.0 candidate.
- **Scope**: worth-it (de-duplicating organisations, parent/child structure for universities). ROR
  is the identifier bibliometric tools use, so it is the door to ADR-0002 #2; use it for identity only.

### 3.8 Kohesio and the Cohesion Open Data Platform

- **Access**: REST API on the site, no auth, confirmed live:
  `https://kohesio.ec.europa.eu/api/projects?language=en&keywords=<q>`,
  `https://kohesio.ec.europa.eu/api/beneficiaries?language=en&name=<q>`,
  `https://kohesio.ec.europa.eu/api/queries/statistics`. Undocumented; paths were read from the
  site's own script. A Socrata copy of the 2014-2020 projects is at
  `https://cohesiondata.ec.europa.eu/resource/557j-pmg8.json` (confirmed live).
- **Licence**: the Socrata dataset is CC0 1.0. A licence statement on kohesio.ec.europa.eu itself is
  unverified.
- **Cadence**: unverified for the live site. The Socrata copy was last updated 2024-12-09.
- **Coverage**: 2 277 418 projects and 825 181 beneficiaries (statistics endpoint). ERDF, ESF and
  Cohesion Fund for 2014-2020 per the Socrata description; the site script also references
  2021-2027.
- **Fields**: project label, description, EU budget, total budget, fund, programme, NUTS3,
  intervention category, beneficiary name. Beneficiaries carry a `linkedopendata.eu` id and, for
  some, a Wikidata link.
- **Join**: **fuzzy** on beneficiary name + country. Partial exact bridge where the beneficiary has
  a Wikidata QID and that QID has a PIC or ROR. No project or call join. The SPARQL endpoint at
  `query.linkedopendata.eu` returned HTTP 403 to our request (unverified).
- **Scope**: worth-it only as context ("this organisation also wins regional funds"). It supports
  ADR-0006 #6 by showing non-Horizon EU activity, but it is not research funding, most beneficiaries
  are not research organisations, and a fuzzy join shown as fact would break ADR-0006 #1.

### 3.9 keep.eu (Interreg)

- **Access**: `https://keep.eu/api/open-data?key=<key>`. A key is issued case by case after
  registering and emailing the keep.eu team
  (https://keep.eu/faq/api-how-to-access-keep_eu-data-in-open-data-format/). Our unauthenticated
  call returned HTTP 401. The site also offers Excel/CSV export of search results (seen in search
  snippets, not confirmed on a page we fetched).
- **Licence**: custom terms. Free to copy and redistribute with credit, a link and a note of changes
  (https://keep.eu/terms-of-use/). No Creative Commons licence is named.
- **Cadence**: unverified (a search snippet says programme data refreshes every four months).
- **Coverage**: territorial cooperation programmes, all programming periods since 2000
  (https://keep.eu/about-keep/). Hierarchy: programmes, projects, partnerships.
- **Join**: **fuzzy** (partner name + country). Whether partner records carry any identifier is
  unverified; the field list is in a PDF we did not open.
- **Scope**: as Kohesio. Low priority.

### 3.10 Erasmus+ project lists

- **Access**: Excel or CSV lists of "all the projects funded by the European Commission under the
  Erasmus+ programme", up to 38 partners per project
  (https://erasmus-plus.ec.europa.eu/projects/projects-lists). The download is produced by a web
  form; we did not obtain a file.
- **Licence**: none stated on the page. Commission default would be CC BY 4.0 (unverified for this
  dataset).
- **Cadence**: "updated regularly".
- **Join**: unverified. Centrally managed Erasmus+ projects already appear in source 3.1 with PIC and
  call identifiers. Whether the lists carry PIC or OID for decentralised (national agency) projects
  is not confirmed.
- **Scope**: worth-it for the Erasmus+ branch only. No ADR risk.

### 3.11 Horizon Dashboard

- **Access**: Qlik dashboards on the portal
  (https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/horizon-dashboard).
  The quick guide describes a manual "Export data" to Excel
  (https://ec.europa.eu/info/funding-tenders/opportunities/docs/manuals/horizon_dashboard_quick_guide.pdf).
  No API or bulk file found. A search snippet says it refreshes monthly (unverified).
- **Content**: evaluated proposals including success rates, funded projects, participants, by
  country, region and organisation type.
- **Join**: exact on topic or call identifier in principle; unverified at export level.
- **Scope**: this is the only public source of application counts, which is exactly what ADR-0006 #4
  forbids us to show ("awards, never odds"). The funded-projects half duplicates CORDIS. Recommend
  no ingest. If the contract is ever revisited, this is the source.

### 3.12 ERC, EIC, EIT own data

- **ERC**: dashboard with a "Funded Projects" view and an "Evaluated Proposals" view, manual Excel
  export, no API mentioned, no licence statement on the page
  (https://erc.europa.eu/projects-statistics/erc-dashboard). Funded ERC projects are already in
  CORDIS with the same grant numbers (our fixture is an ERC Starting Grant). The proposals view has
  the same ADR-0006 #4 problem as 3.11.
- **EIC, EIT**: not checked. Unverified whether either publishes a machine-readable beneficiary
  list beyond what CORDIS and source 3.1 carry.
- **Scope**: nothing here that CORDIS plus 3.1 do not already give.

### 3.13 LIFE, Creative Europe, EU4Health, Digital Europe own platforms

- **LIFE public database**: search UI with an "Export Results" button
  (https://webgate.ec.europa.eu/life/publicWebsite/search). Format, fields and coverage unverified.
- **Creative Europe, EU4Health, Digital Europe**: 2021-2027 projects for all three are in source 3.1
  (confirmed by query: `CREA2027`, `EU4H`, `DIGITAL` records with PICs and call identifiers).
  Separate programme databases were not checked.
- **Join**: via 3.1, exact. Pre-2021 LIFE and Creative Europe projects would need the programme
  databases and probably name matching (unverified).

### 3.14 TED (tenders)

- **Access**: `POST https://api.ted.europa.eu/v3/notices/search` with a JSON body, anonymous,
  confirmed live. Bulk daily and monthly XML packages
  (https://ted.europa.eu/en/simap/developers-corner-for-reusers). Fair-use cap of 700 requests per
  minute per IP.
- **Licence**: notices "can be freely reused, for commercial or non-commercial purposes" under
  Decision 2011/833/EU (https://ted.europa.eu/en/legal-notice).
- **Join**: **absent** to `Call` and `CordisProject`. **Fuzzy** to organisations (buyer or winner
  name; a national organisation identifier field exists on eForms notices).
- **Scope**: neither pain. Tenders are procurement, not grants, and the audience is suppliers rather
  than research offices. Recommend no.

### 3.15 ETER and RISIS OrgReg

- **ETER**: full CSV dump on Zenodo under CC BY 4.0, dated 2024-03-26, with data to academic year
  2021/2022 (https://zenodo.org/records/10879501). Primary key is the ETER ID per year
  (https://www.eter-project.com/data/). Which other identifiers the file carries (ROR, Erasmus code,
  PIC) is unverified.
- **RISIS OrgReg**: access requires RISIS registration; coverage and crosswalks unverified
  (https://www.risis2.eu/registers-orgreg/).
- **Join**: fuzzy, or exact via ROR if ETER carries it (unverified).
- **Scope**: institution statistics (students, staff, budgets) invite "strength" rankings that lean
  toward adjudication (ADR-0002 #4). Low value for the decision the user is making.

### 3.16 GLEIF LEI, BRIS, national registers

- **GLEIF**: `GET https://api.gleif.org/api/v1/lei-records`, anonymous, confirmed live, 3.5 M
  records. Fields include legal name, addresses, `registeredAt` (registration authority) and
  `registeredAs` (national number). Licence unverified from the page we read
  (https://www.gleif.org/en/lei-data/gleif-api).
- **BRIS**: company search on the e-Justice portal covering the 27 EU states plus Iceland,
  Liechtenstein and Norway. The page describes a per-company search and basket, with no bulk
  download or API mentioned
  (https://e-justice.europa.eu/topics/registers-business-insolvency-land/business-registers-search-company-eu/general-information-find-company_en).
- **National registers**: not surveyed.
- **Join**: fuzzy on name; possibly exact on the national registration number that the Participant
  Register (3.3) exposes as `registrationNum` (unverified that formats match).
- **Scope**: matters for companies only. Universities and research organisations, our users' world,
  mostly have no LEI. Low priority.

### 3.17 Not found as open data

- **Innovation Radar**: public site at https://innovation-radar.ec.europa.eu; no bulk download or
  API found in search. Unverified.
- **Horizon Results Platform**: not checked.

## 4. Could not verify

- Terms of use and any official documentation for the `api.tech.ec.europa.eu/search-api` endpoints
  (3.1, 3.3). The endpoints answer anonymously, but we found no readable page that licenses third-party
  use. This is the main open question for the top-ranked source and should be settled before building.
- Full programme and year coverage of the Projects & Results index, and its refresh cadence.
- Whether `kohesioId` and `erasmusCode` in the Participant Register are populated in practice.
- The CORDIS EURIO SPARQL endpoint (HTTP 302 on our request) and the Kohesio SPARQL endpoint
  (HTTP 403).
- That the grant number leads the FTS "Subject" field for all Horizon rows and all years. Confirmed
  on a sample of the 2024 file only. FTS "Project ID" and "Call ID" may be filled for other
  programmes or years; not checked.
- Share of our organisations whose PIC resolves in OpenAIRE, and share of Wikidata items carrying
  both PIC and ROR.
- OpenAIRE licence page (HTTP 404); the CC BY 4.0 statement comes from the dump page. OpenAIRE rate
  limit numbers and dump release cadence.
- Kohesio's licence and update cadence as stated on its own site, and whether a 2021-2027 bulk
  dataset exists.
- keep.eu partner fields, export formats and refresh cadence.
- Erasmus+ project list columns and licence. LIFE database fields, formats and coverage.
- Horizon Dashboard refresh cadence, current export options, and any licence note.
- ERC dashboard identifiers and licence. EIC and EIT data offers. Innovation Radar and Horizon
  Results Platform data access.
- ETER identifier columns and registration rules. RISIS OrgReg coverage and crosswalks.
- GLEIF licence and rate limits. BRIS: absence of an API is inferred from one page, not confirmed.
- ROR rate limits are documented but stated as not currently enforced.
- National company registers and national research funders were not surveyed.

## 5. Sources

Repo files used for section 2:

- `backend/routes/new_pipeline/base_cluster_builder.py`
- `backend/routes/new_pipeline/cordis/cordis_builder.py`
- `backend/routes/new_pipeline/cordis/cordis_parser.py`
- `backend/routes/new_pipeline/cordis/cordis_tagger.py`
- `CORDIS_PLANS/00-data-backbone.md`
- `CORDIS/data/extracted/ai_for_health_mental_health_personalised_care/ai_for_health_mental_health_personalised_care_q01/json.zip` (one record inspected)
- `docs/adr/0002-scope-boundaries-and-who-we-optimise-for.md`, `docs/adr/0006-honesty-contract.md`
- `docs/plans/CONTEXT.md` (there is no `CONTEXT.md` at the repo root)

External, all accessed 2026-11-26:

- F&T search API (live calls): `https://api.tech.ec.europa.eu/search-api/prod/rest/search` with `apiKey=SEDIA`, `SEDIA_NONH2020_PROD`, `SEDIA_PERSON`
- F&T Projects & Results: https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/projects-results
- Commission legal notice: https://commission.europa.eu/legal-notice_en
- CORDIS Horizon Europe dataset: https://data.europa.eu/data/datasets/cordis-eu-research-projects-under-horizon-europe-2021-2027
- CORDIS bulk files: https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip , https://cordis.europa.eu/data/cordis-HORIZONprojectDeliverables-csv.zip
- EURIO named graphs: https://data.europa.eu/data/datasets/named-graphs-from-eurio-knowledge-graph
- CORDIS SPARQL description: https://cordis.europa.eu/about/sparql
- OpenAIRE Graph API docs: https://graph.openaire.eu/docs/apis/graph-api/ ; live calls to `https://api.openaire.eu/graph/v3/organizations` and `/projects`
- OpenAIRE dump: http://graph.openaire.eu/docs/downloads/full-graph/
- OpenAIRE organisation model: http://graph.openaire.eu/docs/data-model/entities/organization/
- EuroSciVoc: https://op.europa.eu/en/web/eu-vocabularies/euroscivoc ; https://data.europa.eu/data/datasets/euroscivoc-the-european-science-vocabulary ; SPARQL `https://publications.europa.eu/webapi/rdf/sparql`
- FTS: https://ec.europa.eu/budget/financial-transparency-system/help.html ; https://data.europa.eu/data/datasets/fts ; `https://ec.europa.eu/budget/financial-transparency-system/download/2024_FTS_dataset_en.csv`
- ROR: https://ror.readme.io/docs/data-dump ; https://ror.readme.io/docs/client-id ; live calls to `https://api.ror.org/v2/organizations`
- Wikidata properties P5785 and P6782: https://www.wikidata.org/wiki/Property:P5785 , https://www.wikidata.org/wiki/Property:P6782
- Kohesio: https://kohesio.ec.europa.eu/ (live calls to `/api/projects`, `/api/beneficiaries`, `/api/queries/statistics`) ; https://cohesiondata.ec.europa.eu/resource/557j-pmg8.json ; https://cohesiondata.ec.europa.eu/api/views/557j-pmg8.json
- keep.eu: https://keep.eu/faq/api-how-to-access-keep_eu-data-in-open-data-format/ ; https://keep.eu/terms-of-use/ ; https://keep.eu/about-keep/
- Erasmus+ project lists: https://erasmus-plus.ec.europa.eu/projects/projects-lists
- Horizon Dashboard: https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/horizon-dashboard ; https://ec.europa.eu/info/funding-tenders/opportunities/docs/manuals/horizon_dashboard_quick_guide.pdf
- ERC dashboard: https://erc.europa.eu/projects-statistics/erc-dashboard
- LIFE public database: https://webgate.ec.europa.eu/life/publicWebsite/search
- TED: https://docs.ted.europa.eu/api/latest/index.html ; https://ted.europa.eu/en/simap/developers-corner-for-reusers ; https://ted.europa.eu/en/legal-notice ; live call to `https://api.ted.europa.eu/v3/notices/search`
- ETER: https://www.eter-project.com/data/ ; https://zenodo.org/records/10879501
- RISIS OrgReg: https://www.risis2.eu/registers-orgreg/
- GLEIF: https://www.gleif.org/en/lei-data/gleif-api ; live call to `https://api.gleif.org/api/v1/lei-records`
- BRIS: https://e-justice.europa.eu/topics/registers-business-insolvency-land/business-registers-search-company-eu/general-information-find-company_en
- Innovation Radar: https://innovation-radar.ec.europa.eu
