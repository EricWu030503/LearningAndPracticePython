# Section 1 — General Definition
# An array stores homogeneous slots addressable by integer offset. A Python list
# here supplies fixed blocks of reference slots, whose referenced objects can be
# anywhere in memory. Arrays support lists, stacks, heaps, and indexed tables.
# A static array fixes capacity; a dynamic array copies into a larger block.
# A circular buffer reuses slots at the front of a fixed block after removal.


# Section 2 — Static Array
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


# Section 3 — Dynamic Array
# The active prefix [0, size) contains elements, including any stored None.
# Insertion shifts backward to avoid overwriting a value before copying it.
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


# Section 4 — Circular Buffer
# Front and rear track the logical endpoints. Modulo wraps a position without
# moving any items, and size distinguishes full from empty.
class CircularBuffer:
    # Time O(c), auxiliary O(1) excluding the c output slots.
    def __init__(self, capacity: int):
        self._items = StaticArray(capacity)
        self.front = 0
        self.rear = -1
        self.size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self.size

    # Time O(1), auxiliary O(1).
    def is_full(self) -> bool:
        return self.size == len(self._items)

    # Time O(1), auxiliary O(1).
    def append(self, value):
        if self.is_full():
            raise OverflowError("Buffer is full")
        self.rear = (self.rear + 1) % len(self._items)
        self._items[self.rear] = value
        self.size += 1

    # Time O(1), auxiliary O(1).
    def append_left(self, value):
        if self.is_full():
            raise OverflowError("Buffer is full")
        self.front = (self.front - 1) % len(self._items)
        if not self.size:
            self.rear = self.front
        self._items[self.front] = value
        self.size += 1

    # Time O(1), auxiliary O(1).
    def first(self):
        if not self.size:
            raise IndexError("Buffer is empty")
        return self._items[self.front]

    # Time O(1), auxiliary O(1).
    def last(self):
        if not self.size:
            raise IndexError("Buffer is empty")
        return self._items[self.rear]

    # Time O(1), auxiliary O(1).
    def pop_left(self):
        value = self.first()
        self._items[self.front] = None
        self.front = (self.front + 1) % len(self._items)
        self.size -= 1
        return value

    # Time O(1), auxiliary O(1).
    def pop(self):
        value = self.last()
        self._items[self.rear] = None
        self.rear = (self.rear - 1) % len(self._items)
        self.size -= 1
        return value


# Section 5 — Complexity Analysis
# Static and circular arrays use O(c) total storage and touch a constant number
# of slots per access or endpoint operation. They suit known capacity limits.
# Dynamic arrays keep O(c) slots, where c reflects initial or peak size because
# removal does not shrink. Doubling copies 1 + 2 + 4 + ... = O(n) elements
# across n appends from an empty array. A growing append still takes O(n) time
# and temporary space. Insertion/removal in the middle shifts the suffix.
