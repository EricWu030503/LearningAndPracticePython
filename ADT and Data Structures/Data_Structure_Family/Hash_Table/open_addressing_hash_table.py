# Section 1 — Open Addressing Hash Table Definition
# An open-addressed table keeps each key and value in a slot of the same
# array. Lookup, insertion and deletion follow the same deterministic
# probe sequence to resolve collisions. A bounded occupied
# fraction makes this compact table useful for maps and sets.
# Each probe sequence starts at hash(key) modulo capacity. A deleted slot
# remains a tombstone so searches can reach entries pushed farther along.
# Inserting may reuse the first tombstone after checking for a duplicate.
# Prime capacity gives double hashing a full cycle for every nonzero step.
# Quadratic offsets i*i reach at least half the slots of an odd prime table;
# keeping occupied slots (including tombstones) at or below half ensures
# every search can discover a never-used slot.


# Section 2 — Shared Slot Array and Probing Strategies
# Linear probing advances one slot per attempt.
# Quadratic probing adds the square of the attempt number.
# Double hashing multiplies the attempt number by a key-derived step.
# All three strategies share lookup, tombstone reuse and rehashing logic.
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


# Section 3 — Complexity Analysis
# At bounded load and with well-distributed probe sequences, search takes
# expected O(1) probes, assuming constant-cost hashing and equality.
# Linear probing has good locality but contiguous runs can cluster.
# Quadratic probing reduces primary clustering. Keys with the same start
# still follow the same sequence. Double hashing varies the sequence by
# key and uses constant-size probe state. A poor hash distribution can
# make one probe sequence linear and make reinsertion quadratic.
#
# Doubling spreads the expected cost of rebuilding over a proportional
# number of insertions. A same-capacity rebuild recycles tombstones.
# Trial-division prime selection adds a separate growth cost. Capacity c
# requires O(c) total slots. Rehashing holds the old and new arrays
# simultaneously.
