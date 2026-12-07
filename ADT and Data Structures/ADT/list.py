# Section 1 — ADT Definition and Fundamental Concepts
#
# A List is an Abstract Data Type representing an ordered sequence of elements. An ADT
# specifies behavior rather than storage. Ordered here means each element has a position,
# not that values are sorted. Duplicate values are allowed. An index starts at zero. For
# [A,B,C], get(1) returns B, inserting X at position 1 produces [A,X,B,C], and removing
# the first returns A and leaves [X,B,C]. The list supports indexed lookup, insertion,
# front/back edits and iteration in sequence order. The abstract interface describes valid
# positions and empty-list errors; it does not promise the same complexity for all
# representations. A dynamic array stores slots with direct indexing; linked lists follow
# references between separately stored nodes. This difference determines operation costs.


from abc import ABC, abstractmethod
from typing import Iterator

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList
from Data_Structure_Family.Linked_List.singly_linked_list import SinglyLinkedList


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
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

# Shared list helpers delegate indexed and endpoint operations to the backing
# structure. Each concrete implementation describes the resulting costs.
class _StoredList(List):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._data.size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @property
    def size(self):
        return len(self)

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(1)
    def __iter__(self):
        return iter(self._data)

    # Time Complexity: O(n+1) ignoring formatting/output cost
    # Auxiliary Space Complexity: O(1)
    def print(self):
        for value in self:
            print(value, end=" ")
        print()

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def add_first(self, value):
        self.insert(value, 0)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def get_first(self):
        return self.get(0)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def get_last(self):
        return self.get(len(self) - 1)


# Implementation 1: Dynamic Array-based List
#
# The List delegates storage to DynamicArray. Size n counts active elements, c is backing
# capacity, p is an insertion position, i a valid element index. The shared _StoredList
# class implements size, iteration and convenience operations by calling the concrete
# storage or concrete list methods. ArrayList supports direct index access; front
# insertion/removal shifts the suffix (elements after that position); append may resize a
# full array. Preserve shared base code rather than copying these methods.
class ArrayList(_StoredList):
    # Time Complexity: O(c+1)
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int = 100):
        self._data = DynamicArray(capacity)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def get(self, index):
        return self._data[index]

    # Time Complexity: O(n-p+1) without growth, O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on growth
    def insert(self, value, position):
        self._data.insert(value, position)

    # Time Complexity: O(1) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on growth
    def add_last(self, value):
        self._data.append(value)

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def remove_first(self):
        return self._data.remove(0)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def remove_last(self):
        return self._data.remove(len(self) - 1)


# Complexity Analysis — Implementation 1: Dynamic Array-based List
#
# 1. __init__
# Time Complexity: O(c+1). Constructs a DynamicArray of initial capacity c.
# Auxiliary Space Complexity: O(1) excluding retained slots. Retained backing slots are
# not temporary memory.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads stored size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. size (inherited property)
# Time Complexity: O(1). Delegates to length.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 4. __iter__ (inherited)
# Time Complexity: O(n+1) to consume. Iterates active backing array slots.
# Auxiliary Space Complexity: O(1). Generator keeps index, not list copy.
#
# 5. print (inherited)
# Time Complexity: O(n+1) ignoring formatting/output cost. Prints each element once.
# Auxiliary Space Complexity: O(1). Streams values without collecting them.
#
# 6. get
# Time Complexity: O(1). Directly indexes backing array.
# Auxiliary Space Complexity: O(1). One reference.
#
# 7. insert
# Time Complexity: O(n-p+1) without growth, O(n+1) worst case. Moves n-p references to
# open a slot; full block grows by copying.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on growth. One loop index except for
# resizing.
#
# 8. add_first (inherited)
# Time Complexity: O(n+1). Calls insert at zero, shifting every active element.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on growth. Same as insertion.
#
# 9. add_last
# Time Complexity: O(1) amortized, O(n+1) worst case. Appends into next slot; doubling
# copies a geometric sum O(N) across N appends.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on growth. Temporary backing array
# only on growth.
#
# 10. get_first (inherited)
# Time Complexity: O(1). Reads index zero.
# Auxiliary Space Complexity: O(1). No traversal.
#
# 11. get_last (inherited)
# Time Complexity: O(1). Computes n-1 and reads that index.
# Auxiliary Space Complexity: O(1). No traversal.
#
# 12. remove_first
# Time Complexity: O(n+1). Removes index zero and shifts later elements left.
# Auxiliary Space Complexity: O(1). Fixed index/reference state; no shrink.
#
# 13. remove_last
# Time Complexity: O(1). Removes n-1, so no later values shift.
# Auxiliary Space Complexity: O(1). Clears one slot.
#
# Storage Space Complexity and Trade-offs
# O(c+1) backing slots, where c may reflect historical peak size. Favor repeated indexed
# reads and end appends, not repeated front shifts.

class _LinkedList(_StoredList):
    # Time Complexity: O(1) at the fixed default capacity
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = self._storage_type()

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def get(self, index):
        return self._data.get(index)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def insert(self, value, position):
        self._data.insert(value, position)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def add_first(self, value):
        self._data.add_first(value)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def add_last(self, value):
        self._data.add_last(value)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def get_last(self):
        return self._data.get_last()

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def remove_first(self):
        return self._data.remove_first()

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def remove_last(self):
        return self._data.remove_last()


