"""
hash_table_test.py

Unit test suite for custom Python HashTable class.
Verifies insertion, retrieval, deletion, linear probing, dynamic resizing,
N-gram tuple keys, iterators, and collision statistics.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
from hash_table import HashTable, TOMBSTONE


class TestHashTable(unittest.TestCase):

    def setUp(self):
        self.ht = HashTable(initial_capacity=4, max_load_factor=0.75)

    def test_initialization(self):
        self.assertEqual(self.ht.capacity, 4)
        self.assertEqual(self.ht.size, 0)
        self.assertEqual(self.ht.load_factor, 0.0)
        self.assertEqual(len(self.ht), 0)

    def test_insert_and_get_basic(self):
        self.ht["A"] = 100
        self.assertEqual(self.ht["A"], 100)
        self.assertEqual(self.ht.get("A"), 100)
        self.assertEqual(len(self.ht), 1)
        self.assertIn("A", self.ht)

    def test_update_existing_key(self):
        self.ht["A"] = 100
        self.ht["A"] = 200
        self.assertEqual(self.ht["A"], 200)
        self.assertEqual(len(self.ht), 1)

    def test_missing_key(self):
        self.assertNotIn("Z", self.ht)
        self.assertIsNone(self.ht.get("Z"))
        self.assertEqual(self.ht.get("Z", default=-1), -1)
        with self.assertRaises(KeyError):
            _ = self.ht["Z"]

    def test_ngram_tuple_keys(self):
        # Testing MIDI note N-gram tuple keys
        key1 = (60, 64)        # C4, E4
        key2 = (60, 64, 67)    # C4, E4, G4 chord
        key3 = ("Note_A", "Note_B")

        self.ht[key1] = 12
        self.ht[key2] = 5
        self.ht[key3] = 42

        self.assertEqual(self.ht[key1], 12)
        self.assertEqual(self.ht[key2], 5)
        self.assertEqual(self.ht[key3], 42)

    def test_deletion_and_tombstones(self):
        self.ht["A"] = 1
        self.ht["B"] = 2
        self.ht["C"] = 3

        self.assertEqual(self.ht.remove("B"), 2)
        self.assertNotIn("B", self.ht)
        self.assertEqual(len(self.ht), 2)

        # Confirm A and C are still reachable after deleting B
        self.assertEqual(self.ht["A"], 1)
        self.assertEqual(self.ht["C"], 3)

        # Re-insert key D to verify tombstone reuse
        self.ht["D"] = 4
        self.assertEqual(self.ht["D"], 4)

    def test_dynamic_resizing(self):
        # Initial capacity is 4. Max load factor is 0.75 -> threshold is 3 elements.
        # Inserting 4th element must trigger capacity resize to 8.
        keys = [("Note", i) for i in range(10)]
        for i, k in enumerate(keys):
            self.ht[k] = i * 10

        self.assertEqual(len(self.ht), 10)
        self.assertGreater(self.ht.capacity, 4)
        for i, k in enumerate(keys):
            self.assertEqual(self.ht[k], i * 10)

    def test_iterators(self):
        data = {("C", "E"): 5, ("E", "G"): 8, ("G", "C"): 2}
        for k, v in data.items():
            self.ht[k] = v

        retrieved_keys = set(self.ht.keys())
        retrieved_values = set(self.ht.values())
        retrieved_items = dict(self.ht.items())

        self.assertEqual(retrieved_keys, set(data.keys()))
        self.assertEqual(retrieved_values, set(data.values()))
        self.assertEqual(retrieved_items, data)

    def test_stats_profiling(self):
        self.ht[(60, 62)] = 1
        self.ht[(62, 64)] = 2
        stats = self.ht.get_stats()

        self.assertEqual(stats["size"], 2)
        self.assertIn("capacity", stats)
        self.assertIn("load_factor", stats)
        self.assertIn("total_collisions", stats)
        self.assertIn("avg_collisions_per_insert", stats)


if __name__ == "__main__":
    unittest.main()
