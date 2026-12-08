"""
midi_parser.py

MIDI Parsing & Frequency Engine for CSE 20312 Final Project.
Parses MIDI files (.mid) into note pitch sequences, extracts N-gram tuple transitions,
and populates note transition frequencies using the custom HashTable.

Supports both `mido` (if installed in virtualenv) and a lightweight pure-Python
Standard MIDI File (SMF) parser fallback.
"""

import struct
import os
import sys

# Ensure local directory and artifacts directory are in path
curr_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, curr_dir)
sys.path.insert(0, "/workspace/artifacts")

try:
    import mido
    HAS_MIDO = True
except ImportError:
    HAS_MIDO = False


def _read_variable_length(data: bytes, offset: int) -> tuple[int, int]:
    """Reads a variable-length quantity from MIDI binary data."""
    value = 0
    while offset < len(data):
        byte = data[offset]
        offset += 1
        value = (value << 7) | (byte & 0x7F)
        if not (byte & 0x80):
            break
    return value, offset


def parse_midi_file_pure_python(filename: str) -> list[int]:
    """
    Fallback SMF parser reading note_on pitches from Type 0 and Type 1 MIDI files.
    Returns a chronological list of integer MIDI note numbers (0-127).
    """
    with open(filename, 'rb') as f:
        data = f.read()

    if len(data) < 14 or data[:4] != b'MThd':
        raise ValueError(f"Invalid MIDI file header in {filename}")

    header_len, fmt, num_tracks, division = struct.unpack('>IHHH', data[4:14])
    offset = 8 + header_len
    notes = []

    for _ in range(num_tracks):
        if offset >= len(data) or data[offset:offset+4] != b'MTrk':
            break
        track_len = struct.unpack('>I', data[offset+4:offset+8])[0]
        track_data = data[offset+8:offset+8+track_len]
        offset += 8 + track_len

        tr_idx = 0
        running_status = None

        while tr_idx < len(track_data):
            delta, tr_idx = _read_variable_length(track_data, tr_idx)
            if tr_idx >= len(track_data):
                break

            b = track_data[tr_idx]

            if b >= 0x80:
                status = b
                tr_idx += 1
            else:
                status = running_status

            if status is None:
                break

            running_status = status
            msg_type = status & 0xF0

            # Meta Event (0xFF)
            if status == 0xFF:
                if tr_idx < len(track_data):
                    meta_type = track_data[tr_idx]
                    tr_idx += 1
                    meta_len, tr_idx = _read_variable_length(track_data, tr_idx)
                    tr_idx += meta_len
                    running_status = None
            # SysEx Event (0xF0, 0xF7)
            elif status in (0xF0, 0xF7):
                sysex_len, tr_idx = _read_variable_length(track_data, tr_idx)
                tr_idx += sysex_len
                running_status = None
            # Channel Voice Messages with 2 data bytes
            elif msg_type in (0x80, 0x90, 0xA0, 0xB0, 0xE0):
                if tr_idx + 1 < len(track_data):
                    note = track_data[tr_idx]
                    velocity = track_data[tr_idx+1]
                    tr_idx += 2

                    # Note On event with velocity > 0
                    if msg_type == 0x90 and velocity > 0:
                        notes.append(note)
            # Channel Voice Messages with 1 data byte
            elif msg_type in (0xC0, 0xD0):
                tr_idx += 1

    return notes


def parse_midi_file_mido(filename: str) -> list[int]:
    """Parses MIDI file using mido library."""
    notes = []
    mid = mido.MidiFile(filename)
    for track in mid.tracks:
        for msg in track:
            if msg.type == 'note_on' and getattr(msg, 'velocity', 0) > 0:
                notes.append(msg.note)
    return notes


def parse_midi_file(filename: str) -> list[int]:
    """
    Parses a MIDI file into a chronological sequence of pitch integers (e.g. [60, 62, 64, 65, 67]).
    Uses `mido` if installed, otherwise falls back to pure-Python SMF reader.
    """
    if not os.path.exists(filename):
        raise FileNotFoundError(f"MIDI file not found: {filename}")

    if HAS_MIDO:
        try:
            return parse_midi_file_mido(filename)
        except Exception:
            return parse_midi_file_pure_python(filename)
    else:
        return parse_midi_file_pure_python(filename)


def extract_ngrams(sequence: list, n: int = 2) -> list[tuple]:
    """
    Converts a note pitch sequence into N-gram tuples.
    Example: [60, 62, 64, 65] with n=2 -> [(60, 62), (62, 64), (64, 65)]
    """
    if len(sequence) < n:
        return []
    return [tuple(sequence[i:i+n]) for i in range(len(sequence) - n + 1)]


def build_transition_frequencies(notes: list[int], n: int = 2, custom_table=None):
    """
    Populates transition frequencies into a HashTable.
    Key: N-gram tuple (e.g., (60, 62))
    Value: integer count of occurrences
    """
    from bootstrap.hash_table import HashTable

    ngrams = extract_ngrams(notes, n=n)

    if custom_table is None:
        table = HashTable()
    else:
        table = custom_table

    for gram in ngrams:
        current_count = table.get(gram, 0)
        table[gram] = current_count + 1

    return table


if __name__ == '__main__':
    from test_midi import create_sample_midi
    sample_path = os.path.join(curr_dir, 'sample_melody.mid')
    create_sample_midi(sample_path)

    parsed_notes = parse_midi_file(sample_path)
    print(f"Parsed {len(parsed_notes)} notes: {parsed_notes}")

    bigrams = extract_ngrams(parsed_notes, n=2)
    print(f"Extracted {len(bigrams)} bigrams: {bigrams}")

    ht = build_transition_frequencies(parsed_notes, n=2)
    print("\nHashTable Bigram Transition Frequencies:")
    for key, count in ht.items():
        print(f"  N-gram {key}: {count} occurrence(s)")
