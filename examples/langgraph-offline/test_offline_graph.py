"""Run the real offline graph when the optional LangGraph dependency is installed."""
from importlib.util import find_spec
import unittest


@unittest.skipUnless(find_spec('langgraph'), 'optional langgraph dependency is not installed')
class OfflineGraphTests(unittest.TestCase):
    def setUp(self):
        from offline_graph import graph
        self.graph = graph

    def test_matching_tenant_receives_matching_evidence(self):
        result = self.graph.invoke({'tenant': 'support', 'query': '退款'})
        self.assertEqual(result['matches'], ['核对订单'])
        self.assertEqual(result['answer'], '核对订单')

    def test_other_tenant_and_missing_query_receive_no_evidence(self):
        for query in ('薪酬', '不存在'):
            with self.subTest(query=query):
                result = self.graph.invoke({'tenant': 'support', 'query': query})
                self.assertEqual(result['matches'], [])
                self.assertEqual(result['answer'], '资料不足')


if __name__ == '__main__':
    unittest.main()
