# Section 1 — Segment Tree Definition
# Leaves encode individual values; each internal interval stores the sum
# of its two child intervals. Padding to a power of two keeps the indexing
# and layout of equal-sized levels explicit. Ranges are half-open.
# A query combines disjoint intervals from the tree, and point
# replacement repairs the summaries containing that position. Segment
# trees support range queries over changing sequences.


# Section 2 — Padded Array of Interval Sums
# Leaves start at a power-of-two offset. Parents are filled bottom-up
# by adding the values at their two child positions.
class SegmentTree:
    # Time O(n + 1), auxiliary O(n) for the input snapshot.
    def __init__(self, values):
        values = list(values)
        self.size = len(values)
        self._base = 1 << max(0, self.size - 1).bit_length()
        self._nodes = [0] * (2 * self._base)
        for i, value in enumerate(values, self._base):
            self._nodes[i] = value
        for i in range(self._base - 1, 0, -1):
            self._nodes[i] = self._nodes[2 * i] + self._nodes[2 * i + 1]

    # Time O(log n), auxiliary O(1).
    def update(self, i: int, value):
        if not 0 <= i < self.size:
            raise IndexError("Invalid element index")
        i += self._base
        self._nodes[i] = value
        while i > 1:
            i //= 2
            self._nodes[i] = self._nodes[2 * i] + self._nodes[2 * i + 1]

    # Time O(log(n + 1)), auxiliary O(1).
    def range_sum(self, start: int, stop: int):
        if not 0 <= start <= stop <= self.size:
            raise IndexError("Invalid range")
        left, right = start + self._base, stop + self._base
        total = 0
        while left < right:
            if left % 2:
                total += self._nodes[left]
                left += 1
            if right % 2:
                right -= 1
                total += self._nodes[right]
            left, right = left // 2, right // 2
        return total


# Section 3 — Complexity Analysis
# Power-of-two padding takes O(n) slots for nonempty input. Building
# processes each slot at most once for O(n) time. A point update
# visits one ancestor per level, and a range query consumes at most
# two boundary intervals per level. Both take logarithmic time
# and O(1) auxiliary space after construction.
