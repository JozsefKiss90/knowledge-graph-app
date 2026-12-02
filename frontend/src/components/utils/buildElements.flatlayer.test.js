// Flat-programme guard: DEP and WIDERA must never render a Destination node,
// and every one of their calls must stay visible at programme level.
//
// Two regressions live here:
//  1. DEP level 2 showed a blue Destination ("Recruitment cycle Cohort 2026")
//     among the amber Calls -- its rows MERGE onto Call nodes with different
//     names, so it cleared collapseSingleCallDestinations' 2-distinct-labels bar.
//  2. Flattening the layer without setting `promoted: true` blanked the graph
//     down to the lone cluster node, because NestedGraphController's onCyReady
//     and LegendToggle's shouldDefaultHideCalls both add `call-hidden` to every
//     `[type = 'Call'][!promoted]` at programme level.

import {
  buildElements,
  collapseSingleCallDestinations,
  flattenDestinationLayer,
  FLAT_CALL_LAYER_GRAPHS,
} from "./buildElements";

const node = (id, type, name) => ({ id, type, name });
const edge = (source, target, type) => ({ source, target, type });

const typesOf = (els) => els.nodeElements.map((n) => String(n.data.type || "").toLowerCase());
const callsOf = (els) =>
  els.nodeElements.filter((n) => String(n.data.type).toLowerCase() === "call");
const edgesOf = (els) => els.edgeElements.map((e) => [e.data.source, e.data.target, e.data.type]);

// A database still holding the fabricated layer (production before migration).
const withDestinations = {
  nodes: [
    node("DEP", "Cluster", "Digital Europe Programme"),
    node("DEP:recruitment", "Destination", "Recruitment cycle Cohort 2026"),
    node("DEP:ai", "Destination", "AI Continent"),
    node("DIGITAL-A", "Call", "Recruitment cycle Cohort 2026"),
    node("DIGITAL-B", "Call", "TUDa GreenChips-EDU Scholarship"),
    node("DIGITAL-C", "Call", "AI Continent"),
  ],
  relationships: [
    edge("DEP", "DEP:recruitment", "HAS_DESTINATION"),
    edge("DEP", "DEP:ai", "HAS_DESTINATION"),
    edge("DEP:recruitment", "DIGITAL-A", "HAS_CALL"),
    edge("DEP:recruitment", "DIGITAL-B", "HAS_CALL"),
    edge("DEP:ai", "DIGITAL-C", "HAS_CALL"),
  ],
};

// A database rebuilt by the current builder: Cluster -> Call, no layer at all.
const alreadyFlat = {
  nodes: [
    node("DEP", "Cluster", "Digital Europe Programme"),
    node("DIGITAL-A", "Call", "Recruitment cycle Cohort 2026"),
    node("DIGITAL-B", "Call", "TUDa GreenChips-EDU Scholarship"),
  ],
  relationships: [edge("DEP", "DIGITAL-A", "HAS_CALL"), edge("DEP", "DIGITAL-B", "HAS_CALL")],
};

describe.each([
  ["destinations present", withDestinations, 3],
  ["already flat", alreadyFlat, 2],
])("DEP with %s", (_label, raw, callCount) => {
  const result = () => collapseSingleCallDestinations(buildElements(raw), "DEP");

  test("renders no Destination node", () => {
    expect(typesOf(result())).not.toContain("destination");
  });

  test("keeps every call", () => {
    expect(callsOf(result())).toHaveLength(callCount);
  });

  test("marks every call promoted, or the hide rule blanks the graph", () => {
    expect(callsOf(result()).every((c) => c.data.promoted === true)).toBe(true);
  });

  test("edges every call straight off the cluster", () => {
    const els = result();
    const edges = edgesOf(els);
    callsOf(els).forEach((c) => {
      expect(edges).toContainEqual(["DEP", c.data.id, "HAS_CALL"]);
    });
  });

  test("leaves no HAS_DESTINATION edge behind", () => {
    expect(edgesOf(result()).some(([, , type]) => type === "HAS_DESTINATION")).toBe(false);
  });
});

describe("flat-programme details", () => {
  test("DEP and WIDERA are the flat programmes, clusters are not", () => {
    expect(FLAT_CALL_LAYER_GRAPHS.has("DEP")).toBe(true);
    expect(FLAT_CALL_LAYER_GRAPHS.has("WIDERA")).toBe(true);
    expect(FLAT_CALL_LAYER_GRAPHS.has("Cluster_1")).toBe(false);
  });

  test("the _cose layout suffix still resolves to the flat programme", () => {
    const els = collapseSingleCallDestinations(buildElements(withDestinations), "DEP_cose");
    expect(typesOf(els)).not.toContain("destination");
  });

  test("premise: without a graph key the surviving destination is still rendered", () => {
    // Guards the fixture -- if this ever passes, it has stopped reproducing the bug.
    const els = collapseSingleCallDestinations(buildElements(withDestinations));
    expect(typesOf(els)).toContain("destination");
  });

  test("promotedFromDest records where a call came from, or null if nowhere", () => {
    const lifted = collapseSingleCallDestinations(buildElements(withDestinations), "DEP");
    expect(lifted.nodeElements.find((n) => n.data.id === "DIGITAL-C").data.promotedFromDest).toBe(
      "DEP:ai"
    );

    const flat = collapseSingleCallDestinations(buildElements(alreadyFlat), "DEP");
    expect(flat.nodeElements.find((n) => n.data.id === "DIGITAL-A").data.promotedFromDest).toBeNull();
  });

  test("a call under an orphaned destination falls back to the cluster", () => {
    const els = flattenDestinationLayer(
      buildElements({
        nodes: [
          node("DEP", "Cluster", "Digital Europe Programme"),
          node("DEP:orphan", "Destination", "Orphan"),
          node("DIGITAL-A", "Call", "A call"),
        ],
        relationships: [edge("DEP:orphan", "DIGITAL-A", "HAS_CALL")],
      })
    );
    expect(typesOf(els)).not.toContain("destination");
    expect(els.nodeElements.find((n) => n.data.id === "DIGITAL-A").data.promoted).toBe(true);
    expect(edgesOf(els).map(([s, t]) => [s, t])).toEqual([["DEP", "DIGITAL-A"]]);
  });
});

describe("programmes with a real destination layer", () => {
  const cl1 = {
    nodes: [
      node("CL1", "Cluster", "Cluster 1"),
      node("CL1:health", "Destination", "Tackling diseases"),
      node("HORIZON-A", "Call", "Call A"),
      node("HORIZON-B", "Call", "Call B"),
    ],
    relationships: [
      edge("CL1", "CL1:health", "HAS_DESTINATION"),
      edge("CL1:health", "HORIZON-A", "HAS_CALL"),
      edge("CL1:health", "HORIZON-B", "HAS_CALL"),
    ],
  };

  test("keeps the destination", () => {
    expect(typesOf(collapseSingleCallDestinations(buildElements(cl1), "Cluster_1"))).toContain(
      "destination"
    );
  });

  test("does not promote its calls, so they stay hidden at programme level", () => {
    const els = collapseSingleCallDestinations(buildElements(cl1), "Cluster_1");
    expect(callsOf(els).every((c) => c.data.promoted !== true)).toBe(true);
  });
});
