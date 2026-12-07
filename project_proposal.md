# CSE 20312 Final Project Proposal: Algorithmic Melody & Chord Generator

### 1. Project Title & Domain Goal
* **Project Title**: **Algorithmic Melody & Chord Generator using Markov Transition Maps**
* **Domain Goal**: Build an automated musical composition application in Python that parses MIDI files, constructs probabilistic note/chord transition networks, and dynamically streams generated melodies and harmonic progressions.

---

### 2. Relevant zyBook Chapters & Schedule Topics
* **zyBook Section 7 (Hash Tables)**: Custom hash functions, linear probing/chaining, collision resolution, and dynamic table resizing.
* **zyBook Section 10.6 (Python Iterators & Generators)**: Custom generator and iterator classes for continuous sequence generation.
* **zyBook Section 12 (Graphs)**: Representing pitch classes and chord states as directed graph nodes with weighted transition probability edges.
* **Course Schedule Readings 16 & 17 (Hash Tables & Linear Probing)**: Table scaling, load factors, and hash functions.
* **Course Schedule Reading 19 (Python Debug & Unit Test)**: Automated testing using Python's `unittest` framework.
* **Course Schedule Reading 27 (Iterables, Iterators, & Generators)**: Stateful stream generation algorithms.
* **Course Schedule Readings 31 & 32 (Graph Representation & Traversal)**: Directed adjacency structures and graph walking.

---

### 3. Data Sources
* **Public MIDI Repositories**: Open-source MIDI datasets (e.g., Bach Chorales MIDI dataset or classical/jazz MIDI archives) containing structured note, rhythm, velocity, and timing events.

---

### 4. Core Data Structure(s) & High-Level Libraries
* **Core Custom Data Structures**:
  * **`HashTable`**: Custom-built Python hash table mapping $N$-gram note tuples `(Note_A, Note_B)` to frequency buckets.
  * **`MarkovGraph`**: Directed weighted graph where pitch/rhythm states are nodes and transition probabilities are edges.
* **High-Level Python Libraries**:
  * **`mido` / `pretty_midi`**: For parsing raw `.mid` files into sequence data and writing generated note streams back out to playable MIDI files.
  * **`matplotlib`**: For plotting note transition frequency heatmaps and empirical runtime benchmarks.

---

### 5. Bootstrap Subproject Activity (HW06 Extension)
* **Homework Extension**: Extends **HW06 (Hash Table in C)** after its due date on **Mon, Oct 26**.
* **Activity**: Port the core hash table principles implemented in C in HW06 to Python, constructing a custom `HashTable` class designed for tuple keys `(Note_A, Note_B)`. 
* **Evaluation**: Profile collision rates, load factor scaling, and lookup latency of the custom Python `HashTable` against native `dict` and `collections.Counter` across $10^2$ to $10^5$ MIDI note events.

---

### 6. 10–15 Hour Milestone Timeline
* **Oct 26 – Nov 2 (3 hours - Post HW06 Due Date)**: *Bootstrap Subproject* — Implement custom Python `HashTable` with dynamic resizing and tuple hashing. Profile performance against `dict`.
* **Nov 3 – Nov 10 (3 hours)**: *MIDI Parsing & Frequency Engine* — Parse MIDI note events into $N$-grams using `mido` and populate transition frequencies into `HashTable`.
* **Nov 11 – Nov 18 (3 hours)**: *Markov Generator Engine* — Create custom Python Generator and Iterator classes to stream probabilistic compositions via weighted graph walking.
* **Nov 19 – Nov 30 (3 hours - Spanning Thanksgiving)**: *Testing & Big-O Profiling* — Write `unittest` suites and generate Big-O empirical performance plots using `matplotlib`.
* **Dec 1 – Dec 7 (2 hours)**: *Video Demo & Final Package* — Record the 2–5 minute video demonstration and finalize submission documentation before the Dec 7/9 deadline.

---

### 7. `unittest` & Performance Analysis Plan
* **Unit Testing (`unittest` module)**:
  * **`HashTable` Integrity**: Verify insertion, retrieval, collision handling, missing keys, and dynamic resizing triggers.
  * **Markov Normalization**: Confirm outgoing edge transition probabilities strictly sum to $1.0$.
  * **Generator Boundary Cases**: Test behavior with single-note inputs, empty sequence streams, and termination conditions.
* **Performance Analysis**:
  * **Time Complexity**: Measure average $O(1)$ vs. worst-case $O(N)$ lookup times of the custom `HashTable` across varying load factors compared to `dict`.
  * **Generation Complexity**: Analyze time complexity for generating a sequence of length $K$ ($O(K)$ time given $O(1)$ state lookups).
  * **Space Complexity**: Evaluate $O(V + E)$ memory usage for storing $V$ pitch states and $E$ transition edges.

---

### 8. Risks & Fallback Plan
* **Risk**: Sparse transition tables or parsing errors in complex polyphonic MIDI files leading to dead-end state traversals or repetitive loops.
* **Fallback Plan**: Limit parsing to single-track monophonic melodies or text-based ABC notation sequences, and fall back to bigigrams/unigrams if higher-order $N$-grams produce empty buckets.
