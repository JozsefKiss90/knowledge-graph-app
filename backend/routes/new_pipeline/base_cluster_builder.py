from __future__ import annotations
from abc import ABC, abstractmethod
import json, os, re
from typing import Dict, Any, Optional, List

try:
    from database import db
except Exception:
    class _DummyDB:
        def query(self, q, p=None):  # pragma: no cover
            pass
    db = _DummyDB()


def _slugify(text: str) -> str:
    text = re.sub(r"\s+", " ", (text or "").strip())
    text = re.sub(r"[^a-zA-Z0-9\-._() ]+", "", text)
    return re.sub(r"[ ]+", "-", text).lower()


def _as_list_of_str(v: Any) -> List[str]:
    if isinstance(v, list):
        return [str(x) for x in v if x is not None and str(x).strip() != ""]
    if v is None:
        return []
    s = str(v).strip()
    return [s] if s else []


def _neo4j_value(v: Any) -> Any:
    """
    Neo4j properties must be primitive or arrays of primitives.
    - dict -> JSON string
    - list -> list of primitive-safe values (dict/list items -> JSON string)
    """
    if v is None:
        return None
    if isinstance(v, (str, int, float, bool)):
        return v
    if isinstance(v, dict):
        try:
            return json.dumps(v, ensure_ascii=False, sort_keys=True)
        except Exception:
            return str(v)
    if isinstance(v, list):
        out: List[Any] = []
        for item in v:
            if item is None:
                continue
            if isinstance(item, (str, int, float, bool)):
                out.append(item)
            elif isinstance(item, (dict, list)):
                try:
                    out.append(json.dumps(item, ensure_ascii=False, sort_keys=True))
                except Exception:
                    out.append(str(item))
            else:
                out.append(str(item))
        return out
    return str(v)


def _sanitize_props(props: Dict[str, Any]) -> Dict[str, Any]:
    return {k: _neo4j_value(v) for k, v in props.items()}


