# Section 1 — ADT Definition
# A min-priority queue returns the entry with the lowest priority key.
# Insertion accepts a priority and a payload, peek reads the next entry,
# and removal consumes it. Equal priorities here leave in insertion order.
# Scheduling, event simulation and shortest-path frontiers use this order.
# Unsorted tables, sorted tables and heaps trade insertion against removal.

from abc import ABC, abstractmethod

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Heap.binary_heap import ArrayBinaryHeap


# Section 2 — Abstract Interface
class PriorityQueue(ABC):
    @abstractmethod
    def __len__(self) -> int:
        """Return the number of entries."""

    @abstractmethod
    def add(self, priority, value):
        """Insert a payload with a priority from a consistent total order."""

    @abstractmethod
    def min(self):
        """Read the minimum (priority, value) or raise IndexError."""

    @abstractmethod
    def remove_min(self):
        """Remove and return the minimum (priority, value) or raise IndexError."""


# Section 3 — Implementations
class _Entry:
    # Time O(1), auxiliary O(1).
    def __init__(self, priority, value, order: int):
        self.priority = priority
        self.value = value
        self.order = order

    # Time O(1) assuming constant-cost priority comparisons, auxiliary O(1).
    def __lt__(self, other):
        if self.priority < other.priority:
            return True
        if other.priority < self.priority:
            return False
        return self.order < other.order

    # Time O(1), auxiliary O(1), excluding the returned pair.
    def pair(self):
        return self.priority, self.value


class _ArrayPriorityQueue(PriorityQueue):
    # Time O(1) at default capacity, auxiliary O(1).
    def __init__(self):
        self._data = DynamicArray()
        self._order = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._data)

    # Time O(1), auxiliary O(1).
    def _entry(self, priority, value):
        entry = _Entry(priority, value, self._order)
        self._order += 1
        return entry


class UnsortedPriorityQueue(_ArrayPriorityQueue):
    # Time O(1) amortized, O(n) on growth; auxiliary O(1), O(n) on growth.
    def add(self, priority, value):
        self._data.append(self._entry(priority, value))

    # Time O(n), auxiliary O(1).
    def _minimum_index(self):
        if not len(self):
            raise IndexError("Priority queue is empty")
        smallest = 0
        for i in range(1, len(self)):
            if self._data[i] < self._data[smallest]:
                smallest = i
        return smallest

    # Time O(n), auxiliary O(1).
    def min(self):
        return self._data[self._minimum_index()].pair()

    # Time O(n), auxiliary O(1).
    def remove_min(self):
        i = self._minimum_index()
        last = self._data.remove(len(self) - 1)
        if i == len(self):
            return last.pair()
        result = self._data[i]
        self._data[i] = last
        return result.pair()


class SortedPriorityQueue(_ArrayPriorityQueue):
    # Time O(n) worst; auxiliary O(1), O(n) on growth.
    def add(self, priority, value):
        entry = self._entry(priority, value)
        # Descending order puts the minimum at the removable tail.
        low, high = 0, len(self)
        while low < high:
            middle = (low + high) // 2
            if entry < self._data[middle]:
                low = middle + 1
            else:
                high = middle
        self._data.insert(entry, low)

    # Time O(1), auxiliary O(1).
    def min(self):
        return self._data[len(self) - 1].pair()

    # Time O(1), auxiliary O(1).
    def remove_min(self):
        return self._data.remove(len(self) - 1).pair()


class HeapPriorityQueue(PriorityQueue):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = ArrayBinaryHeap()
        self._order = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._data.size()

    # Time O(log(n + 1)) amortized, O(n) on growth; auxiliary O(1), O(n) on growth.
    def add(self, priority, value):
        self._data.insert(_Entry(priority, value, self._order))
        self._order += 1

    # Time O(1), auxiliary O(1).
    def min(self):
        return self._data.peek().pair()

    # Time O(log n) amortized, O(n) on shrinking; auxiliary O(log n), O(n) on resizing.
    def remove_min(self):
        return self._data.extract().pair()


# Section 4 — Complexity Analysis
# The unsorted queue appends cheaply but scans every entry for the minimum.
# Swapping the last entry into the vacated slot avoids a removal shift.
# The sorted queue binary-searches the insertion point but can shift O(n)
# entries; reading or removing its last entry takes constant time. Both use
# O(c) array slots, with c reflecting initial or peak capacity.
# In the heap, comparisons follow one root-to-leaf path of logarithmic
# height; array resizing can dominate individual calls. The min is always
# at index zero. Heap storage is O(n); extraction uses the recursive
# sift-down stack. The insertion counter makes tied priorities stable
# across all representations without comparing their payloads.
