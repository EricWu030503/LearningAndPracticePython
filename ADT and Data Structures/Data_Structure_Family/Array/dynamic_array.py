# Section 1 — Dynamic Array Definition
# A dynamic array represents an indexed sequence in a growable block of
# slots. Its logical size can differ from the block's capacity. It supports
# random access and positional edits and is useful when a sequence grows
# past its initial capacity.

from .static_array import StaticArray


# Section 2 — Resizable Static Array
# The active prefix [0, size) contains elements, including any stored None.
# Insertion shifts backward to avoid overwriting a value before copying it.
# When full, the array copies into a block of twice the current size, with
# a one-slot minimum. Removal clears the vacated slot and retains capacity.
class DynamicArray:
    # Time O(c), auxiliary O(1) excluding the c output slots.
    def __init__(self, capacity: int = 100):
        self._items = StaticArray(capacity)
        self.size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self.size

    # Time O(1), auxiliary O(1).
    def __getitem__(self, index: int):
        if not 0 <= index < self.size:
            raise IndexError("Invalid element index")
        return self._items[index]

    # Time O(1), auxiliary O(1).
    def __setitem__(self, index: int, value):
        if not 0 <= index < self.size:
            raise IndexError("Invalid element index")
        self._items[index] = value

    # Time O(n), auxiliary O(n) during allocation and copying.
    def _grow(self):
        new_items = StaticArray(max(1, self.size * 2))
        for i in range(self.size):
            new_items[i] = self._items[i]
        self._items = new_items

    # Time O(1) amortized, O(n) worst; auxiliary O(1), O(n) on growth.
    def append(self, value):
        if self.size == len(self._items):
            self._grow()
        self._items[self.size] = value
        self.size += 1

    # Time O(n - position + 1) without growth, O(n) worst;
    # auxiliary O(1), O(n) on growth.
    def insert(self, value, position: int):
        if not 0 <= position <= self.size:
            raise IndexError("Invalid insertion position")
        if self.size == len(self._items):
            self._grow()
        for i in range(self.size, position, -1):
            self._items[i] = self._items[i - 1]
        self._items[position] = value
        self.size += 1

    # Time O(n - position), auxiliary O(1).
    def remove(self, position: int):
        value = self[position]
        for i in range(position, self.size - 1):
            self._items[i] = self._items[i + 1]
        self.size -= 1
        self._items[self.size] = None
        return value

    # Time O(n) to consume, auxiliary O(1).
    def __iter__(self):
        for i in range(self.size):
            yield self._items[i]


# Section 3 — Complexity Analysis
# Dynamic arrays keep O(c) slots, where c reflects initial or peak size because
# removal does not shrink. Doubling copies 1 + 2 + 4 + ... = O(n) elements
# across n appends from an empty array. A growing append still takes O(n) time
# and temporary space. Insertion/removal in the middle shifts the suffix.
