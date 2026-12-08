"""
main.py

CSE 20312 Final Project: Algorithmic Melody Generator
Main application entry point.

Pipelining:
1. Parse input MIDI file (.mid) -> pitch sequence
2. Extract N-gram transitions -> populate custom HashTable
3. Build MarkovGraph -> normalize transition probabilities
4. Stream generated composition via MarkovGenerator iterator
5. Export generated melody to output MIDI file
"""

import os
import sys
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from midi_parser import parse_midi_file, build_transition_frequencies
from markov_generator import MarkovGraph, MarkovGenerator
from midi_writer import save_sequence_to_midi
from test_midi import create_sample_midi


def run_pipeline(input_midi_path: str, output_midi_path: str, ngram_size: int = 2, max_generate_length: int = 16, start_note: int = None):
    """
    Executes the complete end-to-end Algorithmic Melody Generation pipeline.
    """
    print("=" * 80)
    print("CSE 20312: ALGORITHMIC MELODY GENERATOR PIPELINE")
    print("=" * 80)

    # Step 1: Input MIDI Parsing
    if not os.path.exists(input_midi_path):
        print(f"Input file '{input_midi_path}' not found. Generating sample input MIDI...")
        create_sample_midi(input_midi_path)

    print(f"\n[1/5] Parsing input MIDI file: {input_midi_path}")
    input_notes = parse_midi_file(input_midi_path)
    print(f"      Parsed {len(input_notes)} note events.")
    print(f"      Notes: {input_notes}")

    if not input_notes:
        raise ValueError("Input MIDI file contains no readable note_on events.")

    # Step 2: N-gram Transition Frequency Extraction into custom HashTable
    print(f"\n[2/5] Building {ngram_size}-gram transition frequency table (custom HashTable)...")
    freq_table = build_transition_frequencies(input_notes, n=ngram_size)
    stats = freq_table.get_stats()
    print(f"      HashTable size: {stats['size']} active N-grams")
    print(f"      Capacity: {stats['capacity']}, Load Factor: {stats['load_factor']:.2f}")

    # Step 3: MarkovGraph Construction & Normalization
    print(f"\n[3/5] Building & normalizing Markov Transition Graph...")
    graph = MarkovGraph()
    graph.load_from_hash_table(freq_table)
    graph.normalize()
    print(f"      Unique pitch states in graph: {len(graph.adj_matrix)}")

    # Step 4: Stream Generation
    if start_note is None:
        start_note = input_notes[0]

    print(f"\n[4/5] Streaming probabilistic composition (start_state={start_note}, length={max_generate_length})...")
    generator = MarkovGenerator(graph)
    generated_notes = generator.generate_sequence(start_state=start_note, max_length=max_generate_length)
    print(f"      Generated Melody ({len(generated_notes)} notes):")
    print(f"      {generated_notes}")

    # Step 5: Export Generated Composition
    print(f"\n[5/5] Exporting composition to MIDI: {output_midi_path}")
    save_sequence_to_midi(generated_notes, output_midi_path)
    print(f"      Successfully saved MIDI to '{output_midi_path}'!")
    print("=" * 80)

    return generated_notes


def main():
    parser = argparse.ArgumentParser(description="Algorithmic Melody & Chord Generator")
    parser.add_argument("--input", "-i", type=str, default="sample_input.mid", help="Path to input MIDI file")
    parser.add_argument("--output", "-o", type=str, default="generated_output.mid", help="Path for output MIDI file")
    parser.add_argument("--ngram", "-n", type=int, default=2, help="N-gram transition size (2=bigram, 3=trigram)")
    parser.add_argument("--length", "-l", type=int, default=16, help="Number of notes to generate")
    parser.add_argument("--start", "-s", type=int, default=None, help="Starting MIDI note pitch (0-127)")

    args = parser.parse_args()
    run_pipeline(
        input_midi_path=args.input,
        output_midi_path=args.output,
        ngram_size=args.ngram,
        max_generate_length=args.length,
        start_note=args.start
    )


if __name__ == '__main__':
    main()
