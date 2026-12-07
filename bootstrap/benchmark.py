"""
benchmark.py

Performance profiling script for CSE 20312 Bootstrap Subproject.
Compares custom Python HashTable against native Python dict and collections.Counter
across 10^2, 10^3, 10^4, and 10^5 MIDI N-gram note sequence events.
Generates empirical timing plots and collision rate statistics using standard matplotlib.
"""

import time
import random
import sys
import os
from collections import Counter

# Standard matplotlib import
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
from hash_table import HashTable


def generate_midi_ngrams(num_events: int, n: int = 2) -> list:
    """
    Generates synthetic MIDI N-gram note tuples representing pitch transitions.
    Pitches are constrained to standard MIDI note range (21 to 108).
    """
    random.seed(42)  # Deterministic seed for reproducible benchmarks
    events = []
    for _ in range(num_events):
        ngram = tuple(random.randint(48, 84) for _ in range(n))
        events.append(ngram)
    return events


def benchmark():
    event_counts = [100, 1000, 10000, 100000]
    
    custom_times = []
    dict_times = []
    counter_times = []
    load_factors = []
    avg_collisions = []
    unique_counts = []

    print("=" * 80)
    print("CSE 20312 FINAL PROJECT BOOTSTRAP: HASHTABLE BENCHMARK SUITE")
    print("=" * 80)
    print(f"{'N Events':<11} | {'Unique':<8} | {'Custom (ms)':<12} | {'dict (ms)':<10} | {'Counter (ms)':<12} | {'Load Factor':<12} | {'Avg Collisions'}")
    print("-" * 80)

    for num_events in event_counts:
        events = generate_midi_ngrams(num_events, n=2)
        unique_ngrams = len(set(events))
        unique_counts.append(unique_ngrams)

        # 1. Custom HashTable Benchmark
        ht = HashTable(initial_capacity=16, max_load_factor=0.75)
        t0 = time.perf_counter()
        for event in events:
            ht[event] = ht.get(event, 0) + 1
        t1 = time.perf_counter()
        custom_ms = (t1 - t0) * 1000.0
        custom_times.append(custom_ms)

        stats = ht.get_stats()
        load_factors.append(stats["load_factor"])
        avg_collisions.append(stats["avg_collisions_per_insert"])

        # 2. Native dict Benchmark
        d = {}
        t0 = time.perf_counter()
        for event in events:
            d[event] = d.get(event, 0) + 1
        t1 = time.perf_counter()
        dict_ms = (t1 - t0) * 1000.0
        dict_times.append(dict_ms)

        # 3. collections.Counter Benchmark
        t0 = time.perf_counter()
        c = Counter(events)
        t1 = time.perf_counter()
        counter_ms = (t1 - t0) * 1000.0
        counter_times.append(counter_ms)

        print(f"{num_events:<11} | {unique_ngrams:<8} | {custom_ms:<12.2f} | {dict_ms:<10.2f} | {counter_ms:<12.2f} | {stats['load_factor']:<12.2f} | {stats['avg_collisions_per_insert']:.2f}")

    print("=" * 80)

    # Standard Matplotlib Plotting (Compatible with standard Python / VS Code)
    fig, ax1 = plt.subplots(figsize=(8, 5))

    ax1.plot(event_counts, custom_times, marker='o', label='Custom HashTable', color='#0072B2', linewidth=2)
    ax1.plot(event_counts, dict_times, marker='s', label='Native dict', color='#009E73', linewidth=2)
    ax1.plot(event_counts, counter_times, marker='^', label='collections.Counter', color='#E69F00', linewidth=2)

    ax1.set_xscale('log')
    ax1.set_yscale('log')
    ax1.set_xlabel('Number of MIDI Note Events (Log Scale)', fontsize=11)
    ax1.set_ylabel('Execution Time (ms, Log Scale)', fontsize=11)
    ax1.set_title('Bootstrap Subproject: Custom HashTable vs Native Python Implementations', fontsize=12, fontweight='bold')
    ax1.grid(True, which="both", ls="--", alpha=0.5)
    ax1.legend(loc='upper left')

    plt.tight_layout()
    output_plot_path = os.path.join(os.path.dirname(__file__), 'hash_table_benchmark.png')
    plt.savefig(output_plot_path, dpi=200)
    plt.close()
    print(f"\nSaved benchmark plot to {output_plot_path}")


if __name__ == "__main__":
    benchmark()
