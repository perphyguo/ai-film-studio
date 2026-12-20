import copy
import unittest
from orchestration.validate import (load_config,validate_config,validate_delegation,validate_handoff,check_readiness,PolicyError)

class OrchestrationTests(unittest.TestCase):
    def setUp(self):
        self.c=load_config()
        self.limits={"minutes":30,"tokens":10000,"external_spend":0}
        self.artifact={"artifact_id":"draft1","version":1,"sha256":"a"*64,"type":"ScreenplayRef@1","scope":"planning","uri":"artifacts/draft.json"}
        self.source={"task_id":"A","assigned_role":"writer","status":"accepted","author_id":"a","reviewer_id":"b","accepted_artifacts":[self.artifact]}
        self.target={"task_id":"B","assigned_role":"beats","status":"claimed","dependencies":["A"]}
        self.h={"handoff_id":"H1","source_task":"A","target_task":"B","source_role":"writer","target_role":"beats","artifact":copy.deepcopy(self.artifact),"decision":"accepted"}
    def test_valid_config(self): self.assertEqual(validate_config(self.c)["agent_levels"],3)
    def test_direct_supervisor(self): self.assertFalse(validate_delegation(self.c,"story_lead","writer",self.limits)["dispatch"])
    def test_root_supervisor(self): validate_delegation(self.c,"studio_manager","story_lead",self.limits)
    def test_cross_level_denied(self):
        with self.assertRaisesRegex(PolicyError,"NOT_DIRECT_CHILD"): validate_delegation(self.c,"studio_manager","writer",self.limits)
    def test_sibling_denied(self):
        with self.assertRaisesRegex(PolicyError,"NOT_DIRECT_CHILD"): validate_delegation(self.c,"writer","beats",self.limits)
    def test_leaf_recursion_denied(self):
        with self.assertRaisesRegex(PolicyError,"NOT_DIRECT_CHILD"): validate_delegation(self.c,"writer","writer",self.limits)
    def test_budget_denied(self):
        self.limits["external_spend"]=1
        with self.assertRaisesRegex(PolicyError,"SPEND_DISABLED"): validate_delegation(self.c,"story_lead","writer",self.limits)
    def test_invalid_time_token_limits(self):
        for key,value,code in [("minutes",61,"TIME_LIMIT"),("tokens",30001,"TOKEN_LIMIT")]:
            limits={**self.limits,key:value}
            with self.assertRaisesRegex(PolicyError,code): validate_delegation(self.c,"story_lead","writer",limits)
    def test_production_blocked(self):
        self.c["execution_policy"]["production_enabled"]=True
        with self.assertRaisesRegex(PolicyError,"UNSAFE_POLICY"): validate_config(self.c)
    def test_hierarchy_link_tamper(self):
        self.c["hierarchy"]["links"].append({"parent":"writer","child":"story_lead"})
        with self.assertRaisesRegex(PolicyError,"HIERARCHY_LINKS"): validate_config(self.c)
    def test_route_cycle(self):
        self.c["routing_rules"]["routes"].append({"source":"beats","target":"writer","artifact_type":"FeedbackRef@1","scope":"planning","mode":"required_input"})
        with self.assertRaisesRegex(PolicyError,"ROUTE_CYCLE"): validate_config(self.c)
    def test_valid_direct_handoff_not_dispatch(self):
        result=validate_handoff(self.c,self.h,self.source,self.target)
        self.assertFalse(result["dispatch"]); self.assertFalse(result["artifact_bytes_verified"])
    def test_undeclared_dependency(self):
        self.target["dependencies"]=[]
        with self.assertRaisesRegex(PolicyError,"UNDECLARED_DEPENDENCY"): validate_handoff(self.c,self.h,self.source,self.target)
    def test_rejected_upstream(self):
        self.source["status"]="rejected"
        with self.assertRaisesRegex(PolicyError,"TASK_STATE"): validate_handoff(self.c,self.h,self.source,self.target)
    def test_review_not_independent(self):
        self.source["reviewer_id"]="a"
        with self.assertRaisesRegex(PolicyError,"REVIEWER_NOT_INDEPENDENT"): validate_handoff(self.c,self.h,self.source,self.target)
    def test_unapproved_artifact_revision(self):
        self.h["artifact"]["version"]=2
        with self.assertRaisesRegex(PolicyError,"ARTIFACT_NOT_ACCEPTED"): validate_handoff(self.c,self.h,self.source,self.target)
    def test_unsafe_uri(self):
        for uri in ("../../secret.json","/absolute/x","https://foo/x","artifacts/%2e%2e/x","artifacts/.env"):
            self.h["artifact"]["uri"]=uri
            with self.assertRaisesRegex(PolicyError,"ARTIFACT_REFERENCE"): validate_handoff(self.c,self.h,self.source,self.target)
    def test_wrong_scope(self):
        self.h["artifact"]["scope"]="simulation"
        self.source["accepted_artifacts"]=[self.h["artifact"]]
        with self.assertRaisesRegex(PolicyError,"ROUTE_NOT_ALLOWED"): validate_handoff(self.c,self.h,self.source,self.target)
    def test_ready_inputs(self): self.assertFalse(check_readiness(self.c,self.target,[self.h],{"A":self.source})["dispatch"])
    def test_missing_inputs(self):
        with self.assertRaisesRegex(PolicyError,"INPUTS_INCOMPLETE"): check_readiness(self.c,self.target,[],{"A":self.source})
    def test_multiple_prerequisites(self):
        task={"task_id":"C","assigned_role":"storyboard","status":"approved","dependencies":[]}
        with self.assertRaisesRegex(PolicyError,"INPUTS_INCOMPLETE"): check_readiness(self.c,task,[],{})
    def test_unregistered_runtime(self):
        self.c["agent_registry"]["roles"]["writer"]["runtime"]="some-provider"
        with self.assertRaisesRegex(PolicyError,"RUNTIME_DISABLED"): validate_config(self.c)

if __name__=="__main__": unittest.main()
