# Section 1 — General Definition
# A hash table maps a hashable key to a bucket or starting slot using its hash.
# Equal keys must have equal, stable hashes; distinct keys may collide.
# Tables support maps, sets, caches and indexes. Separate chaining stores
# multiple entries per bucket; open addressing probes alternative slots.
# Load factor is live entries divided by capacity. Open addressing also
# tracks the fraction of slots that have ever been occupied since rehashing.

from DS.array import DynamicArray


# Section 2 — Separate Chaining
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


# Section 3 — Open Addressing
# Each probe sequence starts at hash(key) modulo capacity. A deleted slot
# remains a tombstone so searches can reach entries pushed farther along.
# Inserting may reuse the first tombstone after checking for a duplicate.
# Prime capacity gives double hashing a full cycle for every nonzero step.
# Quadratic offsets i*i reach at least half the slots of an odd prime table;
# keeping occupied slots (including tombstones) at or below half ensures
# every search can discover a never-used slot.
_DELETED = object()


# Time O(sqrt(p) * (p - start + 1)) trial divisions worst, auxiliary O(1).
def _next_prime(start: int) -> int:
    candidate = max(3, start | 1)
    while True:
        factor = 3
        while factor * factor <= candidate and candidate % factor:
            factor += 2
        if factor * factor > candidate:
            return candidate
        candidate += 2


class OpenAddressHashTable:
    # Time as for prime selection plus O(c), auxiliary O(1) excluding c slots.
    def __init__(self, capacity: int = 11, probing: str = "linear"):
        if capacity < 1:
            raise ValueError("Capacity must be positive")
        if probing not in ("linear", "quadratic", "double"):
            raise ValueError("Unknown probing strategy")
        self._slots = [None] * _next_prime(capacity)
        self._probing = probing
        self._size = self._used = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(1) per probe, auxiliary O(1).
    def _offset(self, attempt: int, code: int, capacity: int) -> int:
        if self._probing == "quadratic":
            return attempt * attempt
        if self._probing == "double":
            return attempt * (1 + code % (capacity - 1))
        return attempt

    # Time O(1) expected, O(c) worst; auxiliary O(1).
    def _locate(self, key):
        capacity = len(self._slots)
        code = hash(key)
        deleted = None
        for attempt in range(capacity):
            index = (code + self._offset(attempt, code, capacity)) % capacity
            entry = self._slots[index]
            if entry is None:
                return (index if deleted is None else deleted), False
            if entry is _DELETED:
                if deleted is None:
                    deleted = index
            elif entry[0] is key or entry[0] == key:
                return index, True
        raise RuntimeError("Probe sequence exhausted")

    # Time O(1) expected, O(c) worst; auxiliary O(1).
    def get(self, key):
        index, found = self._locate(key)
        if not found:
            raise KeyError(key)
        return self._slots[index][1]

    # Time O(1) expected amortized excluding prime selection; rebuild
    # O(c + n*c') worst after prime selection. Auxiliary O(1) or O(c + c').
    def put(self, key, value):
        index, found = self._locate(key)
        if found:
            self._slots[index] = (self._slots[index][0], value)
            return
        capacity = len(self._slots)
        if self._slots[index] is None and self._used + 1 > capacity // 2:
            # Keep headroom after compaction so tombstones pay for the rebuild.
            target = _next_prime(2 * capacity) if self._size + 1 > capacity // 4 else capacity
            self._rehash(target)
            index, _ = self._locate(key)
        if self._slots[index] is None:
            self._used += 1
        self._slots[index] = (key, value)
        self._size += 1

    # Time O(c + c' + n) expected, O(c + n*c') worst; auxiliary O(c + c').
    def _rehash(self, capacity: int):
        old_slots = self._slots
        self._slots = [None] * capacity
        for entry in old_slots:
            if entry is not None and entry is not _DELETED:
                index, _ = self._locate(entry[0])
                self._slots[index] = entry
        self._used = self._size

    # Time O(1) expected, O(c) worst; auxiliary O(1).
    def remove(self, key):
        index, found = self._locate(key)
        if not found:
            raise KeyError(key)
        _, value = self._slots[index]
        self._slots[index] = _DELETED
        self._size -= 1
        return value

    # Time O(c) to consume, auxiliary O(1).
    def items(self):
        for entry in self._slots:
            if entry is not None and entry is not _DELETED:
                yield entry


# Section 4 — Complexity Analysis
# Assuming constant-cost hash and equality and well-distributed probe
# sequences, a bounded load keeps the expected bucket or probe length O(1).
# Chaining handles arbitrarily many collisions, but one bucket can become
# linear. Open addressing has good slot locality (especially linear probing)
# but contiguous runs can cluster. Quadratic probing reduces primary
# clustering; keys with the same start still follow the same sequence.
# Double hashing varies the sequence by key and also uses a constant-size
# probe state. Poor hash distribution can make reinsertion quadratic.
# Doubling spreads expected rebuild work over a proportional number of
# insertions. Open addressing also rebuilds at the same capacity to recycle
# tombstones. Its trial-division prime search is an additional growth cost.
# Open addressing uses O(c) slots. Chaining uses O(c + n) active slots and
# entries, plus any spare capacity retained within nonempty bucket arrays.
# The outer arrays can reflect peak usage because they do not shrink.
