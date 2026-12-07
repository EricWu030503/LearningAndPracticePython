# Section 1 — ADT Definition
# A list is an ordered sequence that allows duplicate values. An index denotes
# a position, independent of storage. Insertion adds a position, removal
# closes the gap, and iteration yields values in sequence order. Lists model
# schedules and ordered collections, often using arrays or linked nodes.

from abc import ABC, abstractmethod
from typing import Iterator

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList
from Data_Structure_Family.Linked_List.singly_linked_list import SinglyLinkedList


# Section 2 — Abstract Interface
class List(ABC):
    @abstractmethod
    def __len__(self) -> int:
        """Return the number of elements."""

    @abstractmethod
    def __iter__(self) -> Iterator:
        """Yield the elements in order."""

    @abstractmethod
    def get(self, index: int):
        """Return the element at a zero-based index or raise IndexError."""

    @abstractmethod
    def insert(self, value, position: int):
        """Insert at a position in [0, len(self)] or raise IndexError."""

    @abstractmethod
    def add_first(self, value):
        """Insert an element at the front."""

    @abstractmethod
    def add_last(self, value):
        """Insert an element at the rear."""

    @abstractmethod
    def get_first(self):
        """Read the front element or raise IndexError."""

    @abstractmethod
    def get_last(self):
        """Read the rear element or raise IndexError."""

    @abstractmethod
    def remove_first(self):
        """Remove and return the first element or raise IndexError."""

    @abstractmethod
    def remove_last(self):
        """Remove and return the last element or raise IndexError."""


# Section 3 — Implementations
class _StoredList(List):
    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._data.size

    # Time O(1), auxiliary O(1).
    @property
    def size(self):
        return len(self)

    # Time O(n) to consume, auxiliary O(1).
    def __iter__(self):
        return iter(self._data)

    # Time O(n) ignoring the cost of formatting values, auxiliary O(1).
    def print(self):
        for value in self:
            print(value, end=" ")
        print()

    # Time and auxiliary space as for insert at position zero.
    def add_first(self, value):
        self.insert(value, 0)

    # Time O(1), auxiliary O(1).
    def get_first(self):
        return self.get(0)

    # Time as for get at the last position, auxiliary O(1).
    def get_last(self):
        return self.get(len(self) - 1)


class ArrayList(_StoredList):
    # Time O(c), auxiliary O(1) excluding c output slots.
    def __init__(self, capacity: int = 100):
        self._data = DynamicArray(capacity)

    # Time O(1), auxiliary O(1).
    def get(self, index):
        return self._data[index]

    # Time O(n - position + 1), O(n) on growth;
    # auxiliary O(1), O(n) on growth.
    def insert(self, value, position):
        self._data.insert(value, position)

    # Time O(1) amortized, O(n) worst; auxiliary O(1), O(n) on growth.
    def add_last(self, value):
        self._data.append(value)

    # Time O(n), auxiliary O(1).
    def remove_first(self):
        return self._data.remove(0)

    # Time O(1), auxiliary O(1).
    def remove_last(self):
        return self._data.remove(len(self) - 1)


class _LinkedList(_StoredList):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = self._storage_type()

    # Time as for the backing list's indexed traversal, auxiliary O(1).
    def get(self, index):
        return self._data.get(index)

    # Time as for the backing list's indexed traversal, auxiliary O(1).
    def insert(self, value, position):
        self._data.insert(value, position)

    # Time O(1), auxiliary O(1).
    def add_first(self, value):
        self._data.add_first(value)

    # Time O(n) singly linked or O(1) doubly linked, auxiliary O(1).
    def add_last(self, value):
        self._data.add_last(value)

    # Time O(n) singly linked or O(1) doubly linked, auxiliary O(1).
    def get_last(self):
        return self._data.get_last()

    # Time O(1), auxiliary O(1).
    def remove_first(self):
        return self._data.remove_first()

    # Time O(n) singly linked or O(1) doubly linked, auxiliary O(1).
    def remove_last(self):
        return self._data.remove_last()


class SinglyLinkedListList(_LinkedList):
    _storage_type = SinglyLinkedList


class DoublyLinkedListList(_LinkedList):
    _storage_type = DoublyLinkedList


SLList = SinglyLinkedListList
DLList = DoublyLinkedListList


# Section 4 — Complexity Analysis
# ArrayList uses O(c) slots, reflecting its initial or peak size, and O(1)
# indexing. Front operations shift O(n) values. Back operations touch one slot
# except for doubling, whose aggregate copy cost yields amortized O(1) append.
# Linked storage uses O(n) nodes. Singly linked indexing and insert walk
# O(index + 1) nodes, and tail operations walk O(n). Doubly linked indexing
# and insertion walk from the nearer end, and endpoint edits touch O(1) links.
# Node allocation supports incremental growth, while array slots avoid the
# extra links and favor repeated random access.
