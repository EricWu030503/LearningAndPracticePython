# Shared heap interface: insert adds an ordered value; extract removes and returns the
# extreme; peek reads it without removal; size returns the number stored; is_empty tests
# whether that number is zero. The selected heap order determines whether the extreme is a
# minimum or a maximum. A concrete implementation defines the operation costs and
# empty-heap errors. Abstract methods specify behavior only, not a storage representation
# or complexity guarantee. Preserve their existing contracts.


"""Shared operation contract for heap implementations."""

from abc import ABC, abstractmethod

class Heap(ABC):
    @abstractmethod
    def insert(self, value):
        pass  # Insert a value into the heap

    @abstractmethod
    def extract(self):
        pass  # Extract the root (max/min) element

    @abstractmethod
    def peek(self):
        pass  # Peek at the root element without removing it

    @abstractmethod
    def size(self):
        pass  # Return the number of elements in the heap

    @abstractmethod
    def is_empty(self):
        pass  # Check if the heap is empty
