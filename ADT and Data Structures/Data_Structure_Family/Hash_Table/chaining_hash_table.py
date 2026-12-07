# Section 1 — Separate Chaining Hash Table Definition
# A separate chaining table assigns each key to the bucket at
# hash(key) modulo capacity. Entries that collide coexist in that bucket.
# Each key has one value. Get, put and remove search the selected bucket,
# which supports dictionaries, symbol tables and sets.

from Data_Structure_Family.Array.dynamic_array import DynamicArray


# Section 2 — Outer Slot Array with Dynamic Array Buckets
# A bucket is allocated when its first entry is inserted and released when
# emptied. When live entries outnumber buckets, the table doubles capacity
# and rehashes the entries into new buckets.
class SeparateChainingHashTable:
    # Time O(c), auxiliary O(1) excluding the bucket array.
    def __init__(self, capacity: int = 8):
        if capacity < 1:
            raise ValueError("Capacity must be positive")
        self._buckets = [None] * capacity
        self._size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(1) expected, O(n) worst; auxiliary O(1).
    def _locate(self, key):
        slot = hash(key) % len(self._buckets)
        bucket = self._buckets[slot]
        if bucket is not None:
            for i, (stored, _) in enumerate(bucket):
                if stored is key or stored == key:
                    return slot, i
        return slot, -1

    # Time O(1) expected, O(n) worst; auxiliary O(1).
    def get(self, key):
        slot, index = self._locate(key)
        if index < 0:
            raise KeyError(key)
        return self._buckets[slot][index][1]

    # Time O(1) expected amortized, O(n) worst;
    # auxiliary O(1) normally, O(n) on growth.
    def put(self, key, value):
        slot, index = self._locate(key)
        bucket = self._buckets[slot]
        if index >= 0:
            bucket[index] = (bucket[index][0], value)
            return
        if bucket is None:
            bucket = self._buckets[slot] = DynamicArray(1)
        bucket.append((key, value))
        self._size += 1
        if self._size > len(self._buckets):
            self._grow()

    # Time O(c + n) for the rebuild, auxiliary O(c + n).
    def _grow(self):
        new_buckets = [None] * (len(self._buckets) * 2)
        for key, value in self.items():
            slot = hash(key) % len(new_buckets)
            if new_buckets[slot] is None:
                new_buckets[slot] = DynamicArray(1)
            new_buckets[slot].append((key, value))
        self._buckets = new_buckets

    # Time O(1) expected, O(n) worst; auxiliary O(1).
    def remove(self, key):
        slot, index = self._locate(key)
        if index < 0:
            raise KeyError(key)
        bucket = self._buckets[slot]
        _, value = bucket.remove(index)
        if not len(bucket):
            self._buckets[slot] = None
        self._size -= 1
        return value

    # Time O(c + n) to consume, auxiliary O(1).
    def items(self):
        for bucket in self._buckets:
            if bucket is not None:
                yield from bucket


# Section 3 — Complexity Analysis
# With constant-cost hashing and equality, and even distribution at
# bounded load, the expected bucket length is O(1). Collisions can make
# one bucket linear. Doubling spreads the expected cost of a rebuild over
# a proportional number of insertions. Scanning and rebuilding traverse
# the outer array and the live entries. For outer capacity c and n live
# entries, active storage is O(c + n), plus any spare capacity retained
# within nonempty bucket arrays.
