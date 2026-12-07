# Section 1 — ADT Definition
# A stack is a last-in, first-out collection. Push adds at the top, pop
# removes the top, and peek reads it. Stacks support undo, expression
# evaluation, and depth-first traversal. An array uses its active suffix
# boundary for the top; a linked representation uses its head. In practical
# Python a list can serve as a stack with append(), pop(), and [-1].

from abc import ABC, abstractmethod

from Data_Structure_Family.Array.static_array import StaticArray
from Data_Structure_Family.Linked_List.singly_linked_list import HeadLinkedChain


# Section 2 — Abstract Interface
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
class ArrayStack(Stack):
    # Time O(c), auxiliary O(1) excluding c output slots.
    def __init__(self, capacity: int):
        self.stack = StaticArray(capacity, fill=0)
        self.top = -1

    # Time O(1), auxiliary O(1).
    def empty(self):
        return self.top == -1

    # Time O(1), auxiliary O(1).
    def push(self, element):
        if self.top == len(self.stack) - 1:
            raise OverflowError("Stack is full")
        self.top += 1
        self.stack[self.top] = element

    # Time O(1), auxiliary O(1).
    def top_element(self):
        if self.empty():
            raise IndexError("Stack is empty")
        return self.stack[self.top]

    # Time O(1), auxiliary O(1).
    def pop(self):
        element = self.top_element()
        self.stack[self.top] = None
        self.top -= 1
        return element


class LinkedStack(Stack):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = HeadLinkedChain()

    # Time O(1), auxiliary O(1).
    def empty(self):
        return self._data.empty()

    # Time O(1), auxiliary O(1).
    def push(self, element):
        self._data.add_first(element)

    # Time O(1), auxiliary O(1).
    def top_element(self):
        return self._data.get_first()

    # Time O(1), auxiliary O(1).
    def pop(self):
        return self._data.remove_first()


LinkedListStack = LinkedStack


# Section 4 — Complexity Analysis
# All operations touch one slot or node with O(1) workspace. The array
# allocates O(c) slots up front and releases a popped reference immediately.
# The chain allocates O(n) live nodes, each carrying a next link. A known
# capacity suits the array; the chain accommodates an unknown maximum.
