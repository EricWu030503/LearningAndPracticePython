# Section 1 — Definition and Fundamental Concepts
#
# A Static Array is a fixed-size sequence of numbered storage slots. An index identifies
# one slot, starting with index 0. Capacity is the number of slots, not the number of
# meaningful values; all slots exist from construction. For capacity 4, valid indices are
# 0, 1, 2, 3. Index 4 and negative indices are rejected in this implementation. Random
# access means reaching any valid index without visiting earlier elements. Changing a
# value in one slot does not affect the positions of the others. Static arrays are useful
# when the storage requirement is known in advance, and as building blocks for dynamic
# arrays and circular buffers.


# Section 2 — Implementations

# Implementation 1: Fixed block of reference slots
#
# The constructor creates a Python list of c references to the fill value. References
# identify objects rather than copying the objects themselves, so mutable fill objects are
# shared. This wrapper enforces a fixed number of slots and disallows negative indexing.
# Capacity c may be zero. Let c be the number of slots; the cost of handling a single
# object reference is constant.
class StaticArray:
    # Time Complexity: O(c+1)
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int, fill=None):
        if capacity < 0:
            raise ValueError("Capacity must be nonnegative")
        self._slots = [fill] * capacity

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return len(self._slots)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __getitem__(self, index: int):
        if not 0 <= index < len(self):
            raise IndexError("Invalid array index")
        return self._slots[index]

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __setitem__(self, index: int, value):
        if not 0 <= index < len(self):
            raise IndexError("Invalid array index")
        self._slots[index] = value


# Complexity Analysis — Implementation 1: Fixed block of reference slots
#
# 1. __init__
# Time Complexity: O(c+1). Initializes c slots in one allocation; validation costs
# constant time.
# Auxiliary Space Complexity: O(1) excluding retained slots. Only the new retained block
# scales with c.
#
# 2. __len__
# Time Complexity: O(1). Reads the backing list's stored length.
# Auxiliary Space Complexity: O(1). Returns one integer.
#
# 3. __getitem__
# Time Complexity: O(1). Checks the bounds and directly reads the indexed slot.
# Auxiliary Space Complexity: O(1). Keeps only a fixed number of references.
#
# 4. __setitem__
# Time Complexity: O(1). Checks the bounds and replaces one reference.
# Auxiliary Space Complexity: O(1). Does not allocate a second block.
#
# Storage Space Complexity and Trade-offs
# O(c+1) retained slots and constant metadata. The fixed capacity permits direct access
# but cannot automatically accommodate extra elements.
