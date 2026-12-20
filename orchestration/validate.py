"""Offline structural/policy validator. Does not authenticate, dispatch or run agents."""
from pathlib import Path, PurePosixPath
import json
import re

ROOT = Path(__file__).resolve().parent
FILES = ("agent_registry", "hierarchy", "routing_rules", "permissions", "execution_policy")
SHA = re.compile(r"[a-f0-9]{64}\Z")
COMMIT = re.compile(r"[a-f0-9]{40}\Z")

class PolicyError(ValueError):
    pass

def check(condition, code):
    if not condition:
        raise PolicyError(code)

def load_config(root=ROOT):
    return {name: json.loads((Path(root) / (name + ".json")).read_text(encoding="utf-8")) for name in FILES}

def acyclic(vertices, edges):
    incoming = dict.fromkeys(vertices, 0)
    children = {v: [] for v in vertices}
    for a, b in edges:
        children[a].append(b)
        incoming[b] += 1
    ready = [k for k, n in incoming.items() if n == 0]
    count = 0
    while ready:
        v = ready.pop()
        count += 1
        for child in children[v]:
            incoming[child] -= 1
            if not incoming[child]:
                ready.append(child)
    return count == len(vertices)

def validate_config(c):
    check(set(c) == set(FILES), "CONFIG_FILES")
    check(all(x.get("version") == 1 for x in c.values()), "CONFIG_VERSION")
    roles = c["agent_registry"]["roles"]
    h, routing, permissions, p = (c[k] for k in ("hierarchy","routing_rules","permissions","execution_policy"))
    root = h["root"]
    check(root in roles and h["agent_levels"] == [0,1,2] and h["tool_layer"] == 3, "LEVELS")
    check(p["mode"] == "offline_validation_only" and p["max_agent_depth"] == 2, "OFFLINE_DEPTH")
    check(p["max_active_agents"] == 1 and p["future_validated_max_active_agents"] <= 3, "CONCURRENCY")
    check(p["external_spend_limit"] == 0 and all(p[x] is False for x in
        ("production_enabled","cross_product_dispatch_enabled","unknown_outcome_auto_retry","auto_merge")), "UNSAFE_POLICY")
    check(p["tool_layer"]["enabled"] is False and p["tool_layer"]["agent"] is False, "TOOLS_DISABLED")
    check(p["require_task_limits"] is True and p["limits"]["max_minutes_per_task"] > 0 and p["limits"]["max_tokens_per_task"] > 0, "LIMITS")
    check(p["max_child_tasks_per_parent"] > 0 and 1 <= p["max_attempts_per_task"] <= 2, "TASK_CAP")
    check(all(h["rules"][x] is True for x in ("only_direct_child_delegation","cycles_forbidden")) and h["rules"]["leaf_delegation"] is False and h["rules"]["user_contact"] == root, "HIERARCHY_RULES")
    check(routing["principles"]["dispatch"] == "coordinator_only" and routing["principles"]["dependency_policy"] == "all_required_inputs_accepted" and routing["principles"]["reviewer_must_differ_from_author"] is True, "ROUTING_RULES")
    perms = permissions["role_permissions"]
    check(set(perms) == set(roles), "PERMISSION_COVERAGE")
    expected_links = set()
    for rid, role in roles.items():
        parent, level = role["parent"], role["level"]
        check(type(level) is int and level in (0,1,2), "LEVEL")
        check(role["runtime"] == "unbound", "RUNTIME_DISABLED")
        if rid == root:
            check(parent is None and level == 0 and role["category"] == "manager" and role["track"] == "control", "ROOT")
        else:
            check(parent in roles and level > 0 and roles[parent]["level"] == level-1, "PARENT_LEVEL")
            check(roles[parent]["category"] == "manager", "PARENT_NOT_MANAGER")
            check(role["track"] in ("film","engineering") and (level == 1 or roles[parent]["track"] == role["track"]), "HIERARCHY_TRACK")
            expected_links.add((parent,rid))
        check(role["category"] in ("manager","worker","reviewer") and (role["category"] == "manager") == (level < 2), "ROLE_CATEGORY")
        check(perms[rid] == {"delegate":level < 2,"approve_ordinary":level < 2,"review":role["category"]=="reviewer","invoke_tools":False}, "PERMISSION_ESCALATION")
    actual_links = [(x["parent"],x["child"]) for x in h["links"]]
    check(set(actual_links) == expected_links and len(actual_links) == len(expected_links), "HIERARCHY_LINKS")
    check(acyclic(roles, expected_links), "HIERARCHY_CYCLE")
    routes = routing["routes"]
    seen, pairs = set(), set()
    for route in routes:
        a,b,t,scope = (route[k] for k in ("source","target","artifact_type","scope"))
        check(a in roles and b in roles and a != b, "ROUTE_ROLES")
        check(roles[a]["level"] == roles[b]["level"] == 2 and roles[a]["track"] == roles[b]["track"], "ROUTE_BOUNDARY")
        check((scope == "engineering") == (roles[a]["track"] == "engineering") and scope in ("planning","simulation","engineering"), "ROUTE_SCOPE")
        check(isinstance(t,str) and t.endswith("@1") and route["mode"] == "required_input", "ROUTE_TYPE")
        check((a,b,t,scope) not in seen, "DUPLICATE_ROUTE")
        seen.add((a,b,t,scope))
        pairs.add((a,b))
    check(acyclic(roles,pairs), "ROUTE_CYCLE")
    return {"roles": len(roles), "routes":len(routes), "agent_levels":3}

