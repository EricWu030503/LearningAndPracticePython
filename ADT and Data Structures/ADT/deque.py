# Section 1 — ADT Definition
# A double-ended queue permits adding, reading and removing at either end.
# It can serve as a stack or a FIFO queue and supports sliding-window and
# scheduling algorithms. A circular array or doubly linked list can provide
# direct access to both endpoints.

from abc import ABC, abstractmethod

from Data_Structure_Family.Array.circular_buffer import CircularBuffer
from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList


# Section 2 — Abstract Interface
class Deque(ABC):
    @abstractmethod
    def __len__(self) -> int:
        """Return the number of elements."""

    @abstractmethod
    def append_left(self, element):
        """Add at the front. A bounded deque may raise OverflowError."""

    @abstractmethod
    def append(self, element):
        """Add at the rear. A bounded deque may raise OverflowError."""

    @abstractmethod
    def pop_left(self):
        """Remove and return the front or raise IndexError if empty."""

    @abstractmethod
    def pop(self):
        """Remove and return the rear or raise IndexError if empty."""

    @abstractmethod
    def first(self):
        """Read the front or raise IndexError if empty."""

    @abstractmethod
    def last(self):
        """Read the rear or raise IndexError if empty."""


# Section 3 — Implementations
class CircularArrayDeque(Deque):
    # Time O(c), auxiliary O(1) excluding c output slots.
    def __init__(self, capacity: int):
        self._data = CircularBuffer(capacity)

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._data)

    # Time O(1), auxiliary O(1).
    def append_left(self, element):
        self._data.append_left(element)

    # Time O(1), auxiliary O(1).
    def append(self, element):
        self._data.append(element)

    # Time O(1), auxiliary O(1).
    def pop_left(self):
        return self._data.pop_left()

    # Time O(1), auxiliary O(1).
    def pop(self):
        return self._data.pop()

    # Time O(1), auxiliary O(1).
    def first(self):
        return self._data.first()

    # Time O(1), auxiliary O(1).
    def last(self):
        return self._data.last()


class DoublyLinkedDeque(Deque):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = DoublyLinkedList()

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._data.size

    # Time O(1), auxiliary O(1).
    def append_left(self, element):
        self._data.add_first(element)

    # Time O(1), auxiliary O(1).
    def append(self, element):
        self._data.add_last(element)

    # Time O(1), auxiliary O(1).
    def pop_left(self):
        return self._data.remove_first()

    # Time O(1), auxiliary O(1).
    def pop(self):
        return self._data.remove_last()

    # Time O(1), auxiliary O(1).
    def first(self):
        return self._data.get_first()

    # Time O(1), auxiliary O(1).
    def last(self):
        return self._data.get_last()


# Section 4 — Complexity Analysis
# Both make constant-size edits to endpoint indices or links, giving O(1)
# time and workspace. The circular array reserves O(c) slots and suits
# bounded buffers. The linked variant allocates O(n) nodes as needed,
# trading two links per element for flexible capacity.
