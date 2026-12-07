# Section 1 — Definition and Fundamental Concepts
#
# A Segment Tree stores summaries of intervals in an indexed sequence. Motivation: if an
# array changes frequently, calculating a range sum by scanning the requested elements can
# cost O(n), while keeping all prefix sums would require many updates after changing one
# value. A segment tree divides the array into halves recursively. Leaves hold single
# values; each internal node holds the sum of its two child intervals. An interval [l,r)
# includes l but excludes r. Example: for [2,4,1,3], root sum is 10, its two children
# summarize [0,2) with 6 and [2,4) with 4. To sum [1,4), combine the disjoint intervals
# [1,2) and [2,4), giving 4+4=8. When a single value changes, only intervals containing it
# need recalculation. This implementation supports point replacement and range sum;
# segment trees more generally support associative aggregation, meaning (a op b) op c = a
# op (b op c), with a suitable identity value.


# Section 2 — Implementations

# Implementation 1: Power-of-two padded array of interval sums
#
# Let n be number of input values and B be the smallest power of two >=max(1,n). Array
# length 2B uses indices 1 through 2B-1; leaves at B+i represent original positions i and
# padded leaves are zero. For a parent at i, children are 2i and 2i+1. Build by filling
# leaves then summing parents in descending index order. Point update writes one leaf and
# recomputes ancestors. Range query starts with [B+start,B+stop). If left is odd, include
# its node and move left one right; if right is odd, move right one left and include it.
# These boundary nodes cannot be merged with a neighboring node inside the range at the
# current level. Divide both endpoints by two to handle the remaining full parent
# intervals. Chosen intervals are disjoint and cover exactly the requested range. The loop
# stops when no interval remains.
class SegmentTree:
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(n+1) for temporary input snapshot, excluding retained tree
    def __init__(self, values):
        values = list(values)
        self.size = len(values)
        self._base = 1 << max(0, self.size - 1).bit_length()
        self._nodes = [0] * (2 * self._base)
        for i, value in enumerate(values, self._base):
            self._nodes[i] = value
        for i in range(self._base - 1, 0, -1):
            self._nodes[i] = self._nodes[2 * i] + self._nodes[2 * i + 1]

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(1)
    def update(self, i: int, value):
        if not 0 <= i < self.size:
            raise IndexError("Invalid element index")
        i += self._base
        self._nodes[i] = value
        while i > 1:
            i //= 2
            self._nodes[i] = self._nodes[2 * i] + self._nodes[2 * i + 1]

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(1)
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


# Complexity Analysis — Implementation 1: Power-of-two padded array of interval sums
#
# 1. __init__
# Time Complexity: O(n+1). Converts input to list, allocates 2B slots and fills B-1
# parents; for n>=1, n<=B<2n except equality at powers of two, so total linear.
# Auxiliary Space Complexity: O(n+1) for temporary input snapshot, excluding retained
# tree. Input snapshot is temporary; tree array is retained.
#
# 2. update
# Time Complexity: O(log(n+1)+1). Replaces one leaf then follows index //2 to root; at
# each step recomputes sum of two children.
# Auxiliary Space Complexity: O(1). Uses a fixed number of indices and values.
#
# 3. range_sum
# Time Complexity: O(log(n+1)+1). Consumes at most two boundary intervals per level and
# moves both endpoints upward, at most log2(B)+1 levels.
# Auxiliary Space Complexity: O(1). Two endpoints and a running sum; no output array.
#
# Storage Space Complexity and Trade-offs
# O(B)=O(n+1) retained slots. This variant does not store the original input separately
# after build. Efficient changing range sums at the cost of linear storage; unlike prefix
# sums, both update and query are logarithmic.
