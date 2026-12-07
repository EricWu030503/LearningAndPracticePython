# Section 1 — ADT Definition
# A queue is first-in, first-out. Enqueue adds at the rear, dequeue removes
# from the front, and peek reads the next element to leave. Queues support
# scheduling, buffering, and breadth-first traversal. Circular arrays,
# linked endpoints, and pairs of LIFO stacks realize the same semantics.

from abc import ABC, abstractmethod

from ADT.stack import LinkedStack
from Data_Structure_Family.Array.circular_buffer import CircularBuffer
from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList


# Section 2 — Abstract Interface
class Queue(ABC):
    @abstractmethod
    def enqueue(self, element):
        """Append to the rear. A bounded queue may raise OverflowError."""

    @abstractmethod
    def dequeue(self):
        """Remove and return the front or raise IndexError if empty."""

    @abstractmethod
    def peek(self):
        """Read the front or raise IndexError if empty."""

    @abstractmethod
    def is_empty(self) -> bool:
        """Report whether the queue is empty."""


# Section 3 — Implementations
class CircularArrayQueue(Queue):
    # Time O(c), auxiliary O(1) excluding c output slots.
    def __init__(self, capacity: int):
        self._data = CircularBuffer(capacity)

    # Time O(1), auxiliary O(1).
    def enqueue(self, element):
        self._data.append(element)

    # Time O(1), auxiliary O(1).
    def dequeue(self):
        return self._data.pop_left()

    # Time O(1), auxiliary O(1).
    def peek(self):
        return self._data.first()

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return len(self._data) == 0

    # Time O(1), auxiliary O(1).
    def is_full(self):
        return self._data.is_full()


class LinkedQueue(Queue):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = DoublyLinkedList()

    # Time O(1), auxiliary O(1).
    def enqueue(self, element):
        self._data.add_last(element)

    # Time O(1), auxiliary O(1).
    def dequeue(self):
        return self._data.remove_first()

    # Time O(1), auxiliary O(1).
    def peek(self):
        return self._data.get_first()

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return self._data.size == 0


class TwoStackQueue(Queue):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.in_stack = LinkedStack()
        self.out_stack = LinkedStack()

    # Time O(1), auxiliary O(1) excluding one retained node.
    def enqueue(self, element):
        self.in_stack.push(element)

    # Time O(k) when transferring k entries, O(1) otherwise;
    # auxiliary O(1) excluding the queue's live nodes.
    def _fill_out_stack(self):
        if self.out_stack.empty():
            while not self.in_stack.empty():
                self.out_stack.push(self.in_stack.pop())

    # Time O(1) amortized, O(n) worst; auxiliary O(1).
    def dequeue(self):
        self._fill_out_stack()
        return self.out_stack.pop()

    # Time O(1) amortized, O(n) worst; auxiliary O(1).
    def peek(self):
        self._fill_out_stack()
        return self.out_stack.top_element()

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return self.in_stack.empty() and self.out_stack.empty()


ArrayQueue = CircularArrayQueue
DLListQueue = LinkedQueue


# Section 4 — Complexity Analysis
# CircularArrayQueue uses O(c) slots and wraps in O(1) with modulo; dequeuing
# clears the vacated slot. LinkedQueue uses O(n) nodes and adds or removes
# using the circular sentinel's endpoint links. Either has O(1) operations
# and workspace, with different capacity and per-element storage costs.
# TwoStackQueue stores O(n) live nodes. Transfer reverses the incoming order
# once when the outgoing stack empties. Charge each item one input push,
# one transfer and one output pop. Dequeue and peek are amortized O(1),
# though a transfer-heavy call can take O(n). Enqueue is worst-case O(1).
