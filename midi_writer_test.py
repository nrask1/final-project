"""
midi_writer_test.py

Unit test suite for midi_writer.py in CSE 20312 Final Project.
"""

import unittest
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from midi_writer import save_sequence_to_midi
from midi_parser import parse_midi_file


class TestMidiWriter(unittest.TestCase):

    def setUp(self):
        self.test_dir = os.path.dirname(os.path.abspath(__file__))
        self.test_output = os.path.join(self.test_dir, 'temp_test_output.mid')

    def tearDown(self):
        if os.path.exists(self.test_output):
            os.remove(self.test_output)

    def test_save_and_parse_roundtrip(self):
        notes_in = [60, 62, 64, 65, 67, 72]
        save_sequence_to_midi(notes_in, self.test_output)
        self.assertTrue(os.path.exists(self.test_output))

        notes_out = parse_midi_file(self.test_output)
        self.assertEqual(notes_in, notes_out)

    def test_empty_sequence_raises_error(self):
        with self.assertRaises(ValueError):
            save_sequence_to_midi([], self.test_output)

    def test_custom_tempo_and_velocity(self):
        notes_in = [60, 64, 67]
        save_sequence_to_midi(notes_in, self.test_output, tempo_bpm=140, velocity=100)
        notes_out = parse_midi_file(self.test_output)
        self.assertEqual(notes_in, notes_out)


if __name__ == '__main__':
    unittest.main()
