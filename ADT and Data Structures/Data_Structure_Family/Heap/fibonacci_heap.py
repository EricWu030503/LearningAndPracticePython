# Section 1 — Definition and Fundamental Concepts
#
# Motivation: some algorithms repeatedly lower priorities (for example, update a tentative
# shortest distance). A Binary Heap may need logarithmic repair on every such update. A
# Fibonacci Heap aims for inexpensive insert, meld and decrease-key by postponing much of
# its structural work until extraction. A forest is a collection of rooted trees. Every
# tree obeys minimum order; a stored reference identifies the smallest root. Unlike a
# binomial heap, several roots may temporarily have the same degree. Degree counts a
# node's direct children. Consolidation means repeatedly linking roots of equal degree,
# making the larger-valued root a child of the smaller one, until degrees are distinct.
# Meld joins two forests. Decrease-key lowers an existing node's key, identified through a
# node handle (a direct reference returned by insert). If the new value is smaller than
# its parent's value, cut the node from its parent and make it a root. A mark records that
# a non-root node has already lost one child since it became a child. If it loses a second
# child, cut that node too; this can propagate upward, called a cascading cut. The rule
# limits how much a child subtree can shrink while it remains attached, which keeps
# maximum degree logarithmic even though individual tree height need not be logarithmic.
# Amortized analysis accounts for work postponed to future operations across a sequence
# rather than asserting every operation is cheap.


from ._interface import Heap


# Section 2 — Implementations

# Implementation 1: Circular doubly linked root and child rings
#
# Each node has value, parent, a reference to one child, left/right ring links, degree,
# marked and active fields. A ring is a circular doubly linked list: the last and first
# elements connect, permitting constant-time joining and detaching with known references.
# Each root has no parent and is unmarked. Insert adds a singleton root and updates the
# minimum. Meld joins root rings and selects the smaller minimum. Extract removes the
# minimum, promotes its children to roots, and consolidates with a degree-indexed
# temporary array. Decrease-key validates the handle and that the new value does not
# increase; if order is violated, cut and propagate the child-loss rule. Let n be node
# count, r roots passed into consolidation, D maximum degree. Assume constant-cost key
# comparisons. A node handle must obey the implementation's ownership/active contract; do
# not claim cross-heap validation that the code lacks.
# Why D is logarithmic: order a node's current children by when each was linked. When the
# j-th child was linked it had degree at least j-1; while it remains a child it may lose
# at most one child, hence its current degree is at least max(0,j-2). Minimum subtree
# sizes therefore satisfy a Fibonacci-style recurrence. With F_0=0, F_1=1, a node of
# degree d has at least F_(d+2) nodes by induction using the child-degree lower bounds.
# Fibonacci numbers grow exponentially: F_(k+2)>=2F_k for k>=1. Thus n>=F_(d+2) implies
# d=O(log(n+1)). This bounds the number of degree slots needed, not the actual height of
# every tree.
# Potential accounting: define t as number of roots and m as number of marked nodes.
# Potential Phi=t+2m measures postponed work; multiply it by a sufficiently large constant
# to cover link operations. Amortized cost is actual cost plus change in potential. Insert
# increases t by one. Meld adds forests' potential, without per-node work. Consolidation
# decreases root count by one per link, paying for processing many roots. During a cascade
# of k cuts, roots increase by k, and all but the initial cut remove marks, except
# possibly one final new mark. Thus change in potential is at most a constant minus k,
# paying for the cascade. Extract promotes O(D) children and leaves O(D) roots after
# consolidation; decrease of potential pays for the long root scan, leaving amortized
# O(D+1).
class FibonacciHeap(Heap):
    class Node:
        # Time Complexity: O(1)
        # Auxiliary Space Complexity: O(1)
        def __init__(self, value):
            self.value = value
            self.parent = self.child = None
            self.left = self.right = self
            self.degree = 0
            self.marked = False
            self.active = True

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._min = None
        self._size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def size(self):
        return self._size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return self._min is None

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _join(a, b):
        if a is None:
            return b
        if b is None:
            return a
        a.right.left, b.right.left = b, a
        a.right, b.right = b.right, a.right
        return a

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _detach(node):
        following = node.right if node.right is not node else None
        node.left.right = node.right
        node.right.left = node.left
        node.left = node.right = node
        return following

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _add_root(self, node):
        self._join(node, self._min)
        if self._min is None or node.value < self._min.value:
            self._min = node

    # Time Complexity: O(1) worst case and amortized
    # Auxiliary Space Complexity: O(1) excluding retained node
    def insert(self, value):
        node = self.Node(value)
        self._add_root(node)
        self._size += 1
        return node

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        if self._min is None:
            raise IndexError("Heap is empty")
        return self._min.value

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def meld(self, other):
        """Move all nodes from another Fibonacci heap, including their handles."""
        if other is self:
            raise ValueError("Cannot meld a heap with itself")
        if other._min is not None:
            self._add_root(other._min)
        self._size += other._size
        other._min = None
        other._size = 0

    # Time Complexity: O(r+D+1)
    # Auxiliary Space Complexity: O(D+1)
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

    # Time Complexity: O(log(n+1)+1) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(log(n+1)+1)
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

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _cut(self, node, parent):
        following = self._detach(node)
        if parent.child is node:
            parent.child = following
        parent.degree -= 1
        node.parent = None
        node.marked = False
        self._add_root(node)

    # Time Complexity: O(1) amortized, O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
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


