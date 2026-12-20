"""Phase 09A: offline typed DAG validation, no provider adapters."""
import hashlib
import json

# One registry, not arbitrary input descriptions supplied by a graph author.
# All references are versioned; execution is not implemented here.
REGISTRY = {
    "source": {"inputs": {}, "outputs": {"text": "SourceTextRef@1"}},
    "beats": {"inputs": {"text": "SourceTextRef@1"}, "outputs": {"beats": "BeatSetRef@1"}},
    "performance": {"inputs": {"beats": "BeatSetRef@1"}, "outputs": {"performance": "PerformanceRef@1"}},
    "blocking": {"inputs": {"beats": "BeatSetRef@1", "performance": "PerformanceRef@1"}, "outputs": {"blocking": "BlockingRef@1"}},
    "camera": {"inputs": {"blocking": "BlockingRef@1"}, "outputs": {"camera": "CameraPlanRef@1"}},
    "director": {"inputs": {"beats": "BeatSetRef@1", "performance": "PerformanceRef@1", "blocking": "BlockingRef@1", "camera": "CameraPlanRef@1"}, "outputs": {"ir": "DirectorIRRef@1"}},
    "preflight": {"inputs": {"ir": "DirectorIRRef@1"}, "outputs": {"decision": "GateDecision@1"}},
    "simulation": {"inputs": {"decision": "GateDecision@1"}, "outputs": {"job": "SimulationJobRef@1"}},
}
class GraphError(ValueError): pass

def require(condition, code):
    if not condition:
        raise GraphError(code)

def validate(graph):
    require(isinstance(graph, dict), "INVALID_GRAPH")
    require(set(graph) == {"schema_version", "workflow_id", "revision", "nodes", "edges"}, "GRAPH_FIELDS")
    require(type(graph["schema_version"]) is int and graph["schema_version"] == 1, "SCHEMA_VERSION")
    require(isinstance(graph["workflow_id"], str) and bool(graph["workflow_id"]), "INVALID_ID")
    require(type(graph["revision"]) is int and graph["revision"] >= 1, "INVALID_REVISION")
    require(isinstance(graph["nodes"], list) and isinstance(graph["edges"], list), "INVALID_LIST")
    nodes = {}
    for node in graph["nodes"]:
        require(isinstance(node, dict) and set(node) == {"id", "kind", "type_version", "config"}, "NODE_FIELDS")
        nid, kind = node["id"], node["kind"]
        require(isinstance(nid, str) and bool(nid) and nid not in nodes, "NODE_ID")
        require(isinstance(kind, str) and kind in REGISTRY, "UNKNOWN_NODE")
        require(type(node["type_version"]) is int and node["type_version"] == 1, "NODE_VERSION")
        require(isinstance(node["config"], dict), "INVALID_CONFIG")
        nodes[nid] = kind
    seen, bound = set(), set()
    children = {nid: [] for nid in nodes}
    indegree = dict.fromkeys(nodes, 0)
    for e in graph["edges"]:
        require(isinstance(e, dict) and set(e) == {"id","kind","source_node","source_port","target_node","target_port"}, "EDGE_FIELDS")
        eid, s, t = e["id"], e["source_node"], e["target_node"]
        require(isinstance(eid, str) and bool(eid) and eid not in seen, "EDGE_ID")
        seen.add(eid)
        require(isinstance(s, str) and isinstance(t, str) and s in nodes and t in nodes, "UNKNOWN_ENDPOINT")
        if e["kind"] == "data":
            sp, tp = e["source_port"], e["target_port"]
            require(isinstance(sp, str) and isinstance(tp, str), "PORT_ID")
            output, inputs = REGISTRY[nodes[s]]["outputs"], REGISTRY[nodes[t]]["inputs"]
            require(sp in output and tp in inputs, "UNKNOWN_PORT")
            require(output[sp] == inputs[tp], "TYPE_MISMATCH")
            require((t, tp) not in bound, "INPUT_ALREADY_BOUND")
            bound.add((t, tp))
        elif e["kind"] == "control":
            require(e["source_port"] is None and e["target_port"] is None, "CONTROL_HAS_DATA_PORT")
        else:
            raise GraphError("EDGE_KIND")
        children[s].append(t); indegree[t] += 1
    ready = sorted(nid for nid, degree in indegree.items() if degree == 0)
    order = []
    while ready:
        nid = ready.pop(0); order.append(nid)
        for target in children[nid]:
            indegree[target] -= 1
            if indegree[target] == 0: ready.append(target)
        ready.sort()
    require(len(order) == len(nodes), "CYCLE")
    for nid, kind in nodes.items():
        for port in REGISTRY[kind]["inputs"]:
            require((nid, port) in bound, "REQUIRED_INPUT_MISSING")
    try:
        json.dumps(graph, allow_nan=False)
    except (TypeError, ValueError):
        raise GraphError("NOT_JSON")
    return order

def semantic_hash(graph):
    validate(graph)
    canonical = {"schema_version": graph["schema_version"], "workflow_id": graph["workflow_id"],
        "nodes": sorted(graph["nodes"], key=lambda n:n["id"]), "edges": sorted(graph["edges"], key=lambda e:e["id"])}
    raw = json.dumps(canonical, sort_keys=True, ensure_ascii=False, separators=(",",":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()

def run_policy(scope):
    """Phase 09A has no execution path. Fail closed for all production."""
    if scope != "simulation":
        return {"status": "blocked", "code": "PRODUCTION_DISABLED"}
    return {"status": "unsupported", "code": "SIMULATION_EXECUTOR_NOT_IMPLEMENTED"}
