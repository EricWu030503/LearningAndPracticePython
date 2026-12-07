# Section 1 — Definition and Fundamental Concepts
#
# Open Addressing is a hash table strategy that stores every entry in the same slot array.
# If its initial hashed position is occupied by another key, it follows a deterministic
# sequence of alternative positions. Each attempted position is a probe. For lookup, the
# exact same probe sequence must be used as for insertion. A slot that has never been used
# proves that the key cannot lie farther along that sequence. A deleted slot cannot prove
# this, because other keys may have been placed past it. Such a deleted marker is called a
# tombstone. A new entry may reuse a tombstone only after verifying that its key does not
# already exist. Load factor is n/c; the used fraction counts both live entries and
# tombstones. A low used fraction helps search terminate quickly.
# Three probing strategies: linear probing uses (h+i) mod c, quadratic probing uses
# (h+i*i) mod c, double hashing uses (h+i*s) mod c for attempt i>=0 and nonzero step s
# derived from the key. Linear probing can create long consecutive occupied runs, called
# primary clustering. Quadratic probing breaks consecutive runs but keys sharing an
# initial position still share a sequence (secondary clustering). Double hashing varies
# the step and reduces this effect. A prime capacity makes every nonzero step less than c
# relatively prime to c, so double hashing visits every slot. For an odd prime c, squared
# offsets cover (c+1)/2 distinct positions; keeping used slots at most floor(c/2)
# guarantees at least one never-used position among them.


# Section 2 — Implementations

# Implementation 1: Shared slot array with linear, quadratic or double-hash probing
#
# The probing parameter explicitly selects Strategy 1: Linear Probing, Strategy 2:
# Quadratic Probing, or Strategy 3: Double Hashing. All three use the same storage and
# search procedure. None denotes a never-used slot; a private marker denotes deletion;
# live slots store (key, value). Track live size separately from used slots. A search
# remembers the first tombstone, but continues until the key or a never-used slot is
# found. When a new entry would exceed half-used capacity, rebuild at the same capacity to
# discard tombstones or grow to a larger prime. Prime selection uses trial division: test
# integer divisors up to the square root; any composite has a divisor no larger than that.
# Let c be old capacity, c' new capacity, n live keys and p the first prime at or above
# start. Expected bounds rely on suitably distributed probe sequences and constant-cost
# comparisons/hashing; they are not guaranteed for arbitrary keys.
_DELETED = object()


# Time Complexity: O(sqrt(p)*(p-start+1)+1) worst case
# Auxiliary Space Complexity: O(1)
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
    # Time Complexity: O(c) plus prime selection
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int = 11, probing: str = "linear"):
        if capacity < 1:
            raise ValueError("Capacity must be positive")
        if probing not in ("linear", "quadratic", "double"):
            raise ValueError("Unknown probing strategy")
        self._slots = [None] * _next_prime(capacity)
        self._probing = probing
        self._size = self._used = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _offset(self, attempt: int, code: int, capacity: int) -> int:
        if self._probing == "quadratic":
            return attempt * attempt
        if self._probing == "double":
            return attempt * (1 + code % (capacity - 1))
        return attempt

    # Time Complexity: O(1) expected, O(c) worst case
    # Auxiliary Space Complexity: O(1)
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

    # Time Complexity: O(1) expected, O(c) worst case
    # Auxiliary Space Complexity: O(1)
    def get(self, key):
        index, found = self._locate(key)
        if not found:
            raise KeyError(key)
        return self._slots[index][1]

    # Time Complexity: O(1) expected amortized excluding prime selection; O(c+c'+n*c') worst case on rebuild plus prime selection
    # Auxiliary Space Complexity: O(1) normally, O(c+c') during rebuild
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

    # Time Complexity: O(c+c'+n) expected, O(c+c'+n*c') worst case
    # Auxiliary Space Complexity: O(c+c') during rebuild
    def _rehash(self, capacity: int):
        old_slots = self._slots
        self._slots = [None] * capacity
        for entry in old_slots:
            if entry is not None and entry is not _DELETED:
                index, _ = self._locate(entry[0])
                self._slots[index] = entry
        self._used = self._size

    # Time Complexity: O(1) expected, O(c) worst case
    # Auxiliary Space Complexity: O(1)
    def remove(self, key):
        index, found = self._locate(key)
        if not found:
            raise KeyError(key)
        _, value = self._slots[index]
        self._slots[index] = _DELETED
        self._size -= 1
        return value

    # Time Complexity: O(c) to consume
    # Auxiliary Space Complexity: O(1)
    def items(self):
        for entry in self._slots:
            if entry is not None and entry is not _DELETED:
                yield entry


