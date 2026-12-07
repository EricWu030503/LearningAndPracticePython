# Section 1 — Definition and Fundamental Concepts
#
# A Hash Table associates keys with values. A hash function converts a key into an
# integer, and hash(key) % c chooses one of c buckets, where c is the capacity. A bucket
# is a container for entries assigned to the same index. For c=5, keys 12 and 17 both map
# to index 2 under the simple example function k % 5; this is a collision. Separate
# Chaining resolves collisions by storing both entries inside that bucket, rather than
# overwriting either. Search hashes the key then compares keys within the selected bucket.
# Put adds a new key or replaces its value. Remove locates the key and deletes its entry.
# Equal keys must have equal stable hashes. Load factor alpha=n/c measures average live
# entries per bucket, where n is the number of live keys. When keys are distributed evenly
# and alpha stays bounded, a search examines only a small number of entries on average.
# Hash tables implement maps, sets, caches and symbol tables.


from Data_Structure_Family.Array.dynamic_array import DynamicArray


# Section 2 — Implementations

# Implementation 1: Outer slot array with Dynamic Array buckets
#
# Each outer slot is None or a DynamicArray containing (key, value) pairs. A bucket is
# allocated only when needed and released when empty. Collision resolution does not
# require linked nodes; any collection can serve as a chain. The implementation doubles
# the outer capacity when n exceeds c. Rehashing means computing each existing key's
# bucket under the new capacity and moving its entry there. Because modulo changes when
# capacity changes, copying outer positions alone is not sufficient. Let b be selected
# bucket length and c outer capacity. Expected bounds assume well-distributed hashes and
# constant-cost hashing/equality.
class SeparateChainingHashTable:
    # Time Complexity: O(c)
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int = 8):
        if capacity < 1:
            raise ValueError("Capacity must be positive")
        self._buckets = [None] * capacity
        self._size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._size

    # Time Complexity: O(1+b), O(1) expected, O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _locate(self, key):
        slot = hash(key) % len(self._buckets)
        bucket = self._buckets[slot]
        if bucket is not None:
            for i, (stored, _) in enumerate(bucket):
                if stored is key or stored == key:
                    return slot, i
        return slot, -1

    # Time Complexity: O(1) expected, O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def get(self, key):
        slot, index = self._locate(key)
        if index < 0:
            raise KeyError(key)
        return self._buckets[slot][index][1]

    # Time Complexity: O(1) expected amortized, O(n+c+1) worst case at growth
    # Auxiliary Space Complexity: O(1) normally, O(n+c+1) during growth (plus selected bucket resize)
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

    # Time Complexity: O(c+n)
    # Auxiliary Space Complexity: O(c+n) new allocation; old retained capacity may also coexist
    def _grow(self):
        new_buckets = [None] * (len(self._buckets) * 2)
        for key, value in self.items():
            slot = hash(key) % len(new_buckets)
            if new_buckets[slot] is None:
                new_buckets[slot] = DynamicArray(1)
            new_buckets[slot].append((key, value))
        self._buckets = new_buckets

    # Time Complexity: O(1) expected, O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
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

    # Time Complexity: O(c+n) to consume
    # Auxiliary Space Complexity: O(1)
    def items(self):
        for bucket in self._buckets:
            if bucket is not None:
                yield from bucket


# Complexity Analysis — Implementation 1: Outer slot array with Dynamic Array buckets
#
# 1. __init__
# Time Complexity: O(c). Initializes c empty bucket references; c>=1.
# Auxiliary Space Complexity: O(1) excluding retained slots. No buckets with data exist
# yet.
#
# 2. __len__
# Time Complexity: O(1). Reads number of live keys.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. _locate
# Time Complexity: O(1+b), O(1) expected, O(n+1) worst case. Hashes key, indexes bucket
# and scans up to b entries. Expected b=O(n/c+1) under the stated distribution. All n
# entries can collide.
# Auxiliary Space Complexity: O(1). Uses an index and references only.
#
# 4. get
# Time Complexity: O(1) expected, O(n+1) worst case. Locates key then reads one pair, or
# raises for missing key.
# Auxiliary Space Complexity: O(1). No copy of the bucket.
#
# 5. put
# Time Complexity: O(1) expected amortized, O(n+c+1) worst case at growth. Locates an
# existing key for replacement; otherwise appends to its bucket. Bucket doubling amortizes
# appends; outer doubling costs O(n+c) and occurs only after a proportional number of
# insertions. A long collision chain can make the lookup linear.
# Auxiliary Space Complexity: O(1) normally, O(n+c+1) during growth (plus selected bucket
# resize). A bucket resize copies references, and an outer rebuild keeps old and new
# bucket arrays temporarily. Bound must include any historical spare storage retained by
# old buckets.
#
# 6. _grow
# Time Complexity: O(c+n). Visits each outer slot and live pair once and appends pairs to
# their new buckets. Geometric growth of bucket arrays keeps aggregate append work linear.
# Auxiliary Space Complexity: O(c+n) new allocation; old retained capacity may also
# coexist. Allocates new outer array and buckets before old references can be released.
#
# 7. remove
# Time Complexity: O(1) expected, O(n+1) worst case. Locates key and shifts later entries
# in selected DynamicArray, at most b-1. Releases the bucket when empty.
# Auxiliary Space Complexity: O(1). No shrink or separate temporary array.
#
# 8. items
# Time Complexity: O(c+n) to consume. Iterates through all c buckets and each of n
# entries.
# Auxiliary Space Complexity: O(1). Keeps only outer and inner iterator state.
#
# Storage Space Complexity and Trade-offs
# Active storage O(c+n), plus unused capacity retained in nonempty DynamicArray buckets. A
# historical capacity bound is more accurate after deletions than just current n. Chaining
# handles multiple entries at one index but requires extra bucket objects and collision
# scans.
