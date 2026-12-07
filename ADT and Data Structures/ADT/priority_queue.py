# Section 1 — ADT Definition and Fundamental Concepts
#
# A Priority Queue is an ADT that retrieves elements according to priority instead of
# simply when they arrived. An entry contains a priority key used for ordering and a
# payload (the associated object to process). In a min-priority queue, the lowest key is
# served first; in a max-priority queue, the highest key is served first. The
# implementations in this file are min-priority queues. Example: insert priority 5 with
# task A, priority 2 with task B, priority 2 with task C; the next entry is B then C then
# A, because this project breaks equal priorities by insertion order. Stable tie handling
# means equal priority entries leave in arrival order. min() reads the next entry
# without removal, remove_min() consumes it, add() adds an entry, and __len__() returns
# the number of entries. Priority queues can be built from unsorted arrays,
# sorted arrays, or heaps. Unsorted arrays insert cheaply but require minimum search;
# sorted arrays maintain order on insert; binary heaps maintain just enough parent-child
# order to make both operations efficient. Applications include scheduling, event
# simulation and shortest-path algorithms.


from abc import ABC, abstractmethod

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Heap.binary_heap import ArrayBinaryHeap


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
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

# Implementation 1: Unsorted Dynamic Array-based Min Priority Queue
#
# A shared entry stores priority, insertion counter and payload; compare priority first,
# then counter to break ties, without comparing arbitrary payload objects. The counter
# increases on each insertion. The shared array base holds these entries in a
# DynamicArray. Unsorted insertion appends. To remove the minimum, scan for smallest
# entry, remove last slot and move that final entry into the removed entry's old slot if
# necessary; order does not matter, so no shift is required. Let n be entries and c
# retained array capacity. The shared _Entry and _ArrayPriorityQueue classes retain
# their existing methods; concrete classes reuse them.
class _Entry:
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, priority, value, order: int):
        self.priority = priority
        self.value = value
        self.order = order

    # Time Complexity: O(1) assuming constant-cost priority comparisons
    # Auxiliary Space Complexity: O(1)
    def __lt__(self, other):
        if self.priority < other.priority:
            return True
        if other.priority < self.priority:
            return False
        return self.order < other.order

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1) excluding returned pair
    def pair(self):
        return self.priority, self.value

class _ArrayPriorityQueue(PriorityQueue):
    # Time Complexity: O(1) at the fixed default capacity
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = DynamicArray()
        self._order = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return len(self._data)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _entry(self, priority, value):
        entry = _Entry(priority, value, self._order)
        self._order += 1
        return entry

class UnsortedPriorityQueue(_ArrayPriorityQueue):
    # Time Complexity: O(1) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on growth
    def add(self, priority, value):
        self._data.append(self._entry(priority, value))

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def _minimum_index(self):
        if not len(self):
            raise IndexError("Priority queue is empty")
        smallest = 0
        for i in range(1, len(self)):
            if self._data[i] < self._data[smallest]:
                smallest = i
        return smallest

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def min(self):
        return self._data[self._minimum_index()].pair()

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def remove_min(self):
        i = self._minimum_index()
        last = self._data.remove(len(self) - 1)
        if i == len(self):
            return last.pair()
        result = self._data[i]
        self._data[i] = last
        return result.pair()


# Complexity Analysis — Implementation 1: Unsorted Dynamic Array-based Min Priority Queue
#
# 1. __init__ (including inherited constructor)
# Time Complexity: O(1) at fixed default capacity. Initializes backing array and tie
# counter.
# Auxiliary Space Complexity: O(1). Constant initial storage.
#
# 2. _Entry.__init__
# Time Complexity: O(1). Stores priority, arrival counter and payload reference.
# Auxiliary Space Complexity: O(1). Fixed fields in retained entry.
#
# 3. _Entry.__lt__
# Time Complexity: O(1) assuming constant-cost priority comparisons. Compares priorities
# and, on ties, counters.
# Auxiliary Space Complexity: O(1). Does not compare or copy payload.
#
# 4. _entry (inherited)
# Time Complexity: O(1). Increments counter and constructs one entry.
# Auxiliary Space Complexity: O(1). One retained entry; constant metadata.
#
# 5. __len__
# Time Complexity: O(1). Reads backing array size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 6. add
# Time Complexity: O(1) amortized, O(n+1) worst case. Appends one entry, with occasional
# array doubling. Across N appends geometric copying totals O(N).
# Auxiliary Space Complexity: O(1) normally, O(n+1) on growth. Array resize may allocate
# temporary backing block.
#
# 7. _minimum_index
# Time Complexity: O(n+1). Scans all n entries and records best index.
# Auxiliary Space Complexity: O(1). One best index/reference.
#
# 8. min
# Time Complexity: O(n+1). Locates minimum and returns its priority/payload pair.
# Auxiliary Space Complexity: O(1). One returned pair, fixed scan state.
#
# 9. remove_min
# Time Complexity: O(n+1). Scans for minimum; removes final slot and moves last entry into
# gap. Search dominates constant edit.
# Auxiliary Space Complexity: O(1). Fixed references and returned pair.
#
# 10. _Entry.pair
# Time Complexity: O(1). Returns two stored references as a pair.
# Auxiliary Space Complexity: O(1) excluding the returned pair.
#
# Storage Space Complexity and Trade-offs
# O(c+1) slots plus one entry per live item. Unsorted representation favors insert-heavy
# workloads; minimum lookup/removal require full scan.


