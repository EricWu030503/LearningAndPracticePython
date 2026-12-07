# Section 1 — d-ary Heap Definition
# A complete d-ary heap keeps up to d children per node. In a zero-based
# array the first child of i is d*i + 1, and the parent is (i-1)//d.
# Increasing d shortens upward paths but makes each downward step inspect
# more children. The array accepts any fixed degree d >= 2.
# Each parent obeys heap order against its children. Insertion and
# extraction extend or shrink the complete shape at the last position.
# Changing the arity tunes a priority queue's upward versus downward work.

from ._interface import Heap


# Section 2 — Array-Based d-ary Heap
# The array represents a breadth-first layout. Sift-up compares a parent
# at each level, while sift-down selects the smallest child before moving.
class DaryHeap(Heap):
    # Time O(1), auxiliary O(1).
    def __init__(self, degree: int = 4):
        if degree < 2:
            raise ValueError("Degree must be at least two")
        self.degree = degree
        self._values = []

    # Time O(1), auxiliary O(1).
    def size(self):
        return len(self._values)

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return not self._values

    # Time O(1), auxiliary O(1).
    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        return self._values[0]

    # Time O(1 + log_d n) amortized, O(n) on growth; auxiliary O(1), O(n) on growth.
    def insert(self, value):
        i = len(self._values)
        self._values.append(value)
        while i:
            parent = (i - 1) // self.degree
            if not value < self._values[parent]:
                break
            self._values[i] = self._values[parent]
            i = parent
        self._values[i] = value

    # Time O(min(n, d * (1 + log_d n))) amortized, O(n) on shrinking;
    # auxiliary O(1), O(n) on resizing.
    def extract(self):
        result = self.peek()
        value = self._values.pop()
        if self._values:
            i = 0
            while True:
                first = self.degree * i + 1
                if first >= len(self._values):
                    break
                smallest = first
                for child in range(first + 1, min(first + self.degree, len(self._values))):
                    if self._values[child] < self._values[smallest]:
                        smallest = child
                if not self._values[smallest] < value:
                    break
                self._values[i] = self._values[smallest]
                i = smallest
            self._values[i] = value
        return result


# Section 3 — Complexity Analysis
# A complete d-ary shape has logarithmic height in base d. Scanning up
# to d children per level trades a shorter upward path for more work on
# downward paths. This can favor workloads with more inserts than
# extractions. The stored array uses O(n) space. Sifting uses O(1) working
# space. A list resize can dominate an individual call.
