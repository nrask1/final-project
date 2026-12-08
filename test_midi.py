"""
test_midi.py

Demonstrates creating a simple standard MIDI file (SMF Type 0) in pure Python
and parsing note_on events from SMF chunks (MThd and MTrk).
"""

import struct

def create_sample_midi(filename="sample_melody.mid"):
    """Creates a basic SMF Type 0 file containing a simple melody (C4, D4, E4, F4, G4)."""
    # MThd header: length 6, format 0, 1 track, 480 ticks per quarter note
    mthd = b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480)
    
    # Track events: delta_time (varlen), status, data1, data2
    def varlen(val):
        buf = bytearray()
        buf.append(val & 0x7F)
        val >>= 7
        while val > 0:
            buf.insert(0, (val & 0x7F) | 0x80)
            val >>= 7
        return bytes(buf)

    events = bytearray()
    # Sequence of notes: C4 (60), D4 (62), E4 (64), F4 (65), G4 (67), E4 (64), C4 (60)
    notes = [60, 62, 64, 65, 67, 64, 60]
    duration_ticks = 480

    for note in notes:
        # Note On: delta=0, status=0x90 (ch 0), note, vel=64
        events.extend(varlen(0) + bytes([0x90, note, 64]))
        # Note Off (or Note On with vel 0): delta=duration, status=0x80, note, vel=0
        events.extend(varlen(duration_ticks) + bytes([0x80, note, 0]))

    # End of Track meta event: delta=0, 0xFF 0x2F 0x00
    events.extend(varlen(0) + bytes([0xFF, 0x2F, 0x00]))

    mtrk = b'MTrk' + struct.pack('>I', len(events)) + events

    with open(filename, 'wb') as f:
        f.write(mthd + mtrk)
    return filename

if __name__ == '__main__':
    create_sample_midi()
    print("Sample MIDI generated successfully.")