# Implementation 2: Sorted Dynamic Array-based Min Priority Queue
#
# Maintain entries in descending priority/tie order so the smallest (including earliest
# among ties) is at the tail. A binary search locates insertion position; inserting there
# may shift many existing entries. Peek and removal access the tail without a shift. Reuse
# shared entry/counter methods and storage class; preserve exact tie ordering. Let n be
# entries, c capacity.
class SortedPriorityQueue(_ArrayPriorityQueue):
    # Time Complexity: O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on growth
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

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def min(self):
        return self._data[len(self) - 1].pair()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def remove_min(self):
        return self._data.remove(len(self) - 1).pair()


# Complexity Analysis — Implementation 2: Sorted Dynamic Array-based Min Priority Queue
#
# 1. __init__ (inherited)
# Time Complexity: O(1) at fixed default capacity. Creates empty backing array and
# counter.
# Auxiliary Space Complexity: O(1). Constant initial retained slots.
#
# 2. _Entry.__init__
# Time Complexity: O(1). Stores priority, counter and payload in fixed fields.
# Auxiliary Space Complexity: O(1). The entry is retained; no payload copy.
#
# 3. _Entry.__lt__
# Time Complexity: O(1) assuming constant-cost priorities. Compares priority, then
# insertion counter if equal.
# Auxiliary Space Complexity: O(1). Only fixed references and comparison results.
#
# 4. _Entry.pair
# Time Complexity: O(1). Returns the two stored references as a pair.
# Auxiliary Space Complexity: O(1) excluding the returned pair.
#
# 5. _entry (inherited)
# Time Complexity: O(1). Builds one ordered entry and advances arrival counter.
# Auxiliary Space Complexity: O(1). Retained entry.
#
# 6. __len__
# Time Complexity: O(1). Reads stored size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 7. add
# Time Complexity: O(n+1) worst case. Binary-searches insertion point in O(log(n+1)+1),
# then moves suffix right. At most n existing entries shift.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on growth. Search and shift use
# indices; growth can allocate temporary array.
#
# 8. min
# Time Complexity: O(1). Reads last entry, which is minimum by invariant.
# Auxiliary Space Complexity: O(1). One returned pair.
#
# 9. remove_min
# Time Complexity: O(1). Removes last entry with no shift and returns pair.
# Auxiliary Space Complexity: O(1). Constant references.
#
# Storage Space Complexity and Trade-offs
# O(c+1) backing slots plus live entry objects. Sorting on insertion gives constant
# read/removal; compared with unsorted representation, it moves cost to insertion.


# Implementation 3: Array-based Binary Min Heap Priority Queue
#
# Compose the existing minimum-order ArrayBinaryHeap (or explicit ArrayMinBinaryHeap name
# after enhancement). Insert stores an entry ordered by priority and arrival counter. Heap
# invariant places the smallest entry at root; entry comparison avoids comparing payloads.
# Extract removes root and repairs order by choosing the smaller child recursively.
# Preserve minimum behavior when adding maximum-order heap variants. Let n be live
# entries.
class HeapPriorityQueue(PriorityQueue):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = ArrayBinaryHeap()
        self._order = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._data.size()

    # Time Complexity: O(log(n+1)+1) amortized, O(n+1) on resize
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on resize
    def add(self, priority, value):
        self._data.insert(_Entry(priority, value, self._order))
        self._order += 1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def min(self):
        return self._data.peek().pair()

    # Time Complexity: O(log(n+1)+1) amortized, O(n+1) on resize
    # Auxiliary Space Complexity: O(log(n+1)+1) normally, O(n+1) on resize
    def remove_min(self):
        return self._data.extract().pair()


# Complexity Analysis — Implementation 3: Array-based Binary Min Heap Priority Queue
#
# 1. __init__
# Time Complexity: O(1). Creates empty min heap and counter.
# Auxiliary Space Complexity: O(1). Constant initial storage.
#
# 2. _Entry.__init__
# Time Complexity: O(1). Stores priority, counter and payload in fixed fields.
# Auxiliary Space Complexity: O(1). The entry is retained; no payload copy.
#
# 3. _Entry.__lt__
# Time Complexity: O(1) assuming constant-cost priorities. Compares priority, then
# insertion counter if equal.
# Auxiliary Space Complexity: O(1). Only fixed references and comparison results.
#
# 4. _Entry.pair
# Time Complexity: O(1). Returns the two stored references as a pair.
# Auxiliary Space Complexity: O(1) excluding the returned pair.
#
# 5. __len__
# Time Complexity: O(1). Delegates to heap size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 6. add
# Time Complexity: O(log(n+1)+1) amortized, O(n+1) on resize. Appends entry then sifts up
# at most logarithmic height. List growth can copy references.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on resize. Iterative sift up constant
# workspace; resize may need array storage.
#
# 7. min
# Time Complexity: O(1). Reads minimum at heap root and exposes pair.
# Auxiliary Space Complexity: O(1). Fixed references and returned pair.
#
# 8. remove_min
# Time Complexity: O(log(n+1)+1) amortized, O(n+1) on resize. Extracts root, replaces with
# last and repairs one downward path.
# Auxiliary Space Complexity: O(log(n+1)+1) normally, O(n+1) on resize. Backend uses
# recursive sift-down stack; array resize may need temporary storage.
#
# Storage Space Complexity and Trade-offs
# O(n+1) heap array slots and live entries. This balances the insertion and removal costs,
# with stable priority ties. It is a min-priority queue even after Binary Heap gains a max
# mode.
