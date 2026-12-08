"""
midi_writer.py

MIDI Output Writer Engine for CSE 20312 Final Project.
Converts generated pitch sequences (lists of integer MIDI note numbers) back into playable
Standard MIDI Files (.mid).

Supports both `mido` (if installed) and a built-in pure-Python SMF Type 0 writer fallback.
"""

import struct
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import mido
    HAS_MIDO = True
except ImportError:
    HAS_MIDO = False


def _write_variable_length(value: int) -> bytes:
    """Encodes an integer into MIDI variable-length quantity bytes."""
    buffer = bytearray()
    buffer.append(value & 0x7F)
    value >>= 7
    while value > 0:
        buffer.append((value & 0x7F) | 0x80)
        value >>= 7
    buffer.reverse()
    return bytes(buffer)


def save_sequence_to_midi_pure_python(notes: list[int], filename: str, ticks_per_beat: int = 480, velocity: int = 64, tempo_bpm: int = 120):
    """
    Pure-Python SMF Type 0 MIDI file writer.
    Writes a monophonic note sequence out to `filename` as quarter notes.
    """
    track_bytes = bytearray()

    # Set Tempo Meta Event (0xFF 0x51 0x03 microseconds_per_quarter_note)
    us_per_beat = int(60_000_000 / tempo_bpm)
    track_bytes.extend(_write_variable_length(0))  # delta time 0
    track_bytes.extend(b'\xFF\x51\x03')
    track_bytes.extend(us_per_beat.to_bytes(3, 'big'))

    for note in notes:
        # Note On (delta time = 0)
        track_bytes.extend(_write_variable_length(0))
        track_bytes.append(0x90)  # Note On, Channel 0
        track_bytes.append(note & 0x7F)
        track_bytes.append(velocity & 0x7F)

        # Note Off (delta time = ticks_per_beat)
        track_bytes.extend(_write_variable_length(ticks_per_beat))
        track_bytes.append(0x80)  # Note Off, Channel 0
        track_bytes.append(note & 0x7F)
        track_bytes.append(0)

    # End of Track Meta Event
    track_bytes.extend(_write_variable_length(0))
    track_bytes.extend(b'\xFF\x2F\x00')

    # Header chunk: format 0, 1 track, division = ticks_per_beat
    header_bytes = struct.pack('>4sIHHH', b'MThd', 6, 0, 1, ticks_per_beat)
    track_header = struct.pack('>4sI', b'MTrk', len(track_bytes))

    os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
    with open(filename, 'wb') as f:
        f.write(header_bytes)
        f.write(track_header)
        f.write(track_bytes)


def save_sequence_to_midi_mido(notes: list[int], filename: str, ticks_per_beat: int = 480, velocity: int = 64, tempo_bpm: int = 120):
    """Saves note sequence using mido library."""
    mid = mido.MidiFile(ticks_per_beat=ticks_per_beat)
    track = mido.MidiTrack()
    mid.tracks.append(track)

    us_per_beat = int(60_000_000 / tempo_bpm)
    track.append(mido.MetaMessage('set_tempo', tempo=us_per_beat, time=0))

    for note in notes:
        track.append(mido.Message('note_on', note=note, velocity=velocity, time=0))
        track.append(mido.Message('note_off', note=note, velocity=0, time=ticks_per_beat))

    os.makedirs(os.path.dirname(os.path.abspath(filename)), exist_ok=True)
    mid.save(filename)


def save_sequence_to_midi(notes: list[int], filename: str, ticks_per_beat: int = 480, velocity: int = 64, tempo_bpm: int = 120):
    """
    Saves a list of integer MIDI pitch values into a playable .mid file.
    Uses `mido` if available, otherwise falls back to pure-Python writer.
    """
    if not notes:
        raise ValueError("Cannot write an empty note sequence to MIDI file.")

    if HAS_MIDO:
        try:
            save_sequence_to_midi_mido(notes, filename, ticks_per_beat, velocity, tempo_bpm)
            return
        except Exception:
            pass

    save_sequence_to_midi_pure_python(notes, filename, ticks_per_beat, velocity, tempo_bpm)


if __name__ == '__main__':
    test_notes = [60, 62, 64, 65, 67, 65, 64, 62, 60]
    out_path = os.path.join(os.path.dirname(__file__), 'output_melody.mid')
    save_sequence_to_midi(test_notes, out_path)
    print(f"Successfully generated MIDI file with {len(test_notes)} notes at: {out_path}")
