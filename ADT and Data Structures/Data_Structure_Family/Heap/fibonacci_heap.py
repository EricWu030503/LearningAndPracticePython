# Section 1 — Fibonacci Heap Definition
# A Fibonacci heap is a forest with heap-ordered parent-child links and
# a distinguished minimum root. It supports insert, peek, extract, meld
# and decrease-key. Delayed structural work makes it useful when a
# priority queue receives frequent priority decreases.

from ._interface import Heap


# Section 2 — Circular Root and Child Rings
# Heap-ordered trees occupy a circular doubly linked root list. Insertion
# and meld defer consolidation. Extraction promotes the minimum's children
# and links roots of equal degree. Decrease-key cuts an out-of-order node;
# a non-root losing its first child is marked, and a second loss cuts it.
class FibonacciHeap(Heap):
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, value):
            self.value = value
            self.parent = self.child = None
            self.left = self.right = self
            self.degree = 0
            self.marked = False
            self.active = True

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._min = None
        self._size = 0

    # Time O(1), auxiliary O(1).
    def size(self):
        return self._size

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return self._min is None

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _join(a, b):
        if a is None:
            return b
        if b is None:
            return a
        a.right.left, b.right.left = b, a
        a.right, b.right = b.right, a.right
        return a

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _detach(node):
        following = node.right if node.right is not node else None
        node.left.right = node.right
        node.right.left = node.left
        node.left = node.right = node
        return following

    # Time O(1), auxiliary O(1).
    def _add_root(self, node):
        self._join(node, self._min)
        if self._min is None or node.value < self._min.value:
            self._min = node

    # Time O(1), auxiliary O(1) excluding the retained node.
    def insert(self, value):
        node = self.Node(value)
        self._add_root(node)
        self._size += 1
        return node

    # Time O(1), auxiliary O(1).
    def peek(self):
        if self._min is None:
            raise IndexError("Heap is empty")
        return self._min.value

    # Time O(1), auxiliary O(1).
    def meld(self, other):
        """Move all nodes from another Fibonacci heap, including their handles."""
        if other is self:
            raise ValueError("Cannot meld a heap with itself")
        if other._min is not None:
            self._add_root(other._min)
        self._size += other._size
        other._min = None
        other._size = 0

    # Time O(r + log n) for r roots, auxiliary O(log n).
    def _consolidate(self, root):
        ranks = []
        while root is not None:
            node = root
            root = self._detach(node)
            while node.degree < len(ranks) and ranks[node.degree] is not None:
                other = ranks[node.degree]
                ranks[node.degree] = None
                if other.value < node.value:
                    node, other = other, node
                other.parent = node
                other.marked = False
                node.child = self._join(node.child, other)
                node.degree += 1
            while len(ranks) <= node.degree:
                ranks.append(None)
            ranks[node.degree] = node
        for node in ranks:
            if node is not None:
                self._add_root(node)

    # Time O(log(n + 1)) amortized, O(n) worst; auxiliary O(log(n + 1)).
    def extract(self):
        self.peek()
        smallest = self._min
        root = self._detach(smallest)
        child = smallest.child
        if child is not None:
            node = child
            while True:
                node.parent = None
                node.marked = False
                node = node.right
                if node is child:
                    break
        self._min = None
        self._consolidate(self._join(root, child))
        smallest.active = False
        smallest.child = None
        smallest.degree = 0
        self._size -= 1
        return smallest.value

    # Time O(1), auxiliary O(1).
    def _cut(self, node, parent):
        following = self._detach(node)
        if parent.child is node:
            parent.child = following
        parent.degree -= 1
        node.parent = None
        node.marked = False
        self._add_root(node)

    # Time O(1) amortized, O(n) worst; auxiliary O(1).
    def decrease_key(self, node, value):
        """Lower the value of a live handle returned by this heap's insert or meld."""
        if not node.active or node.value < value:
            raise ValueError("Expected a live handle and a nonincreasing value")
        changed = node
        node.value = value
        parent = node.parent
        if parent is not None and value < parent.value:
            self._cut(node, parent)
            node = parent
            while node.parent is not None:
                if not node.marked:
                    node.marked = True
                    break
                parent = node.parent
                self._cut(node, parent)
                node = parent
        if value < self._min.value:
            self._min = changed


# Section 3 — Complexity Analysis
# Fibonacci heaps store O(n) nodes; the child-loss rule gives a Fibonacci
# lower bound on subtree size by degree, so maximum degree is O(log n).
# With potential equal to roots plus twice marked nodes, consolidation
# pays for the root scan, and clearing marks pays for cascading cuts.
# Fibonacci heaps minimize amortized decrease-key work at the cost of
# extra pointer/mark storage and larger constants than simple array heaps.
