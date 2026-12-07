# Section 1 — Definition and Fundamental Concepts
#
# A Dynamic Array is an indexed sequence that can increase its capacity when more elements
# are needed. A Static Array has a fixed number of slots; once all are occupied, storing
# another element requires a larger block. A Dynamic Array automates this process. Size n
# means the number of elements currently stored; capacity c means the number of allocated
# slots. For size 5 and capacity 8, three slots are available. The active sequence
# occupies indices 0 through n-1, even if some stored values are None. Inserting at a
# position shifts the elements at and after that position to the right; removal shifts
# later elements left. Random access remains constant time because an index still
# identifies a slot directly. Dynamic arrays are useful for collections of unknown final
# size.


from .static_array import StaticArray


# Section 2 — Implementations

# Implementation 1: Resizable Static Array
#
# This implementation uses StaticArray for the backing block and tracks size separately.
# When size equals capacity, it allocates max(1, 2*n) slots and copies the existing
# elements. This is called resizing. Copy from the end toward the insertion point when
# shifting right, so a value is not overwritten before being copied. Removal clears the
# former final reference, but does not reduce capacity. Let n be size before an operation,
# c the capacity, and p a valid position.
class DynamicArray:
    # Time Complexity: O(c+1)
    # Auxiliary Space Complexity: O(1) excluding retained block
    def __init__(self, capacity: int = 100):
        self._items = StaticArray(capacity)
        self.size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self.size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __getitem__(self, index: int):
        if not 0 <= index < self.size:
            raise IndexError("Invalid element index")
        return self._items[index]

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __setitem__(self, index: int, value):
        if not 0 <= index < self.size:
            raise IndexError("Invalid element index")
        self._items[index] = value

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(n+1) during resizing
    def _grow(self):
        new_items = StaticArray(max(1, self.size * 2))
        for i in range(self.size):
            new_items[i] = self._items[i]
        self._items = new_items

    # Time Complexity: O(1) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) during resizing
    def append(self, value):
        if self.size == len(self._items):
            self._grow()
        self._items[self.size] = value
        self.size += 1

    # Time Complexity: O(n-p+1) without growth, O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) during resizing
    def insert(self, value, position: int):
        if not 0 <= position <= self.size:
            raise IndexError("Invalid insertion position")
        if self.size == len(self._items):
            self._grow()
        for i in range(self.size, position, -1):
            self._items[i] = self._items[i - 1]
        self._items[position] = value
        self.size += 1

    # Time Complexity: O(n-p)
    # Auxiliary Space Complexity: O(1)
    def remove(self, position: int):
        value = self[position]
        for i in range(position, self.size - 1):
            self._items[i] = self._items[i + 1]
        self.size -= 1
        self._items[self.size] = None
        return value

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(1)
    def __iter__(self):
        for i in range(self.size):
            yield self._items[i]


# Complexity Analysis — Implementation 1: Resizable Static Array
#
# 1. __init__
# Time Complexity: O(c+1). Creates c initialized slots and sets size to zero.
# Auxiliary Space Complexity: O(1) excluding retained block. The allocated block is
# retained; only constant temporary state is needed.
#
# 2. __len__
# Time Complexity: O(1). Reads the size field.
# Auxiliary Space Complexity: O(1). No traversal or copy.
#
# 3. __getitem__
# Time Complexity: O(1). Validates against size and reads one slot.
# Auxiliary Space Complexity: O(1). Only a fixed number of references.
#
# 4. __setitem__
# Time Complexity: O(1). Validates the index and writes one slot.
# Auxiliary Space Complexity: O(1). No separate buffer.
#
# 5. _grow
# Time Complexity: O(n+1). Allocates approximately 2n initialized slots and copies n
# references.
# Auxiliary Space Complexity: O(n+1) during resizing. Old and new blocks coexist until
# replacement; the old block was full, so both are linear in n.
#
# 6. append
# Time Complexity: O(1) amortized, O(n+1) worst case. With room, writes one slot and
# increments size. Across N appends from empty, doubling copies 1+2+4+...+2^k<2^(k+1)=O(N)
# references in total; adding N ordinary writes gives O(N) total work, or O(1) amortized
# per append. A full block requires copying n values in a single call.
# Auxiliary Space Complexity: O(1) normally, O(n+1) during resizing. Ordinary writes need
# constant workspace; a grow holds two blocks temporarily.
#
# 7. insert
# Time Complexity: O(n-p+1) without growth, O(n+1) worst case. After optional growth,
# moves n-p elements one slot right, writes the value and increments size.
# Auxiliary Space Complexity: O(1) normally, O(n+1) during resizing. The backward loop
# uses one index; growth is the only linear temporary allocation.
#
# 8. remove
# Time Complexity: O(n-p). Reads the target, shifts n-p-1 later elements left, clears the
# last slot and decrements size.
# Auxiliary Space Complexity: O(1). A loop index and the removed reference suffice; this
# implementation does not shrink.
#
# 9. __iter__
# Time Complexity: O(n+1) to consume. Yields each active element once in index order.
# Auxiliary Space Complexity: O(1). Generator retains one index and a reference to the
# array, not a copy.
#
# Storage Space Complexity and Trade-offs
# O(c+1) retained storage, where c can reflect initial capacity or peak size rather than
# current n. Doubling trades unused slots and occasional copying for inexpensive append;
# direct indexing is efficient, but middle edits move many values.
