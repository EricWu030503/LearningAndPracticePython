# Section 1 — Fenwick Tree Definition
# One-based index i stores the sum of the last i & -i values ending at i.
# Clearing the low bit walks disjoint prefix blocks; adding it walks
# ancestors containing an updated point. Public indexes are zero-based.
# A Fenwick tree supports point increments and prefix queries in its
# implicit indexing scheme. Subtracting two prefixes gives a range
# sum, which suits changing counts or cumulative frequencies.


# Section 2 — One-Based Partial Sum Array
# During construction each entry contributes to its next parent in
# index order. An update adds the low bit to move to its next covering
# block. A prefix query clears the low bit to consume a block.
class FenwickTree:
    # Time O(n + 1), auxiliary O(1) excluding the stored node array.
    def __init__(self, values):
        self._nodes = [0]
        self._nodes.extend(values)
        for i in range(1, len(self._nodes)):
            parent = i + (i & -i)
            if parent < len(self._nodes):
                self._nodes[parent] += self._nodes[i]

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._nodes) - 1

    # Time O(log n), auxiliary O(1).
    def add(self, i: int, delta):
        if not 0 <= i < len(self):
            raise IndexError("Invalid element index")
        i += 1
        while i <= len(self):
            self._nodes[i] += delta
            i += i & -i

    # Time O(log(n + 1)), auxiliary O(1).
    def prefix_sum(self, stop: int):
        if not 0 <= stop <= len(self):
            raise IndexError("Invalid prefix endpoint")
        total = 0
        while stop:
            total += self._nodes[stop]
            stop -= stop & -stop
        return total

    # Time O(log(n + 1)), auxiliary O(1).
    def range_sum(self, start: int, stop: int):
        if not 0 <= start <= stop <= len(self):
            raise IndexError("Invalid range")
        return self.prefix_sum(stop) - self.prefix_sum(start)


# Section 3 — Complexity Analysis
# The array has one slot per input plus a sentinel. Each index
# contributes to at most one parent during construction, taking
# O(n) time and total storage. A prefix clears one set bit per
# iteration. An update advances to progressively larger blocks.
# Both take logarithmic time and O(1) auxiliary space.
