# Section 1 — Definition and Fundamental Concepts
#
# A Fenwick Tree (Binary Indexed Tree) stores selected partial sums so that both changing
# a value and querying cumulative totals are efficient. A prefix sum of length k is the
# sum of the first k values. A range sum [start,stop) equals
# prefix_sum(stop)-prefix_sum(start). Rather than store every prefix separately, Fenwick
# uses one-based internal indices. Define lowbit(i)=i & -i for positive i: this isolates
# the least significant 1 bit of the binary representation. For example, i=12 is binary
# 1100 and lowbit(12)=4. Entry i stores the sum of the block ending at i with length
# lowbit(i), namely one-based positions [i-lowbit(i)+1,i]. Thus entry 12 summarizes
# positions 9 through 12. To obtain a prefix, consume its final block and subtract
# lowbit(i) to move to the next uncovered block. To increment an original position, update
# its block and add lowbit(i) to reach the next larger covering block. This is a tree
# encoded by arithmetic rather than explicit child references. It is useful for changing
# counts, frequencies and range sums.


# Section 2 — Implementations

# Implementation 1: One-based partial-sum array
#
# The public input uses zero-based element indices and half-open ranges. Internal array
# begins with an unused zero slot. During linear construction, copy values to internal
# positions, then visit i in increasing order and add its accumulated block sum to parent
# i+lowbit(i) if that parent exists. At that point all smaller contributing blocks have
# already been processed. A point increment adds delta, not replaces the value; the caller
# can compute a difference if replacement is needed. A prefix query takes a count stop,
# not an included element index. For example prefix_sum(0)=0. Clearing the lowest set bit
# decomposes a prefix into disjoint blocks; adding it moves to a block whose length is at
# least twice as large. Assume unit-cost integer/index operations and numeric
# addition/subtraction; n is number of elements.
class FenwickTree:
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1) algorithm workspace excluding retained array; O(n+1) transient if list allocation moves
    def __init__(self, values):
        self._nodes = [0]
        self._nodes.extend(values)
        for i in range(1, len(self._nodes)):
            parent = i + (i & -i)
            if parent < len(self._nodes):
                self._nodes[parent] += self._nodes[i]

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return len(self._nodes) - 1

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(1)
    def add(self, i: int, delta):
        if not 0 <= i < len(self):
            raise IndexError("Invalid element index")
        i += 1
        while i <= len(self):
            self._nodes[i] += delta
            i += i & -i

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(1)
    def prefix_sum(self, stop: int):
        if not 0 <= stop <= len(self):
            raise IndexError("Invalid prefix endpoint")
        total = 0
        while stop:
            total += self._nodes[stop]
            stop -= stop & -stop
        return total

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(1)
    def range_sum(self, start: int, stop: int):
        if not 0 <= start <= stop <= len(self):
            raise IndexError("Invalid range")
        return self.prefix_sum(stop) - self.prefix_sum(start)


# Complexity Analysis — Implementation 1: One-based partial-sum array
#
# 1. __init__
# Time Complexity: O(n+1). Copies n values and contributes each internal entry to at most
# one parent. This is linear rather than performing n logarithmic updates.
# Auxiliary Space Complexity: O(1) algorithm workspace excluding retained array; O(n+1)
# transient if list allocation moves. No independent input snapshot; backing list
# allocation may temporarily move references.
#
# 2. __len__
# Time Complexity: O(1). Returns internal length minus unused slot.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. add
# Time Complexity: O(log(n+1)+1). Converts index to one-based and updates covering blocks.
# Adding lowbit increases the lowest-set-bit position, so there are at most
# logarithmically many iterations.
# Auxiliary Space Complexity: O(1). Reuses current index and delta.
#
# 4. prefix_sum
# Time Complexity: O(log(n+1)+1). Adds one block then clears the least significant set
# bit; the number of 1 bits is at most floor(log2(n))+1 for n>=1.
# Auxiliary Space Complexity: O(1). One index and running sum.
#
# 5. range_sum
# Time Complexity: O(log(n+1)+1). Validates bounds and subtracts two prefix sums; twice a
# logarithmic cost remains logarithmic.
# Auxiliary Space Complexity: O(1). Two scalar results, no extra array.
#
# Storage Space Complexity and Trade-offs
# O(n+1) slots. For sum queries it is typically more compact than a segment tree. Prefix
# subtraction requires an aggregate with an inverse; a segment tree can handle other
# associative operations that do not have such an inverse.
