"""
hash_table.py

Custom HashTable implementation in Python extending CSE 20312 HW06 (Hash Table in C).
Supports N-gram tuple keys (e.g., (Note_A, Note_B)) for Markov Transition Maps,
linear probing collision resolution, dynamic table resizing, and performance profiling.
"""

class _Tombstone:
    """Sentinel representing a deleted slot in linear probing."""
    def __repr__(self):
        return "<TOMBSTONE>"

TOMBSTONE = _Tombstone()


class HashTable:
    """
    Custom Hash Table using Linear Probing for collision resolution.

    Attributes:
        capacity (int): Allocated bucket array length.
        size (int): Number of active key-value pairs stored.
        max_load_factor (float): Threshold triggering dynamic table resizing.
        total_collisions (int): Cumulative count of linear probing collision steps.
    """

    DEFAULT_CAPACITY = 16
    DEFAULT_MAX_LOAD_FACTOR = 0.75

    def __init__(self, initial_capacity=DEFAULT_CAPACITY, max_load_factor=DEFAULT_MAX_LOAD_FACTOR):
        if initial_capacity < 1:
            initial_capacity = self.DEFAULT_CAPACITY
        self.capacity = initial_capacity
        self.max_load_factor = max_load_factor
        self.size = 0
        self.total_collisions = 0
        self.buckets = [None] * self.capacity

    @property
    def load_factor(self) -> float:
        """Calculates current load factor alpha = size / capacity."""
        return self.size / self.capacity

    def _hash(self, key) -> int:
        """Computes initial bucket index for a key (supports tuple N-grams)."""
        return hash(key) % self.capacity

    def _probe(self, key, for_insert=False):
        """
        Executes linear probing search.

        Returns:
            tuple: (slot_index, found_boolean, probe_collision_count)
        """
        initial_idx = self._hash(key)
        first_tombstone = None
        probe_count = 0

        for i in range(self.capacity):
            idx = (initial_idx + i) % self.capacity
            slot = self.buckets[idx]

            if slot is None:
                # Target slot reached or boundary for lookup
                if for_insert and first_tombstone is not None:
                    return first_tombstone, False, probe_count
                return idx, False, probe_count

            if slot is TOMBSTONE:
                if for_insert and first_tombstone is None:
                    first_tombstone = idx
                probe_count += 1
                continue

            # slot is a (key, value) tuple
            existing_key, _ = slot
            if existing_key == key:
                return idx, True, probe_count

            probe_count += 1

        if for_insert and first_tombstone is not None:
            return first_tombstone, False, probe_count

        return None, False, probe_count

    def _resize(self, new_capacity: int):
        """Resizes the table and rehashes all active entries."""
        old_buckets = self.buckets
        self.capacity = new_capacity
        self.buckets = [None] * self.capacity
        self.size = 0

        for slot in old_buckets:
            if slot is not None and slot is not TOMBSTONE:
                key, val = slot
                self.insert(key, val, count_collisions=False)

    def insert(self, key, value, count_collisions=True):
        """
        Inserts or updates a key-value pair.
        Automatically triggers dynamic resizing if load factor exceeds max_load_factor.
        """
        # Check load factor threshold before adding a new item
        if (self.size + 1) / self.capacity > self.max_load_factor:
            self._resize(self.capacity * 2)

        idx, found, probe_steps = self._probe(key, for_insert=True)

        if count_collisions:
            self.total_collisions += probe_steps

        if idx is None:
            raise RuntimeError("HashTable capacity exhausted without resize.")

        if not found:
            self.size += 1

        self.buckets[idx] = (key, value)

    def get(self, key, default=None):
        """Retrieves value associated with key, returning default if absent."""
        idx, found, _ = self._probe(key, for_insert=False)
        if found and idx is not None:
            return self.buckets[idx][1]
        return default

    def remove(self, key):
        """Removes entry matching key by placing a TOMBSTONE in its slot."""
        idx, found, _ = self._probe(key, for_insert=False)
        if not found or idx is None:
            raise KeyError(f"Key {key} not found in HashTable.")

        removed_val = self.buckets[idx][1]
        self.buckets[idx] = TOMBSTONE
        self.size -= 1
        return removed_val

    def get_stats(self) -> dict:
        """Returns performance metrics for benchmarking and analysis."""
        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": self.load_factor,
            "total_collisions": self.total_collisions,
            "avg_collisions_per_insert": (
                self.total_collisions / self.size if self.size > 0 else 0.0
            ),
        }

    # Pythonic dunder interface
    def __setitem__(self, key, value):
        self.insert(key, value)

    def __getitem__(self, key):
        idx, found, _ = self._probe(key, for_insert=False)
        if found and idx is not None:
            return self.buckets[idx][1]
        raise KeyError(key)

    def __delitem__(self, key):
        self.remove(key)

    def __contains__(self, key) -> bool:
        idx, found, _ = self._probe(key, for_insert=False)
        return found and idx is not None

    def __len__(self) -> int:
        return self.size

    def items(self):
        """Generator for (key, value) pairs."""
        for slot in self.buckets:
            if slot is not None and slot is not TOMBSTONE:
                yield slot

    def keys(self):
        """Generator for active keys."""
        for k, _ in self.items():
            yield k

    def values(self):
        """Generator for active values."""
        for _, v in self.items():
            yield v

    def __iter__(self):
        return self.keys()

    def __repr__(self) -> str:
        items_formatted = ", ".join(f"{repr(k)}: {repr(v)}" for k, v in self.items())
        return f"HashTable({{{items_formatted}}})"