# Complexity Analysis — Implementation 1: Shared slot array with linear, quadratic or
# double-hash probing
#
# 1. _next_prime
# Time Complexity: O(sqrt(p)*(p-start+1)+1) worst case. Tests candidate integers up to p;
# each tests at most sqrt(p) divisors.
# Auxiliary Space Complexity: O(1). Keeps candidate and divisor counters only.
#
# 2. __init__
# Time Complexity: O(c) plus prime selection. Validates the strategy, finds a prime
# capacity and creates that many empty slots.
# Auxiliary Space Complexity: O(1) excluding retained slots. The array is retained; prime
# search has fixed state.
#
# 3. __len__
# Time Complexity: O(1). Reads live count.
# Auxiliary Space Complexity: O(1). One integer.
#
# 4. _offset
# Time Complexity: O(1). Evaluates one of three offset formulas using a fixed number of
# arithmetic operations.
# Auxiliary Space Complexity: O(1). Stores no probe list.
#
# 5. _locate
# Time Complexity: O(1) expected, O(c) worst case. Examines probes until key or never-used
# slot; records first tombstone. At bounded used fraction and well-distributed probes
# expected length is constant; at most c attempts are made.
# Auxiliary Space Complexity: O(1). Stores attempt, index and first deleted slot only.
#
# 6. get
# Time Complexity: O(1) expected, O(c) worst case. Searches using the same sequence and
# reads the value if found.
# Auxiliary Space Complexity: O(1). Constant probe state.
#
# 7. put
# Time Complexity: O(1) expected amortized excluding prime selection; O(c+c'+n*c') worst
# case on rebuild plus prime selection. Finds key or insertion slot; replacement is one
# write. If growth/compaction is required, reinserts all live keys. Doubling or enough
# tombstones to justify compaction spreads expected rebuild work across many preceding
# edits. Poor collisions can require c' probes for each reinserted key. Prime selection is
# a separate computational cost.
# Auxiliary Space Complexity: O(1) normally, O(c+c') during rebuild. Ordinary probing is
# constant space; old and new arrays coexist at rebuild.
#
# 8. _rehash
# Time Complexity: O(c+c'+n) expected, O(c+c'+n*c') worst case. Initializes new array,
# scans old slots and locates a new position for every live entry. Expected constant
# probes per key, worst up to c' each.
# Auxiliary Space Complexity: O(c+c') during rebuild. Retains both arrays until transfer
# completes.
#
# 9. remove
# Time Complexity: O(1) expected, O(c) worst case. Finds key, replaces slot by tombstone
# and decrements live size; does not shift other keys.
# Auxiliary Space Complexity: O(1). Constant state and returned value.
#
# 10. items
# Time Complexity: O(c) to consume. Examines every slot and yields only live pairs.
# Auxiliary Space Complexity: O(1). One iterator, no materialized list.
#
# Storage Space Complexity and Trade-offs
# O(c) retained slots, including tombstones; capacity can reflect historical usage. Linear
# probing benefits from neighboring memory accesses; quadratic and double hashing vary
# probe paths. Compare only under stated distribution assumptions. Compaction restores
# empty slots; prime selection and rehash costs must not be hidden inside a universal
# worst-case O(1) claim.