# Complexity Analysis — Implementation 1: Circular doubly linked root and child rings
#
# 1. Node.__init__
# Time Complexity: O(1). Initializes fixed fields and self-linked singleton ring.
# Auxiliary Space Complexity: O(1). One retained node.
#
# 2. __init__
# Time Complexity: O(1). Sets empty minimum and size.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 3. size
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 4. is_empty
# Time Complexity: O(1). Tests minimum reference None.
# Auxiliary Space Complexity: O(1). Constant scalar state.
#
# 5. _join
# Time Complexity: O(1). Joins two rings by reconnecting their boundary neighbors, or
# returns nonempty ring.
# Auxiliary Space Complexity: O(1). Fixed references only.
#
# 6. _detach
# Time Complexity: O(1). Bypasses one known node and isolates it.
# Auxiliary Space Complexity: O(1). Fixed neighboring references.
#
# 7. _add_root
# Time Complexity: O(1). Makes node an unmarked root, joins ring and updates minimum if
# needed.
# Auxiliary Space Complexity: O(1). No traversal.
#
# 8. insert
# Time Complexity: O(1) worst case and amortized. Allocates singleton and joins root ring;
# potential increases by one.
# Auxiliary Space Complexity: O(1) excluding retained node. Constant temporary references,
# new node retained.
#
# 9. peek
# Time Complexity: O(1). Reads stored minimum after empty check.
# Auxiliary Space Complexity: O(1). One reference.
#
# 10. meld
# Time Complexity: O(1). Joins root rings, updates sizes and minimum, empties donor; no
# node-by-node traversal.
# Auxiliary Space Complexity: O(1). Fixed references. Donor's potential transfers with
# forest.
#
# 11. _consolidate
# Time Complexity: O(r+D+1). Processes r roots, linking equal degrees until each occupied
# slot is unique. At most r-1 links, plus scanning D+1 degree slots.
# Auxiliary Space Complexity: O(D+1). Stores one temporary root reference per degree.
#
# 12. extract
# Time Complexity: O(log(n+1)+1) amortized, O(n+1) worst case. Promotes minimum's O(D)
# children, removes root, consolidates remaining roots. Actual work can be linear if many
# roots; potential decrease pays for their links, leaving O(D+1) amortized.
# Auxiliary Space Complexity: O(log(n+1)+1). Temporary degree array of logarithmic length;
# walks rings with fixed references.
#
# 13. _cut
# Time Complexity: O(1). Detaches known node, updates parent's degree/child link and adds
# node as root.
# Auxiliary Space Complexity: O(1). Constant link changes.
#
# 14. decrease_key
# Time Complexity: O(1) amortized, O(n+1) worst case. Lowers value, cuts it if parent
# order fails, and walks marked ancestors until reaching root or marking a previously
# unmarked ancestor. At most n cuts; potential argument above pays for all but constant
# work. Updates minimum reference.
# Auxiliary Space Complexity: O(1). Iterative cascade reuses node and parent references;
# no recursion stack.
#
# Storage Space Complexity and Trade-offs
# O(n+1) retained nodes with fixed fields; temporary consolidation array O(log(n+1)+1).
# Fibonacci heaps have favorable amortized decrease-key and meld bounds but complex
# invariants, more pointers and larger constant factors than array heaps. These analyses
# assume valid handles and supported comparable keys.
