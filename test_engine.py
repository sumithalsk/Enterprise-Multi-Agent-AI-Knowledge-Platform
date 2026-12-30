import tempfile, pathlib, unittest, os
from unittest.mock import patch
from engine import KnowledgeBase, chunk_text, query
from agents import Workflow
class TestKnowledge(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.kb=KnowledgeBase(str(pathlib.Path(self.tmp.name)/"test.sqlite3"))
        self.kb.ingest("handbook","Critical outages are escalated immediately. Standard requests are answered in two business days.")
    def tearDown(self): self.tmp.cleanup()
    def test_chunking(self):
        self.assertEqual(chunk_text("one two three four five",3,1),["one two three","three four five"])
    def test_search(self):
        hits=self.kb.retrieve("critical outages")
        self.assertEqual(hits[0].document,"handbook")
        self.assertGreater(hits[0].score,0)
    def test_reingest_replaces(self):
        self.kb.ingest("handbook","Vacation policy allows five days.")
        self.assertFalse(self.kb.retrieve("critical outages"))
        self.assertEqual(len(self.kb.documents()),1)
    def test_no_evidence(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":""}):
            self.assertFalse(query(self.kb,"unrelated astronomy")["verified"])
    def test_grounded_answer(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":""}):
            result=Workflow(self.kb).run("critical outages")
        self.assertTrue(result["verified"])
        self.assertIn("[1]",result["answer"])
        self.assertEqual(result["sources"][0]["document"],"handbook")
    def test_delete(self):
        self.assertEqual(self.kb.delete("handbook"),1)
        self.assertEqual(self.kb.documents(),[])
    def test_trace(self):
        with patch.dict(os.environ,{"OPENAI_API_KEY":""}):
            result=Workflow(self.kb).run("critical outages and standard requests")
        self.assertEqual([x["agent"] for x in result["trace"]],["Planner","Retriever","Reasoner","Verifier","Reporter"])

if __name__ == "__main__": unittest.main()
