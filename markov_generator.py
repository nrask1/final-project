"""
markov_generator.py

Markov Transition Graph & Stateful Stream Generator for CSE 20312 Final Project.

Constructs directed transition probability networks from N-gram note frequencies,
normalizes transition probabilities (sum = 1.0), handles dead-end fallback states,
and provides custom Iterator and Generator classes for streaming musical note sequences.
"""

import random
import os
import sys

from bootstrap.hash_table import HashTable


class MarkovGraph:
    """
    Directed graph representing Markov pitch/rhythm state transition probabilities.

    Nodes represent N-gram states (e.g. single pitch integer 60 or pitch tuple (60, 62)).
    Edges represent outgoing transitions weighted by occurrence frequency and normalized
    probabilities.
    """

    def __init__(self):
        # adj_matrix: { current_state: { next_state: weight_count } }
        self.adj_matrix = {}
        # normalized_probs: { current_state: ([next_states], [probabilities]) }
        self.normalized_probs = {}

    def add_transition(self, current_state, next_state, count: int = 1):
        """Adds or increments a transition count from current_state to next_state."""
        if current_state not in self.adj_matrix:
            self.adj_matrix[current_state] = {}

        self.adj_matrix[current_state][next_state] = (
            self.adj_matrix[current_state].get(next_state, 0) + count
        )
        self.normalized_probs.pop(current_state, None)

    def load_from_hash_table(self, hashtable):
        """
        Populates graph edges from a HashTable or dict containing N-gram counts.
        Expects keys to be tuples (Note_A, Note_B, ...) where:
            current_state = tuple(gram[:-1]) or gram[0]
            next_state = gram[-1]
        """
        if hasattr(hashtable, 'items'):
            entries = hashtable.items()
        else:
            entries = getattr(hashtable, 'items', lambda: [])()

        for gram, count in entries:
            if isinstance(gram, tuple) and len(gram) >= 2:
                if len(gram) == 2:
                    curr_state = gram[0]
                else:
                    curr_state = gram[:-1]
                next_state = gram[-1]
                self.add_transition(curr_state, next_state, count)
            elif isinstance(gram, tuple) and len(gram) == 1:
                curr_state = gram[0]
                self.add_transition(curr_state, curr_state, count)

        self.normalize()

    def normalize(self):
        """
        Normalizes outgoing transition counts for each state into probabilities
        that strictly sum to 1.0.
        """
        self.normalized_probs = {}

        for state, outgoing in self.adj_matrix.items():
            total_count = sum(outgoing.values())
            if total_count == 0:
                continue

            next_states = list(outgoing.keys())
            probs = [count / total_count for count in outgoing.values()]

            # Guarantee numerical normalization sum == 1.0
            sum_p = sum(probs)
            if sum_p > 0:
                probs = [p / sum_p for p in probs]

            self.normalized_probs[state] = (next_states, probs)

    def get_next_state(self, current_state, fallback_seed=None):
        """
        Probabilistically selects the next state using normalized transition probabilities.
        Includes dead-end fallback mechanism if current_state has no outgoing transitions.
        """
        if not self.normalized_probs:
            self.normalize()

        if current_state in self.normalized_probs:
            next_states, probs = self.normalized_probs[current_state]
            return random.choices(next_states, weights=probs, k=1)[0]

        # Fallback strategy for dead-ends or unvisited states
        if fallback_seed is not None and fallback_seed in self.normalized_probs:
            return self.get_next_state(fallback_seed)

        # Fallback to any random known state in the graph
        known_states = list(self.normalized_probs.keys())
        if known_states:
            random_state = random.choice(known_states)
            return self.get_next_state(random_state)

        return current_state

    def states(self):
        """Returns all unique states present in the graph."""
        return list(self.adj_matrix.keys())


class MarkovNoteIterator:
    """
    Class-based stateful Iterator for streaming probabilistic note sequences step-by-step.
    """

    def __init__(self, graph: MarkovGraph, start_state, max_length: int = 16):
        self.graph = graph
        self.start_state = start_state
        self.current_state = start_state
        self.max_length = max_length
        self.generated_count = 0

    def __iter__(self):
        return self

    def __next__(self) -> int:
        if self.generated_count >= self.max_length:
            raise StopIteration

        # Yield current pitch/state element
        if isinstance(self.current_state, tuple):
            note_to_yield = self.current_state[-1]
        else:
            note_to_yield = self.current_state

        self.generated_count += 1

        # Advance to next state probabilistically
        self.current_state = self.graph.get_next_state(
            self.current_state, fallback_seed=self.start_state
        )

        return note_to_yield


class MarkovGenerator:
    """
    Generator class that wraps a MarkovGraph and exposes lazy stream generation methods.
    """

    def __init__(self, graph: MarkovGraph):
        self.graph = graph

    def stream_melody(self, start_state, max_length: int = 16):
        """
        Generator method yielding probabilistic note values on demand using `yield`.
        """
        return MarkovNoteIterator(self.graph, start_state=start_state, max_length=max_length)

    def generate_sequence(self, start_state, max_length: int = 16) -> list[int]:
        """Collects the streamed generator outputs into a full note sequence list."""
        return list(self.stream_melody(start_state, max_length=max_length))


if __name__ == '__main__':
    # Simple demonstration
    graph = MarkovGraph()
    # Bach C major fragment transitions: 60 (C) -> 62 (D) -> 64 (E) -> 65 (F) -> 67 (G) -> 60 (C)
    transitions = [(60, 62), (62, 64), (64, 65), (65, 67), (67, 60), (60, 64)]
    for curr, nxt in transitions:
        graph.add_transition(curr, nxt)

    graph.normalize()

    generator = MarkovGenerator(graph)
    print("Streaming 12 generated notes from start note 60 (C4):")
    melody = generator.generate_sequence(start_state=60, max_length=12)
    print("Generated Melody Sequence:", melody)
