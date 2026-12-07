# Section 1 — ADT Definition and Fundamental Concepts
#
# A Queue is an ADT with First-In, First-Out behavior (FIFO): the earliest remaining item
# leaves first. A real-world waiting line is an analogy. Enqueue A, B, C; dequeue returns
# A, then B, then C. Enqueue adds at rear, dequeue removes and returns front, peek reads
# front without removal, is_empty tests whether queue contains no items. A bounded queue
# may reject enqueue when full; dequeue or peek on empty raises an error. Queues are used
# for scheduling, buffering and breadth-first search, which visits nodes in order of
# discovery. A queue should avoid shifting all remaining elements each time the front
# leaves. Circular arrays, linked endpoints and two stacks are alternative implementations
# of the same FIFO behavior.


from abc import ABC, abstractmethod

from ADT.stack import LinkedStack
from Data_Structure_Family.Array.circular_buffer import CircularBuffer
from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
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

# Implementation 1: Fixed-capacity Circular Array-based Queue
#
# CircularBuffer stores c slots and uses modulo capacity to wrap front/rear indices.
# Enqueue appends at rear; dequeue pops from front; peek reads front. Logical sequence can
# wrap through slot zero, so deletion never shifts the rest. Fixed capacity is part of
# this implementation, not required by the abstract Queue.
class CircularArrayQueue(Queue):
    # Time Complexity: O(c+1)
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int):
        self._data = CircularBuffer(capacity)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def enqueue(self, element):
        self._data.append(element)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def dequeue(self):
        return self._data.pop_left()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        return self._data.first()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return len(self._data) == 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_full(self):
        return self._data.is_full()


# Complexity Analysis — Implementation 1: Fixed-capacity Circular Array-based Queue
#
# 1. __init__
# Time Complexity: O(c+1). Allocates circular buffer and metadata.
# Auxiliary Space Complexity: O(1) excluding retained slots. Backing array retained.
#
# 2. enqueue
# Time Complexity: O(1). Advances rear and writes one slot, after capacity check.
# Auxiliary Space Complexity: O(1). Fixed indices.
#
# 3. dequeue
# Time Complexity: O(1). Clears front slot and advances front.
# Auxiliary Space Complexity: O(1). Saves one value.
#
# 4. peek
# Time Complexity: O(1). Reads front slot.
# Auxiliary Space Complexity: O(1). Constant references.
#
# 5. is_empty
# Time Complexity: O(1). Compares maintained length with zero.
# Auxiliary Space Complexity: O(1). One scalar.
#
# 6. is_full
# Time Complexity: O(1). Compares size with capacity.
# Auxiliary Space Complexity: O(1). One scalar.
#
# Storage Space Complexity and Trade-offs
# O(c+1) slots. Efficient bounded FIFO without data shifts; capacity limits inserts.


# Implementation 2: Circular Doubly Linked List-based Queue
#
# Use the canonical circular DoublyLinkedList. Sentinel.next gives front and sentinel.prev
# gives rear. Enqueue appends at the last link, dequeue removes first. The queue grows as
# nodes are allocated. A sentinel is a dummy boundary node that remains even when empty.
class LinkedQueue(Queue):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = DoublyLinkedList()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def enqueue(self, element):
        self._data.add_last(element)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def dequeue(self):
        return self._data.remove_first()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        return self._data.get_first()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return self._data.size == 0


# Complexity Analysis — Implementation 2: Circular Doubly Linked List-based Queue
#
# 1. __init__
# Time Complexity: O(1). Creates an empty ring and sentinel.
# Auxiliary Space Complexity: O(1). Constant metadata.
#
# 2. enqueue
# Time Complexity: O(1). Splices new node at rear using direct links.
# Auxiliary Space Complexity: O(1). One retained node.
#
# 3. dequeue
# Time Complexity: O(1). Detaches front node by reconnecting neighbors.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 4. peek
# Time Complexity: O(1). Reads first data node.
# Auxiliary Space Complexity: O(1). One reference.
#
# 5. is_empty
# Time Complexity: O(1). Reads size and compares with zero.
# Auxiliary Space Complexity: O(1). One scalar.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes with two links each. Flexible capacity with per-node overhead.


# Implementation 3: Queue implemented using two Linked Stacks
#
# A Stack is LIFO: last pushed leaves first. Keep an incoming stack and outgoing stack.
# Enqueue pushes incoming. When outgoing is empty and a read/removal is requested, pop all
# incoming items and push them onto outgoing. This reverses their order. For A then B then
# C, incoming top is C; transfer pushes C, B, A, so outgoing top is A. Do not transfer
# while outgoing is nonempty: its items arrived earlier and must leave first. Each item
# moves from incoming to outgoing at most once. The transfer can be expensive in one call
# but cheap when averaged across many calls; this is amortized analysis. Let n be number
# of queue elements, k number transferred in a call.
class TwoStackQueue(Queue):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self.in_stack = LinkedStack()
        self.out_stack = LinkedStack()

    # Time Complexity: O(1) worst case
    # Auxiliary Space Complexity: O(1)
    def enqueue(self, element):
        self.in_stack.push(element)

    # Time Complexity: O(k+1) when transferring k, O(1) otherwise
    # Auxiliary Space Complexity: O(1) beyond live queue nodes
    def _fill_out_stack(self):
        if self.out_stack.empty():
            while not self.in_stack.empty():
                self.out_stack.push(self.in_stack.pop())

    # Time Complexity: O(1) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def dequeue(self):
        self._fill_out_stack()
        return self.out_stack.pop()

    # Time Complexity: O(1) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        self._fill_out_stack()
        return self.out_stack.top_element()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return self.in_stack.empty() and self.out_stack.empty()


# Complexity Analysis — Implementation 3: Queue implemented using two Linked Stacks
#
# 1. __init__
# Time Complexity: O(1). Creates two empty linked stacks.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 2. enqueue
# Time Complexity: O(1) worst case. Pushes exactly one incoming node.
# Auxiliary Space Complexity: O(1). New node retained.
#
# 3. _fill_out_stack
# Time Complexity: O(k+1) when transferring k, O(1) otherwise. Only transfers when
# outgoing empty; each transfer uses constant-time pop and push.
# Auxiliary Space Complexity: O(1) beyond live queue nodes. Holds one item at a time;
# replacement nodes belong to queue storage.
#
# 4. dequeue
# Time Complexity: O(1) amortized, O(n+1) worst case. Transfers only if needed then pops
# outgoing. Over N enqueued items, each is pushed incoming once, popped incoming/pushed
# outgoing at most once and popped outgoing at most once, so O(N) total work for their
# operations. One call may transfer n.
# Auxiliary Space Complexity: O(1). No temporary collection independent of the two stored
# stacks.
#
# 5. peek
# Time Complexity: O(1) amortized, O(n+1) worst case. Ensures outgoing has oldest item
# then reads its top. Repeated peeks do not retransfer existing outgoing items. Each
# item's transfer still charged once across sequence.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 6. is_empty
# Time Complexity: O(1). Tests emptiness of both stacks.
# Auxiliary Space Complexity: O(1). Two Boolean tests.
#
# Storage Space Complexity and Trade-offs
# O(n+1) live nodes across both stacks. No fixed capacity; operations are amortized
# constant time but one dequeue/peek can take linear time. Existing LinkedStack
# composition is retained.

ArrayQueue = CircularArrayQueue
DLListQueue = LinkedQueue
