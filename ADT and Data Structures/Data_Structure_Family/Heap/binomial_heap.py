# Section 1 — Definition and Fundamental Concepts
#
# A Binomial Heap is a collection of heap-ordered trees, called a forest, designed to
# merge heaps efficiently. A binomial tree B_0 is one node. B_r is formed by linking two
# B_(r-1) trees: attach the root with larger value as a child of the smaller root. Rank r
# identifies this recursive size class; B_r has 2^r nodes and its root has one child tree
# of each rank 0 through r-1. Proof: B_0 has 1=2^0; linking doubles node count and adds a
# child of rank r-1. The heap contains at most one tree per rank, like the 1 bits of a
# binary integer. Example: 13=8+4+1 corresponds to ranks 3,2,0. Each tree satisfies
# minimum order, so the smallest value is among the roots. Meld combines two heaps;
# equal-rank trees can be linked repeatedly like carrying in binary addition. Insert is
# melding a single-node tree. Extract removes the smallest root, then reinserts its child
# trees. Unlike a binary heap, the forest need not have a complete single-tree shape.


from ._interface import Heap


# Section 2 — Implementations

# Implementation 1: Rank-indexed forest with first-child/next-sibling links
#
# The root array has at most one tree in each rank slot, with None for missing ranks. Each
# node stores its value, rank, first child and next sibling. A sibling is another child of
# the same parent. Linking equal-rank roots takes constant link changes and increases the
# winning root rank by one. _add_tree repeatedly handles occupied slots until an empty
# rank is found. Extract scans roots for the minimum, removes that tree's root and
# reinserts each child tree. Meld transfers the other heap's roots and empties it; inspect
# existing self-meld behavior and preserve it. Let n and m be sizes before meld;
# R=O(log(n+1)+1) is maximum number of rank slots, because a rank r tree needs 2^r nodes.
class BinomialHeap(Heap):
    class Node:
        # Time Complexity: O(1)
        # Auxiliary Space Complexity: O(1)
        def __init__(self, value):
            self.value = value
            self.rank = 0
            self.child = None
            self.sibling = None

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._roots = []
        self._size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def size(self):
        return self._size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return self._size == 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _link(a, b):
        if b.value < a.value:
            a, b = b, a
        b.sibling = a.child
        a.child = b
        a.rank += 1
        return a

    # Time Complexity: O(R) worst case
    # Auxiliary Space Complexity: O(R) on root-array growth, O(1) otherwise
    def _add_tree(self, node):
        while node.rank < len(self._roots) and self._roots[node.rank] is not None:
            other = self._roots[node.rank]
            self._roots[node.rank] = None
            node = self._link(node, other)
        if node.rank == len(self._roots):
            self._roots.append(node)
        else:
            self._roots[node.rank] = node

    # Time Complexity: O(R) worst case, O(1) amortized over insertions alone
    # Auxiliary Space Complexity: O(R) on root-array growth, O(1) otherwise
    def insert(self, value):
        self._add_tree(self.Node(value))
        self._size += 1

    # Time Complexity: O(R)
    # Auxiliary Space Complexity: O(1)
    def _minimum(self):
        smallest = None
        for root in self._roots:
            if root is not None and (smallest is None or root.value < smallest.value):
                smallest = root
        if smallest is None:
            raise IndexError("Heap is empty")
        return smallest

    # Time Complexity: O(R)
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        return self._minimum().value

    # Time Complexity: O(R)
    # Auxiliary Space Complexity: O(R) on root-array resize, O(1) otherwise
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

    # Time Complexity: O(log(n+m+1)+1)
    # Auxiliary Space Complexity: O(log(n+m+1)+1) on root-array growth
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


# Complexity Analysis — Implementation 1: Rank-indexed forest with
# first-child/next-sibling links
#
# 1. Node.__init__
# Time Complexity: O(1). Creates rank-zero tree with no child or sibling.
# Auxiliary Space Complexity: O(1). One retained node.
#
# 2. __init__
# Time Complexity: O(1). Initializes empty roots and size.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 3. size
# Time Complexity: O(1). Reads stored size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 4. is_empty
# Time Complexity: O(1). Tests size zero.
# Auxiliary Space Complexity: O(1). One Boolean.
#
# 5. _link
# Time Complexity: O(1). Compares two equal-rank roots, attaches one as a child and
# increments rank.
# Auxiliary Space Complexity: O(1). Fixed references; no traversal.
#
# 6. _add_tree
# Time Complexity: O(R) worst case. Each collision clears a rank and moves a carry to the
# next rank; cannot pass the maximum possible rank.
# Auxiliary Space Complexity: O(R) on root-array growth, O(1) otherwise. Uses a few
# references; root-array reallocation can require temporary space.
#
# 7. insert
# Time Complexity: O(R) worst case, O(1) amortized over insertions alone. Inserts B_0 and
# carries through occupied ranks. Across N consecutive inserts from empty, rank 0 links at
# most N/2 times, rank 1 at most N/4, etc.; total O(N) links. This is an amortized bound
# for the sequence, not constant worst-case time.
# Auxiliary Space Complexity: O(R) on root-array growth, O(1) otherwise. New node is
# retained, and the only scalable temporary allocation is root-array growth.
#
# 8. _minimum
# Time Complexity: O(R). Scans rank slots, compares nonempty roots and records the
# smallest.
# Auxiliary Space Complexity: O(1). One best root reference and iterator.
#
# 9. peek
# Time Complexity: O(R). Calls minimum scan because this implementation does not cache the
# minimum.
# Auxiliary Space Complexity: O(1). No copied forest.
#
# 10. extract
# Time Complexity: O(R). Scans roots, detaches minimum and feeds its at most R children
# into rank slots. Across these carries each link reduces root count by one, so O(R)
# trees/links are handled, not R independent full worst-case scans. Removes trailing empty
# slots.
# Auxiliary Space Complexity: O(R) on root-array resize, O(1) otherwise. Traverses child
# chain with fixed references; root array may resize.
#
# 11. meld
# Time Complexity: O(log(n+m+1)+1). Processes the other forest's logarithmically many rank
# slots. Total links are bounded by initial root count plus incoming roots because each
# link consumes one root.
# Auxiliary Space Complexity: O(log(n+m+1)+1) on root-array growth. Transfers existing
# nodes, with possible logarithmic temporary root-array storage.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes plus logarithmically many root slots. Fast merging and insertion sequences
# trade off against minimum lookup that scans roots. Ranks are structural, not numeric
# priorities.
