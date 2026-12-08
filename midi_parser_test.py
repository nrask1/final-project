"""
midi_parser_test.py

Unit test suite for MIDI parsing and N-gram transition frequency extraction engine.
Tests extract_ngrams, build_transition_frequencies, and MIDI file parsing using unittest.
"""

import unittest
import os
import sys

curr_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, curr_dir)
sys.path.insert(0, "/workspace/artifacts")

from midi_parser import parse_midi_file, extract_ngrams, build_transition_frequencies
from test_midi import create_sample_midi
from hash_table import HashTable


class TestMidiParser(unittest.TestCase):

    def setUp(self):
        self.sample_file = os.path.join(curr_dir, "test_sample.mid")
        create_sample_midi(self.sample_file)

    def tearDown(self):
        if os.path.exists(self.sample_file):
            os.remove(self.sample_file)

    def test_extract_ngrams_bigram(self):
        notes = [60, 62, 64, 65]
        bigrams = extract_ngrams(notes, n=2)
        expected = [(60, 62), (62, 64), (64, 65)]
        self.assertEqual(bigrams, expected)

    def test_extract_ngrams_trigram(self):
        notes = [60, 62, 64, 65, 67]
        trigrams = extract_ngrams(notes, n=3)
        expected = [(60, 62, 64), (62, 64, 65), (64, 65, 67)]
        self.assertEqual(trigrams, expected)

    def test_extract_ngrams_short_sequence(self):
        notes = [60]
        ngrams = extract_ngrams(notes, n=2)
        self.assertEqual(ngrams, [])

    def test_parse_midi_file(self):
        notes = parse_midi_file(self.sample_file)
        expected = [60, 62, 64, 65, 67, 64, 60]
        self.assertEqual(notes, expected)

    def test_build_transition_frequencies(self):
        notes = [60, 62, 60, 62, 64]
        ht = build_transition_frequencies(notes, n=2)

        self.assertIsInstance(ht, HashTable)
        self.assertEqual(ht[(60, 62)], 2)
        self.assertEqual(ht[(62, 60)], 1)
        self.assertEqual(ht[(62, 64)], 1)


if __name__ == '__main__':
    unittest.main()
