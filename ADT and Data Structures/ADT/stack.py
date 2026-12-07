# Section 1 — ADT Definition and Fundamental Concepts
#
# A Stack is an ADT with Last-In, First-Out behavior (LIFO): the most recently added
# element is the first removed. Think of a pile of plates: add and remove at the top.
# Starting empty, push A, push B, push C; pop returns C, then B, then A. Push adds to the
# top, pop removes and returns top, top_element reads it without removal, empty reports
# whether any items remain. Reading/removing an empty stack raises an error. A bounded
# implementation can also reject insertion when full. Stacks support undo, matching
# parentheses, expression evaluation and depth-first search. The behavior does not require
# a particular storage representation. In ordinary Python a list can also act as a stack
# using append(), pop() and [-1].


from abc import ABC, abstractmethod

from Data_Structure_Family.Array.static_array import StaticArray
from Data_Structure_Family.Linked_List.singly_linked_list import HeadLinkedChain


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
class Stack(ABC):
    @abstractmethod
    def push(self, element):
        """Push an element. A bounded stack may raise OverflowError."""

    @abstractmethod
    def pop(self):
        """Remove and return the top, raising IndexError when empty."""

    @abstractmethod
    def top_element(self):
        """Return the top, raising IndexError when empty."""

    @abstractmethod
    def empty(self) -> bool:
        """Report whether the stack is empty."""


# Section 3 — Implementations

# Implementation 1: Fixed-capacity Static Array-based Stack
#
# Reserve c slots and track top as the index of the last active element; -1 means empty.
# Push increments top and writes its slot; pop reads, clears and decrements top. No active
# element is shifted. When top is c-1, reject another push. Let n be live items and c
# capacity.
class ArrayStack(Stack):
    # Time Complexity: O(c+1)
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int):
        self.stack = StaticArray(capacity, fill=0)
        self.top = -1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def empty(self):
        return self.top == -1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def push(self, element):
        if self.top == len(self.stack) - 1:
            raise OverflowError("Stack is full")
        self.top += 1
        self.stack[self.top] = element

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def top_element(self):
        if self.empty():
            raise IndexError("Stack is empty")
        return self.stack[self.top]

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop(self):
        element = self.top_element()
        self.stack[self.top] = None
        self.top -= 1
        return element


# Complexity Analysis — Implementation 1: Fixed-capacity Static Array-based Stack
#
# 1. __init__
# Time Complexity: O(c+1). Allocates and initializes c slots and top index.
# Auxiliary Space Complexity: O(1) excluding retained slots. Retained backing array only.
#
# 2. empty
# Time Complexity: O(1). Compares top to -1.
# Auxiliary Space Complexity: O(1). One scalar.
#
# 3. push
# Time Complexity: O(1). Checks full state, moves top and writes one slot.
# Auxiliary Space Complexity: O(1). No resize or shifting.
#
# 4. top_element
# Time Complexity: O(1). Checks empty and reads top slot.
# Auxiliary Space Complexity: O(1). One reference.
#
# 5. pop
# Time Complexity: O(1). Reads top, clears its reference and decrements top.
# Auxiliary Space Complexity: O(1). Saves one returned item.
#
# Storage Space Complexity and Trade-offs
# O(c+1) allocated slots even if n is smaller. A known upper size makes fixed allocation
# attractive; the stack cannot grow beyond capacity.


# Implementation 2: Head-only Singly Linked List-based Stack
#
# Use HeadLinkedChain, whose head is the most recently pushed element. Push creates a node
# before the old head; pop moves head to next; top reads head without deleting it. No tail
# or dummy node is needed. The underlying chain can grow one node at a time.
class LinkedStack(Stack):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = HeadLinkedChain()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def empty(self):
        return self._data.empty()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def push(self, element):
        self._data.add_first(element)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def top_element(self):
        return self._data.get_first()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop(self):
        return self._data.remove_first()


# Complexity Analysis — Implementation 2: Head-only Singly Linked List-based Stack
#
# 1. __init__
# Time Complexity: O(1). Creates an empty chain.
# Auxiliary Space Complexity: O(1). Fixed retained reference.
#
# 2. empty
# Time Complexity: O(1). Tests whether chain head is None.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 3. push
# Time Complexity: O(1). Adds one node at head.
# Auxiliary Space Complexity: O(1). Node becomes retained storage.
#
# 4. top_element
# Time Complexity: O(1). Reads head after empty check.
# Auxiliary Space Complexity: O(1). One reference.
#
# 5. pop
# Time Complexity: O(1). Removes head and returns its value.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes with one link each; no fixed capacity, but additional link per element.
# Both implementations satisfy LIFO.

LinkedListStack = LinkedStack
