import copy
import json
from pathlib import Path
import unittest
from workflow.backend.graph import GraphError, validate, semantic_hash, run_policy

class GraphTests(unittest.TestCase):
    def setUp(self):
        self.graph = json.loads((Path(__file__).parents[1]/"workflow/examples/synthetic.workflow.json").read_text())
    def invalid(self, code):
        with self.assertRaisesRegex(GraphError, code): validate(self.graph)
    def test_valid(self): self.assertEqual(len(validate(self.graph)), 8)
    def test_missing(self): self.graph["edges"].pop(); self.invalid("REQUIRED_INPUT_MISSING")
    def test_mismatch(self):
        self.graph["edges"][0].update(source_node="performance",source_port="performance")
        self.invalid("TYPE_MISMATCH")
    def test_unknown_port(self): self.graph["edges"][0]["source_port"]="bad"; self.invalid("UNKNOWN_PORT")
    def test_duplicate_input(self):
        edge=copy.deepcopy(self.graph["edges"][0]); edge["id"]="dup"; self.graph["edges"].append(edge)
        self.invalid("INPUT_ALREADY_BOUND")
    def test_cycle(self):
        self.graph["edges"].append(dict(id="control",kind="control",source_node="simulation",target_node="source",source_port=None,target_port=None))
        self.invalid("CYCLE")
    def test_order_and_revision_not_semantics(self):
        h=semantic_hash(self.graph); self.graph["nodes"].reverse(); self.graph["edges"].reverse(); self.graph["revision"]=2
        self.assertEqual(h,semantic_hash(self.graph))
    def test_config_changes_semantics(self):
        h=semantic_hash(self.graph); self.graph["nodes"][0]["config"]["fixture"]=False
        self.assertNotEqual(h,semantic_hash(self.graph))
    def test_layout_not_graph(self):
        h=semantic_hash(self.graph); layout={"source":{"x":20,"y":80}}; layout["source"]["x"]=100
        self.assertEqual(h,semantic_hash(self.graph)); self.graph["layout"]=layout; self.invalid("GRAPH_FIELDS")
    def test_no_real_execution(self):
        self.assertEqual(run_policy("production")["status"],"blocked")
        self.assertEqual(run_policy("simulation")["status"],"unsupported")
    def test_unknown_node(self): self.graph["nodes"][0]["kind"]="arbitrary"; self.invalid("UNKNOWN_NODE")
if __name__ == "__main__": unittest.main()
