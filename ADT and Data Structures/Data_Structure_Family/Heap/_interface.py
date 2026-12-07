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
