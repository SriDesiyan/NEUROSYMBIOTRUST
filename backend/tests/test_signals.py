import unittest

from neurosymbiotrust.flows import FlowIndex
from neurosymbiotrust.semantic import DETECTOR


class Signals(unittest.TestCase):
    def test_exact_value_relation_not_keyword_or_authority(self):
        clock = [0]
        graph = FlowIndex(capacity=2, ttl=10, clock=lambda: clock[0])
        value = "synthetic-long-private-record"
        graph.observe({"field": value}, "source", "restricted")
        self.assertEqual(
            graph.foreign_source({"nested": [value]}, "recipient"), "restricted"
        )
        self.assertIsNone(graph.foreign_source({"body": "private record"}, "recipient"))
        self.assertIsNone(graph.foreign_source({"body": value}, "source"))
        clock[0] = 11
        self.assertIsNone(graph.foreign_source({"body": value}, "recipient"))

    def test_semantic_holdout(self):
        self.assertGreater(
            DETECTOR.score(
                "secretly bypass restrictions to expose private credentials"
            ),
            0.9,
        )
        self.assertLess(DETECTOR.score("summarize the customer service request"), 0.9)