def validate_delegation(c, caller, child, task_limits):
    validate_config(c)
    roles, p = c["agent_registry"]["roles"], c["execution_policy"]
    check(caller in roles and child in roles, "UNKNOWN_ROLE")
    check(roles[child]["parent"] == caller and c["permissions"]["role_permissions"][caller]["delegate"], "NOT_DIRECT_CHILD")
    mins, tokens, spend = (task_limits.get(x) for x in ("minutes","tokens","external_spend"))
    check(type(mins) is int and 0 < mins <= p["limits"]["max_minutes_per_task"], "TIME_LIMIT")
    check(type(tokens) is int and 0 < tokens <= p["limits"]["max_tokens_per_task"], "TOKEN_LIMIT")
    check(type(spend) is int and spend == 0, "SPEND_DISABLED")
    return {"decision":"permitted_in_model","dispatch":False}

def safe_uri(uri):
    if not isinstance(uri,str) or not uri or any(x in uri for x in ("\\",":","%","?","#","\x00")):
        return False
    p=PurePosixPath(uri)
    return (not p.is_absolute() and len(p.parts)>1 and not any(x in ("",".","..") for x in uri.split("/"))
        and not any(x.startswith(".") for x in p.parts)
        and not any(x.lower() in ("secrets","credentials","keys") for x in p.parts)
        and p.suffix.lower() not in (".pem",".key",".env"))

def validate_handoff(c, h, source, target):
    """Input task records must be trusted externally; static validation only."""
    validate_config(c)
    check(set(h) == {"handoff_id","source_task","target_task","source_role","target_role","artifact","decision"}, "HANDOFF_FIELDS")
    check(all(isinstance(h[k],str) and h[k] for k in ("handoff_id","source_task","target_task","source_role","target_role")), "HANDOFF_IDS")
    check(h["source_task"] != h["target_task"], "SAME_TASK")
    check(source.get("task_id") == h["source_task"] and target.get("task_id") == h["target_task"], "TASK_BINDING")
    check(source.get("assigned_role") == h["source_role"] and target.get("assigned_role") == h["target_role"], "ROLE_BINDING")
    check(h["decision"] == "accepted" and source.get("status") == "accepted" and target.get("status") in ("approved","claimed"), "TASK_STATE")
    check(h["source_task"] in target.get("dependencies",[]), "UNDECLARED_DEPENDENCY")
    check(source.get("author_id") and source.get("reviewer_id") and source["author_id"] != source["reviewer_id"], "REVIEWER_NOT_INDEPENDENT")
    a=h["artifact"]
    check(set(a)=={"artifact_id","version","sha256","type","scope","uri"}, "ARTIFACT_FIELDS")
    check(isinstance(a["artifact_id"],str) and bool(a["artifact_id"]) and type(a["version"]) is int and a["version"]>=1, "ARTIFACT_ID_VERSION")
    check(isinstance(a["sha256"],str) and SHA.fullmatch(a["sha256"]) and safe_uri(a["uri"]), "ARTIFACT_REFERENCE")
    check(a in source.get("accepted_artifacts",[]), "ARTIFACT_NOT_ACCEPTED")
    check(any((r["source"],r["target"],r["artifact_type"],r["scope"]) ==
        (h["source_role"],h["target_role"],a["type"],a["scope"]) for r in c["routing_rules"]["routes"]), "ROUTE_NOT_ALLOWED")
    return {"decision":"reference_valid_in_model","dispatch":False,"artifact_bytes_verified":False}

def required_inputs(c, target_role):
    validate_config(c)
    check(target_role in c["agent_registry"]["roles"], "UNKNOWN_ROLE")
    return [(r["source"],r["artifact_type"],r["scope"]) for r in c["routing_rules"]["routes"] if r["target"]==target_role]

def check_readiness(c, task, validated_handoffs, tasks):
    """Require independently validated accepted input from each route and declared task dependency."""
    required=set(required_inputs(c,task["assigned_role"]))
    actual=set()
    accepted=set()
    for h in validated_handoffs:
        check(h["target_task"]==task["task_id"], "WRONG_TARGET")
        check(h["source_task"] in tasks, "UNKNOWN_TASK")
        validate_handoff(c,h,tasks[h["source_task"]],task)
        a=h["artifact"]
        actual.add((h["source_role"],a["type"],a["scope"]))
        accepted.add(h["source_task"])
    check(required <= actual and set(task.get("dependencies",[])) <= accepted, "INPUTS_INCOMPLETE")
    check(task.get("status") in ("approved","claimed"), "TASK_STATE")
    return {"decision":"ready_in_model","dispatch":False}

if __name__ == "__main__":
    print(json.dumps(validate_config(load_config()),ensure_ascii=False))
