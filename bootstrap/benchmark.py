"""
benchmark.py

Performance profiling script for CSE 20312 Bootstrap Subproject.
Compares custom Python HashTable against native Python dict and collections.Counter
across 10^2, 10^3, 10^4, and 10^5 MIDI N-gram note sequence events.
Generates empirical timing plots and collision rate statistics.
"""

import time
import random
import sys
import os
from collections import Counter

sys.path.insert(0, os.path.dirname(__file__))
from hash_table import HashTable

# For publication-quality plotting using the house style
sys.path.insert(0, "/workspace/skill_scripts/data-craft")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import house
from house import theme, color as C, fmt, annotate as A


def generate_midi_ngrams(num_events: int, n: int = 2) -> list:
    """
    Generates synthetic MIDI N-gram note tuples representing pitch transitions.
    Example tuple key for N=2: (60, 64) -> (C4, E4)
    """
    random.seed(42)  # Deterministic seed for reproducible benchmarks
    midi_pitches = list(range(48, 84))
    
    events = []
    for _ in range(num_events):
        ngram = tuple(random.choice(midi_pitches) for _ in range(n))
        events.append(ngram)
    return events


def run_benchmarks():
    sample_sizes = [100, 1000, 10000, 100000]
    results = []

    print("=" * 80)
    print("CSE 20312 FINAL PROJECT BOOTSTRAP: HASHTABLE BENCHMARK SUITE")
    print("=" * 80)

    for N in sample_sizes:
        events = generate_midi_ngrams(N, n=2)

        # 1. Custom HashTable Benchmark
        custom_ht = HashTable(initial_capacity=16, max_load_factor=0.75)
        
        t0 = time.perf_counter()
        for tuple_key in events:
            current_count = custom_ht.get(tuple_key, 0)
            custom_ht[tuple_key] = current_count + 1
        t_custom_insert = (time.perf_counter() - t0) * 1000.0  # ms

        # Lookup benchmark
        t0 = time.perf_counter()
        for tuple_key in events:
            _ = custom_ht[tuple_key]
        t_custom_lookup = (time.perf_counter() - t0) * 1000.0  # ms

        stats = custom_ht.get_stats()

        # 2. Native dict Benchmark
        native_dict = {}
        t0 = time.perf_counter()
        for tuple_key in events:
            current_count = native_dict.get(tuple_key, 0)
            native_dict[tuple_key] = current_count + 1
        t_dict_insert = (time.perf_counter() - t0) * 1000.0  # ms

        t0 = time.perf_counter()
        for tuple_key in events:
            _ = native_dict[tuple_key]
        t_dict_lookup = (time.perf_counter() - t0) * 1000.0  # ms

        # 3. collections.Counter Benchmark
        t0 = time.perf_counter()
        counter = Counter(events)
        t_counter_insert = (time.perf_counter() - t0) * 1000.0  # ms

        t0 = time.perf_counter()
        for tuple_key in events:
            _ = counter[tuple_key]
        t_counter_lookup = (time.perf_counter() - t0) * 1000.0  # ms

        results.append({
            "N": N,
            "unique_keys": len(custom_ht),
            "custom_capacity": stats["capacity"],
            "custom_load_factor": stats["load_factor"],
            "custom_collisions": stats["total_collisions"],
            "avg_collisions": stats["avg_collisions_per_insert"],
            "custom_insert_ms": t_custom_insert,
            "custom_lookup_ms": t_custom_lookup,
            "dict_insert_ms": t_dict_insert,
            "dict_lookup_ms": t_dict_lookup,
            "counter_insert_ms": t_counter_insert,
            "counter_lookup_ms": t_counter_lookup,
        })

    # Display Console Summary Table
    print(f"{'N Events':<10} | {'Unique':<8} | {'Custom (ms)':<12} | {'dict (ms)':<10} | {'Counter (ms)':<12} | {'Load Factor':<12} | {'Avg Collisions':<14}")
    print("-" * 95)
    for r in results:
        print(f"{r['N']:<10} | {r['unique_keys']:<8} | {r['custom_insert_ms']:<12.2f} | {r['dict_insert_ms']:<10.2f} | {r['counter_insert_ms']:<12.2f} | {r['custom_load_factor']:<12.2f} | {r['avg_collisions']:<14.2f}")
    print("=" * 95)

    # Plot empirical performance comparison using data-craft house style
    plot_benchmark_results(results)

    return results


def plot_benchmark_results(results: list):
    """Generates publication-quality performance plots comparing execution times and collision stats."""
    theme.apply("report")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    ns = [r["N"] for r in results]
    custom_times = [r["custom_insert_ms"] for r in results]
    dict_times = [r["dict_insert_ms"] for r in results]
    counter_times = [r["counter_insert_ms"] for r in results]
    avg_collisions = [r["avg_collisions"] for r in results]

    # Chart 1: Insertion Runtime Comparison (Log-Log Scale with formatted labels)
    ax1.plot(ns, custom_times, marker="o", label="Custom HashTable (Linear Probing)", color=C.OKABE_ITO[3], linewidth=2)
    ax1.plot(ns, dict_times, marker="s", label="Native Python dict", color=C.OKABE_ITO[0], linewidth=2)
    ax1.plot(ns, counter_times, marker="^", label="collections.Counter", color=C.OKABE_ITO[2], linewidth=2)
    
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xticks(ns)
    ax1.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax1.set_xlabel("Number of MIDI Note Events (N)")
    ax1.set_ylabel("Insertion Runtime (ms)")
    ax1.legend(loc="upper left")
    theme.declutter(ax1)

    # Chart 2: Linear Probing Average Collisions per Insertion
    ax2.plot(ns, avg_collisions, marker="d", color=C.OKABE_ITO[1], linewidth=2, label="Avg Probes / Insert")
    ax2.set_xscale("log")
    ax2.set_xticks(ns)
    ax2.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
    ax2.set_xlabel("Number of MIDI Note Events (N)")
    ax2.set_ylabel("Avg Linear Probing Collision Steps")
    A.refline(ax2, 1.0, label="O(1) Nominal Target", axis="y")
    theme.declutter(ax2)

    theme.title(
        fig,
        "Custom HashTable Maintains Linear Scaling Across 10^5 MIDI Events",
        "Empirical runtime and collision probe depth vs native Python containers"
    )
    theme.source(fig, "Source: CSE 20312 Bootstrap Profiling Suite")

    output_plot_path = "/workspace/scratch/hash_table_benchmark.png"
    house.save(fig, output_plot_path)
    plt.close(fig)
    print(f"\nSaved benchmark plot to {output_plot_path}")


if __name__ == "__main__":
    run_benchmarks()
