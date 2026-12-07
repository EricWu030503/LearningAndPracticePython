# Section 1 — Circular Buffer Definition
# A circular buffer treats a fixed block of slots as a ring. Its logical
# contents run from front to rear and may wrap. It supports reads and
# edits at both ends, which suits bounded queues and deques.

from .static_array import StaticArray


# Section 2 — Fixed Array with Wrapping Endpoints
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


# Section 3 — Complexity Analysis
# Capacity c costs O(c) initialization time and total storage. Endpoint
# operations take O(1) time and O(1) auxiliary space because wraparound
# changes only an index and a constant number of slots, without shifting
# the active sequence. Storage fits workloads with a known capacity limit.
