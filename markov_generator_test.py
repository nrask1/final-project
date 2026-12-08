"""
markov_generator_test.py

Unit test suite for MarkovGraph, MarkovNoteIterator, and MarkovGenerator classes
verifying transition normalization, generator protocol, and dead-end fallback mechanics.
"""

import unittest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from markov_generator import MarkovGraph, MarkovNoteIterator, MarkovGenerator


class TestMarkovGenerator(unittest.TestCase):

    def setUp(self):
        self.graph = MarkovGraph()
        # Add sample transitions: 60 -> 62 (2 times), 60 -> 64 (1 time)
        self.graph.add_transition(60, 62, count=2)
        self.graph.add_transition(60, 64, count=1)
        self.graph.add_transition(62, 65, count=1)
        self.graph.add_transition(64, 60, count=1)
        self.graph.add_transition(65, 60, count=1)
        self.graph.normalize()

    def test_normalization_integrity(self):
        """Verifies outgoing edge probabilities sum strictly to 1.0."""
        for state, (next_states, probs) in self.graph.normalized_probs.items():
            self.assertAlmostEqual(sum(probs), 1.0, places=6)

        # Check expected ratio for state 60: 2/3 for note 62, 1/3 for note 64
        next_states, probs = self.graph.normalized_probs[60]
        self.assertIn(62, next_states)
        self.assertIn(64, next_states)
        idx_62 = next_states.index(62)
        idx_64 = next_states.index(64)
        self.assertAlmostEqual(probs[idx_62], 2/3, places=5)
        self.assertAlmostEqual(probs[idx_64], 1/3, places=5)

    def test_iterator_protocol(self):
        """Verifies MarkovNoteIterator follows standard __iter__ and __next__ protocol."""
        iterator = MarkovNoteIterator(self.graph, start_state=60, max_length=5)
        self.assertEqual(iter(iterator), iterator)

        generated_notes = []
        for note in iterator:
            generated_notes.append(note)

        self.assertEqual(len(generated_notes), 5)
        self.assertIn(generated_notes[0], [60])

    def test_stop_iteration_trigger(self):
        """Verifies iterator terminates with StopIteration after max_length steps."""
        iterator = MarkovNoteIterator(self.graph, start_state=60, max_length=3)
        next(iterator)
        next(iterator)
        next(iterator)
        with self.assertRaises(StopIteration):
            next(iterator)

    def test_dead_end_fallback(self):
        """Verifies that unvisited/dead-end states fall back gracefully without crashing."""
        dead_end_state = 999  # State not present in transition graph
        next_state = self.graph.get_next_state(dead_end_state, fallback_seed=60)
        self.assertIn(next_state, [60, 62, 64, 65, 999])

    def test_generator_class_wrapper(self):
        """Tests MarkovGenerator stream and list collection wrapper."""
        generator = MarkovGenerator(self.graph)
        seq = generator.generate_sequence(start_state=60, max_length=10)
        self.assertEqual(len(seq), 10)
        self.assertTrue(all(isinstance(note, int) for note in seq))


if __name__ == '__main__':
    unittest.main()