# Implementation 2: Singly Linked List-based List
#
# Delegate to the sentinel-based SinglyLinkedList. A sentinel is a dummy node preceding
# the first data node. Each node has a next link; there is no tail pointer. The shared
# _LinkedList class delegates the concrete methods to its selected storage type. A link
# change is constant work once its predecessor is known, but indexed and back operations
# require traversing forward links. Let n be size, i an element index and p insertion
# position.
class SinglyLinkedListList(_LinkedList):
    _storage_type = SinglyLinkedList


# Complexity Analysis — Implementation 2: Singly Linked List-based List
#
# 1. __init__ (inherited)
# Time Complexity: O(1). Creates empty sentinel-based storage.
# Auxiliary Space Complexity: O(1). Constant retained metadata.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads maintained size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. size (inherited property)
# Time Complexity: O(1). Delegates to length.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 4. __iter__ (inherited)
# Time Complexity: O(n+1) to consume. Follows next links and yields each item.
# Auxiliary Space Complexity: O(1). One current node.
#
# 5. print (inherited)
# Time Complexity: O(n+1) ignoring formatting/output cost. Streams each item.
# Auxiliary Space Complexity: O(1). No collected copy.
#
# 6. get (inherited)
# Time Complexity: O(i+1), O(n) worst case for n>=1. Walks from sentinel to requested
# position.
# Auxiliary Space Complexity: O(1). One traversal reference.
#
# 7. insert (inherited)
# Time Complexity: O(p+1). Finds predecessor then splices a new node.
# Auxiliary Space Complexity: O(1). New node retained; traversal uses constant references.
#
# 8. add_first (inherited)
# Time Complexity: O(1). Directly updates sentinel.next.
# Auxiliary Space Complexity: O(1). One retained node, constant workspace.
#
# 9. add_last (inherited)
# Time Complexity: O(n+1). Finds last node by traversing because no tail is stored.
# Auxiliary Space Complexity: O(1). Reuses one pointer.
#
# 10. get_first (inherited)
# Time Complexity: O(1). Reads first data node.
# Auxiliary Space Complexity: O(1). Fixed state.
#
# 11. get_last (inherited)
# Time Complexity: O(n+1). Walks to node without successor.
# Auxiliary Space Complexity: O(1). One pointer.
#
# 12. remove_first (inherited)
# Time Complexity: O(1). Bypasses first node.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 13. remove_last (inherited)
# Time Complexity: O(n+1). Locates predecessor of tail and detaches tail.
# Auxiliary Space Complexity: O(1). Constant traversal state.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes and one next link per node. Efficient front edits; slower indexed and back
# operations because this exact backend has no tail pointer.


# Implementation 3: Doubly Linked List-based List
#
# Delegate to the circular sentinel DoublyLinkedList. The dummy sentinel links forward to
# first and backward to last. Every data node has next and prev references. Endpoint
# access and edits are direct; indexed lookup can start at the closer end. Let n be size,
# i an element index and p insertion position.
class DoublyLinkedListList(_LinkedList):
    _storage_type = DoublyLinkedList


# Complexity Analysis — Implementation 3: Doubly Linked List-based List
#
# 1. __init__ (inherited)
# Time Complexity: O(1). Creates one self-linked sentinel.
# Auxiliary Space Complexity: O(1). Constant metadata.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads size counter.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. size (inherited property)
# Time Complexity: O(1). Returns length.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 4. __iter__ (inherited)
# Time Complexity: O(n+1) to consume. Follows next links until sentinel.
# Auxiliary Space Complexity: O(1). One current node.
#
# 5. print (inherited)
# Time Complexity: O(n+1) ignoring formatting/output cost. Streams one item per node.
# Auxiliary Space Complexity: O(1). No list copy.
#
# 6. get (inherited)
# Time Complexity: O(min(i+1,n-i)). Walks from nearer endpoint to requested index.
# Auxiliary Space Complexity: O(1). One traversal reference.
#
# 7. insert (inherited)
# Time Complexity: O(min(p+1,n-p+1)). Locates successor then reconnects neighboring links.
# Auxiliary Space Complexity: O(1). Retained node plus constant temporary references.
#
# 8. add_first (inherited)
# Time Complexity: O(1). Splices between sentinel and first.
# Auxiliary Space Complexity: O(1). Constant number of link changes.
#
# 9. add_last (inherited)
# Time Complexity: O(1). Splices between last and sentinel.
# Auxiliary Space Complexity: O(1). Constant link changes.
#
# 10. get_first (inherited)
# Time Complexity: O(1). Reads sentinel.next.
# Auxiliary Space Complexity: O(1). One reference.
#
# 11. get_last (inherited)
# Time Complexity: O(1). Reads sentinel.prev.
# Auxiliary Space Complexity: O(1). One reference.
#
# 12. remove_first (inherited)
# Time Complexity: O(1). Reconnects first node's neighbors.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 13. remove_last (inherited)
# Time Complexity: O(1). Reconnects last node's neighbors.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes with two links each. Both endpoints are constant-time; indexed lookup still
# requires walking links. Compared with array, extra link storage trades for no suffix
# shifts after reaching a position.

SLList = SinglyLinkedListList
DLList = DoublyLinkedListList
