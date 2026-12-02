// repair_DEP.cypher — retire the fabricated DEP destination layer.
//
// Why: DEP's grouped JSON has no real destination layer. Its calls are cascade
// funding / FSTP third-party calls published under a parent DIGITAL topic, so the
// grouping step keyed on the call title and produced 47 "destinations", each named
// identically to the call inside it. The frontend's collapseSingleCallDestinations
// hid 46 of them; "Recruitment cycle Cohort 2026" survived (its three rows MERGE
// onto Call nodes with different names) and rendered as a lone blue Destination
// node sitting among amber Calls at DEP level 2.
//
// base_cluster_builder now lists DEP in FLAT_CALL_LAYER_CLUSTERS, so a populate
// builds Cluster -[:HAS_CALL]-> Call. That alone does NOT remove the destinations
// already in the database: populate only MERGEs, it never deletes.
//
// Do NOT use `DELETE /dep/all` for this. It DETACH DELETEs every node with
// source='dep', which would take the DEP Call nodes with it and destroy their
// (:Call)-[:HAS_FUNDED_PROJECT]->(:CordisProject) edges — re-earning those means
// re-running the CORDIS tagger against the quota. This migration keeps the Call
// nodes and removes only the layer above them.
//
// Run against the local dev Neo4j, then re-dump/seed for Railway.

// ---- phase 0: before ----------------------------------------------------
MATCH (d:Destination {source:'dep'})
RETURN 'before: destinations' AS check, count(d) AS n;

MATCH (:Cluster {id:'DEP'})-[r:HAS_CALL]->(:Call)
RETURN 'before: cluster->call' AS check, count(r) AS n;

// ---- phase 1: lift every call up to the DEP cluster ---------------------
// Keeps the graph connected while the layer is removed. Populate would re-MERGE
// these anyway; doing it here means no call is ever orphaned mid-migration.
MATCH (cl:Cluster {id:'DEP'})-[:HAS_DESTINATION]->(:Destination)-[:HAS_CALL]->(c:Call)
MERGE (cl)-[:HAS_CALL]->(c);

// ---- phase 2: drop the fabricated layer ---------------------------------
MATCH (d:Destination {source:'dep'})
DETACH DELETE d;

// ---- phase 3: after -----------------------------------------------------
// Expect: destinations 0, cluster->call 26 (57 source rows collapse onto 26
// distinct call_ids — see the separate id-collision issue), orphans 0.
MATCH (d:Destination {source:'dep'})
RETURN 'after: destinations' AS check, count(d) AS n;

MATCH (:Cluster {id:'DEP'})-[r:HAS_CALL]->(:Call)
RETURN 'after: cluster->call' AS check, count(r) AS n;

MATCH (c:Call {source:'dep'})
WHERE NOT (:Cluster {id:'DEP'})-[:HAS_CALL]->(c)
RETURN 'after: orphaned calls' AS check, count(c) AS n;

// CORDIS evidence must be untouched by this migration.
MATCH (c:Call {source:'dep'})-[r:HAS_FUNDED_PROJECT]->()
RETURN 'after: dep call -> cordis project' AS check, count(r) AS n;
