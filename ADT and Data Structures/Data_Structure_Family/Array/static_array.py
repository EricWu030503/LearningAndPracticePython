# Section 1 — Static Array Definition
# A static array has a fixed number of indexed slots. Each valid index names
# one slot, whose value can be read or replaced without moving the others.
# Fixed storage is useful for known-size tables and as backing storage for
# dynamic arrays, circular buffers and bounded stacks.


# Section 2 — Fixed Block of Reference Slots
# The constructor allocates all slots at once and initializes them with
# references to the same fill value. Capacity can be zero. Negative and
# out-of-bounds indexes are rejected.
class StaticArray:
    # Time O(c), auxiliary O(1) excluding the c output slots.
    def __init__(self, capacity: int, fill=None):
        if capacity < 0:
            raise ValueError("Capacity must be nonnegative")
        self._slots = [fill] * capacity

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._slots)

    # Time O(1), auxiliary O(1).
    def __getitem__(self, index: int):
        if not 0 <= index < len(self):
            raise IndexError("Invalid array index")
        return self._slots[index]

    # Time O(1), auxiliary O(1).
    def __setitem__(self, index: int, value):
        if not 0 <= index < len(self):
            raise IndexError("Invalid array index")
        self._slots[index] = value


# Section 3 — Complexity Analysis
# For capacity c, construction initializes c slots in O(c) time and uses
# O(c) total storage. Length, lookup and replacement take O(1) time and
# O(1) auxiliary space because an index addresses one slot directly.
