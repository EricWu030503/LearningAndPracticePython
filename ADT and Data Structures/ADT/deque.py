# Section 1 — ADT Definition and Fundamental Concepts
#
# A Deque (double-ended queue, pronounced deck) is an ADT that supports insertion, reading
# and removal at both front and rear. Unlike a Queue which removes only from front or a
# Stack which edits only one top, a Deque exposes both ends. For [A,B], append_left(X)
# gives [X,A,B], append(Y) gives [X,A,B,Y], pop_left() returns X and pop() returns Y.
# first/last read without removal. Length counts live items. It can implement either FIFO
# or LIFO behavior and supports algorithms such as sliding windows, where items entering
# and leaving a window are processed at opposite ends. A fixed circular buffer or doubly
# linked ring gives direct endpoint access.


from abc import ABC, abstractmethod

from Data_Structure_Family.Array.circular_buffer import CircularBuffer
from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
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

# Implementation 1: Fixed-capacity Circular Array-based Deque
#
# Compose CircularBuffer; let c be fixed capacity. Front/rear indices wrap modulo c, and
# size determines fullness. Each endpoint operation changes one slot and a constant number
# of metadata fields. No shift of the other elements is needed.
class CircularArrayDeque(Deque):
    # Time Complexity: O(c+1)
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int):
        self._data = CircularBuffer(capacity)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return len(self._data)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def append_left(self, element):
        self._data.append_left(element)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def append(self, element):
        self._data.append(element)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop_left(self):
        return self._data.pop_left()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop(self):
        return self._data.pop()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def first(self):
        return self._data.first()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def last(self):
        return self._data.last()


# Complexity Analysis — Implementation 1: Fixed-capacity Circular Array-based Deque
#
# 1. __init__
# Time Complexity: O(c+1). Constructs buffer of c slots.
# Auxiliary Space Complexity: O(1) excluding retained slots. Retained array only.
#
# 2. __len__
# Time Complexity: O(1). Reads buffer size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. append_left
# Time Complexity: O(1). Moves front backward and writes one slot.
# Auxiliary Space Complexity: O(1). Fixed indices.
#
# 4. append
# Time Complexity: O(1). Moves rear forward and writes one slot.
# Auxiliary Space Complexity: O(1). Fixed indices.
#
# 5. pop_left
# Time Complexity: O(1). Reads and clears front, advances index.
# Auxiliary Space Complexity: O(1). One returned reference.
#
# 6. pop
# Time Complexity: O(1). Reads and clears rear, moves index backward.
# Auxiliary Space Complexity: O(1). One returned reference.
#
# 7. first
# Time Complexity: O(1). Reads front after checking nonempty.
# Auxiliary Space Complexity: O(1). One reference.
#
# 8. last
# Time Complexity: O(1). Reads rear after checking nonempty.
# Auxiliary Space Complexity: O(1). One reference.
#
# Storage Space Complexity and Trade-offs
# O(c+1) slots regardless of occupancy. Fixed maximum capacity is the main constraint.


# Implementation 2: Circular Doubly Linked List-based Deque
#
# Use DoublyLinkedList with sentinel holding first and last links. Each insertion creates
# one node and reconnects its two neighbors; removal bypasses one node. Both endpoints are
# known without traversal. Let n be current size.
class DoublyLinkedDeque(Deque):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = DoublyLinkedList()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._data.size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def append_left(self, element):
        self._data.add_first(element)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def append(self, element):
        self._data.add_last(element)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop_left(self):
        return self._data.remove_first()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop(self):
        return self._data.remove_last()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def first(self):
        return self._data.get_first()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def last(self):
        return self._data.get_last()


# Complexity Analysis — Implementation 2: Circular Doubly Linked List-based Deque
#
# 1. __init__
# Time Complexity: O(1). Creates empty sentinel ring.
# Auxiliary Space Complexity: O(1). Constant metadata.
#
# 2. __len__
# Time Complexity: O(1). Reads stored size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. append_left
# Time Complexity: O(1). Splices before first data node.
# Auxiliary Space Complexity: O(1). New node retained, fixed link state.
#
# 4. append
# Time Complexity: O(1). Splices after last data node.
# Auxiliary Space Complexity: O(1). New node retained.
#
# 5. pop_left
# Time Complexity: O(1). Removes first by changing neighboring links.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 6. pop
# Time Complexity: O(1). Removes last by changing neighboring links.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 7. first
# Time Complexity: O(1). Reads sentinel.next item.
# Auxiliary Space Complexity: O(1). One reference.
#
# 8. last
# Time Complexity: O(1). Reads sentinel.prev item.
# Auxiliary Space Complexity: O(1). One reference.
#
# Storage Space Complexity and Trade-offs
# O(n+1) linked nodes with two links each; unlike bounded array, grows incrementally.