class BaseClusterBuilder(ABC):
    """Abstract builder for all Horizon clusters (CL1/2/3/4/5/6...)."""

    DESCRIPTION_SECTION_FIELDS = [
        "description_root",
        "objective",
        "scope",
        "expected_outcome",
        "expected_results",
        "expected_impact",
        "specific_challenge",
        "challenge",
        "background",
        "context",
        "eligible_applicants",
        "eligible_activities",
        "funding_rules",
        "conditions_for_participation",
        "application_procedure",
        "submission",
        "evaluation",
        "award_criteria",
        "implementation",
        "work_programme",
        "additional_information",
        "tags_from_description",
    ]

    # Programmes whose grouped JSON carries no genuine destination layer.
    # WIDERA has none by design; DEP's calls are cascade-funding / FSTP calls
    # published under a parent DIGITAL topic, so the grouping step keys on the
    # call title and every "destination" is a 1:1 stand-in for the call inside
    # it (47 groups, 47 of them named identically to their own call). Emitting
    # those nodes puts a meaningless layer on the graph -- and any group whose
    # calls resolve to differently-named Call nodes survives the frontend's
    # collapseSingleCallDestinations and renders as a lone Destination sitting
    # among Calls. Build Cluster -[:HAS_CALL]-> Call for these instead.
    FLAT_CALL_LAYER_CLUSTERS = {"WIDERA", "DEP"}

    @property
    def has_destination_layer(self) -> bool:
        return (self.cluster_id or "").strip().upper() not in self.FLAT_CALL_LAYER_CLUSTERS

    @property
    @abstractmethod
    def cluster_id(self) -> str: ...          # e.g. "CL2"

    @property
    @abstractmethod
    def cluster_name(self) -> str: ...        # UI label (must match summaries top-level key)

    @property
    @abstractmethod
    def source_tag(self) -> str: ...          # e.g. "cluster_2"

    def __init__(self, preview: bool = False):
        self.preview = preview

    # ---- infra ----
    def _run(self, query: str, params: Dict[str, Any] | None = None):
        if self.preview:
            return
        db.query(query, params or {})

    def _get_summary(self, summaries: Dict[str, Any], key: str) -> str:
        key = (key or "").strip()
        if not key:
            return ""

        if key in summaries and isinstance(summaries[key], dict):
            return summaries[key].get("summary", "") or ""

        cluster_block = summaries.get(self.cluster_name)

        if not isinstance(cluster_block, dict):
            dict_blocks = [v for v in summaries.values() if isinstance(v, dict)]
            if len(dict_blocks) == 1:
                cluster_block = dict_blocks[0]
            else:
                needle = (self.cluster_id or "").lower()
                for k, v in summaries.items():
                    if isinstance(v, dict):
                        kk = str(k).lower()
                        if needle and (needle in kk or f"cluster {needle[-1:]}" in kk):
                            cluster_block = v
                            break

        def _lookup(k: str) -> str:
            if k in summaries and isinstance(summaries[k], dict):
                return summaries[k].get("summary", "") or ""
            if isinstance(cluster_block, dict) and k in cluster_block and isinstance(cluster_block[k], dict):
                return cluster_block[k].get("summary", "") or ""
            return ""

        s = _lookup(key)
        if s:
            return s

        s = _lookup(f"Destination - {key}")
        if s:
            return s

        m = re.match(r"^(.*)\s+\((\d{4})(?:\s*[-–]\s*(\d{2}|\d{4}))\)$", key)
        if m:
            base = m.group(1).strip()
            return _lookup(base) or _lookup(f"Destination - {base}") or ""

        m = re.match(r"^(.*)\s+\(\d{4}\)$", key)
        if m:
            base = m.group(1).strip()
            return _lookup(base) or _lookup(f"Destination - {base}") or ""

        return ""

    def _resolve_call_id(self, call: Dict[str, Any]) -> Optional[str]:
        """
        New grouped JSONs no longer use `call_id`; they use `identifier` / `topic_id`.
        Keep backward compatibility by checking multiple keys.
        """
        for k in ("call_id", "identifier", "topic_id", "topic_id_from_budget", "unique_key"):
            v = call.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
        return None

    def _collect_description_section_props(self, call: Dict[str, Any]) -> Dict[str, Any]:
        """
        Include:
        1) all canonical flattened description section fields
        2) any dynamically advertised keys from `_description_section_keys`
        """
        out: Dict[str, Any] = {}

        for key in self.DESCRIPTION_SECTION_FIELDS:
            if key in call and call.get(key) not in (None, "", [], {}):
                out[key] = call.get(key)

        dynamic_keys = call.get("_description_section_keys")
        if isinstance(dynamic_keys, list):
            for key in dynamic_keys:
                if not isinstance(key, str) or not key.strip():
                    continue
                if key in out:
                    continue
                value = call.get(key)
                if value not in (None, "", [], {}):
                    out[key] = value

        if isinstance(dynamic_keys, list) and dynamic_keys:
            out["_description_section_keys"] = dynamic_keys

        return out

    def _build_call_props(self, call: Dict[str, Any], call_id: str) -> Dict[str, Any]:
        deadlines = _as_list_of_str(call.get("deadlines"))
        deadline_single = (call.get("deadline") or (deadlines[0] if deadlines else "") or "")
        if deadline_single and not deadlines:
            deadlines = [str(deadline_single)]

        budget_year_map = call.get("budget_year_map")
        budget_year_map_json = ""
        if isinstance(budget_year_map, dict) and budget_year_map:
            budget_year_map_json = json.dumps(budget_year_map, ensure_ascii=False, sort_keys=True)

        props: Dict[str, Any] = {
            # core identity
            "id": call_id,
            "name": call.get("topic_title") or call.get("call_title") or "",
            "source": self.source_tag,
            "type": "Call",

            # identity / navigation
            "identifier": call.get("identifier") or "",
            "topic_id": call.get("topic_id") or "",
            "topic_title": call.get("topic_title") or "",
            "call_title": call.get("call_title") or "",
            "call_identifier": call.get("call_identifier") or call.get("callIdentifier") or "",
            "callccm2Id": call.get("callccm2Id") or "",
            "url": call.get("url") or call.get("funding_link") or "",
            "funding_link": call.get("funding_link") or call.get("url") or "",

            # grouping / misc
            "programme": call.get("programme") or "",
            "group_value": call.get("group_value") or "",
            "destination": call.get("destination") or "",
            "unique_key": call.get("unique_key") or "",

            # taxonomy / lists
            "tags": call.get("tags") or [],
            "keywords": call.get("keywords") or [],

            # funding & amounts
            "expected_eu_contribution": call.get("expected_eu_contribution") or "",
            "min_contribution": call.get("min_contribution"),
            "max_contribution": call.get("max_contribution"),
            "indicative_budget": call.get("indicative_budget"),
            "indicative_number_of_projects": call.get("indicative_number_of_projects"),

            # action + narrative
            "type_of_action": call.get("type_of_action") or "",
            "expected_outcome": call.get("expected_outcome") or "",
            "scope": call.get("scope") or "",

            # conditions / process
            "admissibility_conditions": call.get("admissibility_conditions") or "",
            "eligibility_conditions": call.get("eligibility_conditions") or "",
            "eligible_countries": call.get("eligible_countries") or "",
            "other_eligibility_conditions": call.get("other_eligibility_conditions") or "",
            "financial_and_operational_capacity": call.get("financial_and_operational_capacity") or "",
            "submission_and_evaluation_process": call.get("submission_and_evaluation_process") or "",
            "procedure": call.get("procedure") or "",

            # award criteria
            "award_criteria_scoring_thresholds": call.get("award_criteria_scoring_thresholds") or "",

            # timing / lifecycle
            "indicative_timeline": call.get("indicative_timeline") or "",
            "opening_date": call.get("opening_date") or "",
            "deadline": deadline_single,
            "deadlines": deadlines,
            "deadline_model": call.get("deadline_model") or "",
            "status": call.get("status") or "",

            # legal + page limits
            "legal_and_financial_setup": call.get("legal_and_financial_setup") or "",
            "proposal_page_limits_mentions": call.get("proposal_page_limits_mentions") or "",
            "exceptional_page_limits": call.get("exceptional_page_limits") or "",

            # budget traceability
            "budget_year_map": budget_year_map_json,
            "topic_id_from_budget": call.get("topic_id_from_budget") or "",
        }

        props.update(self._collect_description_section_props(call))
        return _sanitize_props(props)

    # ---- main API ----
    def create_graph_from_files(self, grouped_calls_path: str, destination_summaries_path: str):
        if not os.path.exists(grouped_calls_path):
            raise FileNotFoundError(f"Grouped file not found: {grouped_calls_path}")
        if not os.path.exists(destination_summaries_path):
            raise FileNotFoundError(f"Summary file not found: {destination_summaries_path}")

        summaries = json.load(open(destination_summaries_path, "r", encoding="utf-8"))
        grouped_raw = json.load(open(grouped_calls_path, "r", encoding="utf-8"))

        if isinstance(grouped_raw, dict) and "destinations" in grouped_raw:
            destinations = grouped_raw.get("destinations") or []
        elif isinstance(grouped_raw, list):
            destinations = grouped_raw
        else:
            raise ValueError("Unrecognized grouped file structure: expected list or {'destinations': [...]}")

        cluster_summary = self._get_summary(summaries, self.cluster_name)
        self._run(
            """
            MERGE (c:Cluster {id: $id})
            SET c.name=$name, c.source=$source, c.type='Cluster', c.summary=$summary
            """,
            {"id": self.cluster_id, "name": self.cluster_name, "source": self.source_tag, "summary": cluster_summary},
        )

        # ---------------------------------------------------------
        # Flat programmes: no destination layer (Cluster → Call)
        # ---------------------------------------------------------
        if not self.has_destination_layer:
            for dest in destinations:
                for call in (dest.get("calls") or []):
                    call_id = self._resolve_call_id(call)
                    if not call_id:
                        continue

                    props = self._build_call_props(call, call_id)

                    self._run(
                        """
                        MERGE (c:Call {id:$id})
                        SET c += $props
                        """,
                        {"id": call_id, "props": props},
                    )

                    self._run(
                        "MATCH (cl:Cluster {id:$cid}),(c:Call {id:$call_id}) "
                        "MERGE (cl)-[:HAS_CALL]->(c)",
                        {"cid": self.cluster_id, "call_id": call_id},
                    )

            return

        # destinations + calls
        for dest in destinations:
            dest_name = ((dest.get("destination") or dest.get("destination_title") or "").strip() or "_unknown_destination")
            dest_id = f"{self.cluster_id}:{_slugify(dest_name)}"
            dest_summary = self._get_summary(summaries, dest_name)

            self._run(
                """
                MERGE (d:Destination {id: $id})
                SET d.name=$name, d.source=$source, d.type='Destination', d.summary=$summary
                """,
                {"id": dest_id, "name": dest_name, "source": self.source_tag, "summary": dest_summary},
            )

            self._run(
                "MATCH (c:Cluster {id:$cid}),(d:Destination {id:$did}) MERGE (c)-[:HAS_DESTINATION]->(d)",
                {"cid": self.cluster_id, "did": dest_id},
            )

            for call in (dest.get("calls") or []):
                call_id = self._resolve_call_id(call)
                if not call_id:
                    continue

                props = self._build_call_props(call, call_id)

                self._run(
                    """
                    MERGE (c:Call {id:$id})
                    SET c += $props
                    """,
                    {"id": call_id, "props": props},
                )

                self._run(
                    "MATCH (d:Destination {id:$did}),(c:Call {id:$cid}) MERGE (d)-[:HAS_CALL]->(c)",
                    {"did": dest_id, "cid": call_id},
                )