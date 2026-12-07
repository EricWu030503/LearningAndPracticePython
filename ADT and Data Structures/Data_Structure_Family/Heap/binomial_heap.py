# Section 1 — Binomial Heap Definition
# A binomial tree of rank r has 2**r nodes and one child of each smaller
# rank. The forest has at most one root per rank. Linking equal ranks
# attaches the larger root below the smaller, like a carry in binary addition.
# Heap order puts each tree's minimum at its root. Uniqueness of root
# ranks makes it possible to merge forests by carrying equal ranks, a
# useful operation for meldable priority queues.

from ._interface import Heap


# Section 2 — Rank-Indexed Forest
# The roots occupy rank-indexed slots. Each node stores its first child
# and next sibling. Removing the minimum root reinserts its child trees.
class BinomialHeap(Heap):
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, value):
            self.value = value
            self.rank = 0
            self.child = None
            self.sibling = None

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._roots = []
        self._size = 0

    # Time O(1), auxiliary O(1).
    def size(self):
        return self._size

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return self._size == 0

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _link(a, b):
        if b.value < a.value:
            a, b = b, a
        b.sibling = a.child
        a.child = b
        a.rank += 1
        return a

    # Time O(log(n + 1)) worst, auxiliary O(log(n + 1)) if the root array grows.
    def _add_tree(self, node):
        while node.rank < len(self._roots) and self._roots[node.rank] is not None:
            other = self._roots[node.rank]
            self._roots[node.rank] = None
            node = self._link(node, other)
        if node.rank == len(self._roots):
            self._roots.append(node)
        else:
            self._roots[node.rank] = node

    # Time O(log(n + 1)) worst, O(1) amortized over insertions on their own;
    # auxiliary O(log(n + 1)) if root-array storage moves.
    def insert(self, value):
        self._add_tree(self.Node(value))
        self._size += 1

    # Time O(log(n + 1)), auxiliary O(1).
    def _minimum(self):
        smallest = None
        for root in self._roots:
            if root is not None and (smallest is None or root.value < smallest.value):
                smallest = root
        if smallest is None:
            raise IndexError("Heap is empty")
        return smallest

    # Time O(log(n + 1)), auxiliary O(1).
    def peek(self):
        return self._minimum().value

    # Time O(log(n + 1)), auxiliary O(log(n + 1)) if the root array resizes.
    def extract(self):
        smallest = self._minimum()
        self._roots[smallest.rank] = None
        self._size -= 1
        node = smallest.child
        while node is not None:
            following = node.sibling
            node.sibling = None
            self._add_tree(node)
            node = following
        while self._roots and self._roots[-1] is None:
            self._roots.pop()
        return smallest.value

    # Time O(log(n + m + 1)), auxiliary O(log(n + m + 1)) on array growth.
    def meld(self, other):
        """Move all nodes from another binomial heap into this one."""
        if other is self:
            raise ValueError("Cannot meld a heap with itself")
        for root in other._roots:
            if root is not None:
                self._add_tree(root)
        self._size += other._size
        other._roots = []
        other._size = 0


# Section 3 — Complexity Analysis
# A binomial forest stores O(n) nodes. The number of links in insert, meld
# or extract is bounded by the ranks handled, since each link eliminates
# one root. Insert alone averages O(1) links by the binary-counter argument.
