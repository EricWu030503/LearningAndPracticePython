# Section 1 — Definition and Fundamental Concepts
#
# A d-ary Heap generalizes a Binary Heap: every node may have up to d children, with d>=2.
# The complete shape fills levels left to right, and heap order compares every parent to
# every child. This implementation is a Min Heap. Increasing d reduces the number of
# levels, but during downward repair we must inspect more children to find the smallest.
# For a complete tree of height h, the number of possible nodes through level h is
# 1+d+...+d^h; thus height grows logarithmically in base d. For fixed n, larger d makes
# upward paths shorter. This may help a priority queue that inserts often and extracts
# less frequently.


from ._interface import Heap


# Section 2 — Implementations

# Implementation 1: Array-based d-ary Min Heap
#
# Store values level by level in one array. Children of zero-based i occupy positions
# d*i+1 through d*i+d, truncated at the array length. Parent is (i-1)//d for i>0. Insert
# appends and moves the new value toward root by comparisons with its parent. Extract
# moves the last value into the gap and chooses the smallest among up to d children at
# each level. The implementation moves values into gaps rather than necessarily swapping
# every pair. Let n be size, d the fixed selected degree, and h the maximum depth
# O(1+log_d(n+1)).
class DaryHeap(Heap):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, degree: int = 4):
        if degree < 2:
            raise ValueError("Degree must be at least two")
        self.degree = degree
        self._values = []

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def size(self):
        return len(self._values)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return not self._values

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        return self._values[0]

    # Time Complexity: O(h+1) amortized, O(n+1) worst case on resize
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on resize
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

    # Time Complexity: O(min(n+1,d*(h+1))) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on resize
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


# Complexity Analysis — Implementation 1: Array-based d-ary Min Heap
#
# 1. __init__
# Time Complexity: O(1). Validates degree and initializes empty storage.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 2. size
# Time Complexity: O(1). Reads array length.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. is_empty
# Time Complexity: O(1). Checks array emptiness.
# Auxiliary Space Complexity: O(1). One Boolean result.
#
# 4. peek
# Time Complexity: O(1). Reads minimum at root after empty check.
# Auxiliary Space Complexity: O(1). One value reference.
#
# 5. insert
# Time Complexity: O(h+1) amortized, O(n+1) worst case on resize. Appends then compares
# against at most one parent per level. List expansion occasionally copies the backing
# array.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on resize. Iterative indices and value
# reference; allocation can dominate.
#
# 6. extract
# Time Complexity: O(min(n+1,d*(h+1))) amortized, O(n+1) worst case. Pops last, then scans
# at most d children at each visited level and moves down one path; examined child groups
# are disjoint, so work is also bounded by n.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on resize. Tracks current value,
# position and best child; resize may need extra backing storage.
#
# Storage Space Complexity and Trade-offs
# O(n+1) array storage. With d fixed, insertion and extraction are logarithmic apart from
# resizing. When d varies, the difference between one parent comparison and up to d child
# comparisons per level matters.
