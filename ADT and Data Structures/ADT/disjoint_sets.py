# Section 1 — ADT Definition and Fundamental Concepts
#
# Disjoint Sets, also called Union-Find, maintains a partition of a fixed universe of
# items. A partition divides items into groups such that every item belongs to exactly one
# group and groups do not overlap. In this implementation items are integers 0 through
# n-1. A representative is a selected identifier for a group; it may change when groups
# merge. Initially every item is alone. find(x) returns x's group representative,
# union(x,y) merges their groups if different and returns whether a merge occurred,
# connected(x,y) compares representatives. For example union(0,1) and union(1,2) make
# 0,1,2 connected. This ADT does not support splitting a group. It is useful for dynamic
# connectivity, image grouping and Kruskal's minimum spanning tree algorithm (which joins
# components without forming cycles). An array of labels or a forest of parent links can
# represent the partition.


from abc import ABC, abstractmethod


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
class DisjointSets(ABC):
    @abstractmethod
    def find(self, item: int) -> int:
        """Return the representative of an item in [0, n), or raise IndexError."""

    @abstractmethod
    def union(self, first: int, second: int) -> bool:
        """Merge the items' components, returning whether they were distinct."""

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def connected(self, first: int, second: int) -> bool:
        return self.find(first) == self.find(second)


# Section 3 — Implementations

# Implementation 1: Quick Find — component label array
#
# Store labels[i], initially i. All items in one component have equal label. Find reads
# label directly. To unite source and target components, replace every occurrence of
# source label by target label. Bounds use n universe size. The shared validation helpers
# reject negative sizes and invalid item indices.

# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
def _check_size(size: int):
    if size < 0:
        raise ValueError("Universe size must be nonnegative")


# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
def _check_item(item: int, size: int):
    if not 0 <= item < size:
        raise IndexError("Invalid item")

class QuickFind(DisjointSets):
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1) excluding retained labels
    def __init__(self, size: int):
        _check_size(size)
        self._labels = list(range(size))

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def find(self, item: int) -> int:
        _check_item(item, len(self._labels))
        return self._labels[item]

    # Time Complexity: O(1) if same group, O(n+1) if merging
    # Auxiliary Space Complexity: O(1)
    def union(self, first: int, second: int) -> bool:
        source, target = self.find(first), self.find(second)
        if source == target:
            return False
        for i, label in enumerate(self._labels):
            if label == source:
                self._labels[i] = target
        return True


# Complexity Analysis — Implementation 1: Quick Find — component label array
#
# 1. _check_size
# Time Complexity: O(1). Compares size with zero.
# Auxiliary Space Complexity: O(1). One scalar.
#
# 2. _check_item
# Time Complexity: O(1). Checks index in [0,n).
# Auxiliary Space Complexity: O(1). Fixed state.
#
# 3. __init__
# Time Complexity: O(n+1). Initializes n labels.
# Auxiliary Space Complexity: O(1) excluding retained labels. Retained array only.
#
# 4. find
# Time Complexity: O(1). Validates index and reads its label.
# Auxiliary Space Complexity: O(1). One integer.
#
# 5. union
# Time Complexity: O(1) if same group, O(n+1) if merging. Reads two labels; if unequal
# scans all labels and changes matching source.
# Auxiliary Space Complexity: O(1). Updates array in place with one index.
#
# 6. connected (inherited)
# Time Complexity: O(1). Calls find twice and compares labels.
# Auxiliary Space Complexity: O(1). Fixed scalar state.
#
# Storage Space Complexity and Trade-offs
# O(n+1) labels. Lookup is fast but merging distinct components scans the entire universe.


# Implementation 2: Quick Union — unbalanced parent forest
#
# Store parent[i], initially i. A root has parent[root]=root and serves as representative.
# Each component is a rooted tree; find follows parent links until a self-parent root.
# Union links one root to another root. Because roots belong to distinct components, this
# cannot create a cycle. Without a balance rule, repeatedly attaching one tree under
# another can create a chain. Let h be current maximum number of parent links on a path,
# at most n-1.
class QuickUnion(DisjointSets):
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1) excluding retained parent array
    def __init__(self, size: int):
        _check_size(size)
        self._parent = list(range(size))

    # Time Complexity: O(h+1), O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def find(self, item: int) -> int:
        _check_item(item, len(self._parent))
        while item != self._parent[item]:
            item = self._parent[item]
        return item

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _link(self, first: int, second: int):
        self._parent[first] = second

    # Time Complexity: O(h+1), O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def union(self, first: int, second: int) -> bool:
        a, b = self.find(first), self.find(second)
        if a == b:
            return False
        self._link(a, b)
        return True


# Complexity Analysis — Implementation 2: Quick Union — unbalanced parent forest
#
# 1. __init__
# Time Complexity: O(n+1). Initializes every item as own root.
# Auxiliary Space Complexity: O(1) excluding retained parent array. Retained parent array
# only.
#
# 2. find
# Time Complexity: O(h+1), O(n+1) worst case. Follows parents until root; a chain can be
# linear.
# Auxiliary Space Complexity: O(1). Iterative item index.
#
# 3. _link
# Time Complexity: O(1). Assigns one root parent to other root, after find.
# Auxiliary Space Complexity: O(1). Fixed scalar state.
#
# 4. union
# Time Complexity: O(h+1), O(n+1) worst case. Runs two finds then links distinct roots
# once.
# Auxiliary Space Complexity: O(1). Two root indices.
#
# 5. connected (inherited)
# Time Complexity: O(h+1), O(n+1) worst case. Calls two finds and compares roots.
# Auxiliary Space Complexity: O(1). Fixed indices.
#
# Storage Space Complexity and Trade-offs
# O(n+1) parent slots. Union no longer scans all labels, but find may be expensive if
# trees become deep.


# Implementation 3: Quick Union with Union by Size
#
# Store size for each root: number of items in that component. When merging, attach
# smaller component's root below larger component's root and add their sizes. For a
# particular item's depth to increase by one, its component must be the smaller one; its
# new component has at least twice as many items. Starting from size 1, after k such depth
# increases component size >=2^k. Since size<=n, k<=log2(n). Thus maximum height is
# logarithmic. Use inherited find and union; override link rule only.
class UnionBySize(QuickUnion):
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1) excluding retained arrays
    def __init__(self, size: int):
        super().__init__(size)
        self._sizes = [1] * size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _link(self, first: int, second: int):
        if self._sizes[first] < self._sizes[second]:
            first, second = second, first
        self._parent[second] = first
        self._sizes[first] += self._sizes[second]


# Complexity Analysis — Implementation 3: Quick Union with Union by Size
#
# 1. __init__
# Time Complexity: O(n+1). Initializes parent array plus n sizes of one.
# Auxiliary Space Complexity: O(1) excluding retained arrays. Both arrays retained.
#
# 2. find (inherited)
# Time Complexity: O(log(n+1)+1). Parent path is logarithmic by doubling argument.
# Auxiliary Space Complexity: O(1). One index.
#
# 3. _link
# Time Complexity: O(1). Compares root sizes, chooses larger root, updates parent and new
# root size.
# Auxiliary Space Complexity: O(1). Fixed scalars.
#
# 4. union (inherited)
# Time Complexity: O(log(n+1)+1). Finds two roots, applies constant-time size-based link.
# Auxiliary Space Complexity: O(1). Two indices.
#
# 5. connected (inherited)
# Time Complexity: O(log(n+1)+1). Finds two roots and compares them.
# Auxiliary Space Complexity: O(1). Fixed scalar state.
#
# Storage Space Complexity and Trade-offs
# O(n+1) parent and size slots. Extra metadata prevents long chains without changing the
# ADT.


# Implementation 4: Quick Union with Union by Rank
#
# Rank is an integer upper bound on tree height, initialized to zero. Attach lower rank
# below higher rank; if equal, choose one as parent and increase its rank by one. A root
# of rank r must represent at least 2^r items: rank increases only when two trees of the
# same rank merge. Ranks strictly increase along parent paths, so there can be at most
# log2(n)+1 visited nodes. This is similar to size balancing but stores rank rather than
# exact component sizes. With later path compression rank need not equal actual height.
class UnionByRank(QuickUnion):
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1) excluding retained arrays
    def __init__(self, size: int):
        super().__init__(size)
        self._ranks = [0] * size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _link(self, first: int, second: int):
        if self._ranks[first] < self._ranks[second]:
            first, second = second, first
        self._parent[second] = first
        if self._ranks[first] == self._ranks[second]:
            self._ranks[first] += 1


# Complexity Analysis — Implementation 4: Quick Union with Union by Rank
#
# 1. __init__
# Time Complexity: O(n+1). Initializes parents and n zero ranks.
# Auxiliary Space Complexity: O(1) excluding retained arrays. Retained arrays.
#
# 2. find (inherited)
# Time Complexity: O(log(n+1)+1). Follows strictly increasing ranks to root.
# Auxiliary Space Complexity: O(1). One current index.
#
# 3. _link
# Time Complexity: O(1). Compares ranks, attaches smaller/equal root, increments winning
# rank only on tie.
# Auxiliary Space Complexity: O(1). Fixed scalar state.
#
# 4. union (inherited)
# Time Complexity: O(log(n+1)+1). Finds roots then uses rank link.
# Auxiliary Space Complexity: O(1). Fixed indices.
#
# 5. connected (inherited)
# Time Complexity: O(log(n+1)+1). Finds roots and compares.
# Auxiliary Space Complexity: O(1). Constant workspace.
#
# Storage Space Complexity and Trade-offs
# O(n+1) parent and rank arrays. Balancing prevents long paths even without compression.


# Implementation 5: Union by Rank with iterative Path Compression
#
# Path compression makes future finds faster by redirecting every visited node directly to
# its root. First follow parents to find root, then revisit original path and set parent
# of each node to that root. Save old parent before overwriting so the rest of the path
# can still be traversed. Example 0->1->2->3 (root 3) becomes 0->3,1->3,2->3 after
# find(0). This changes only internal links, not component membership. Rank continues to
# guide unions and remains an upper bound, not necessarily exact height. Combined rank and
# compression have a classical amortized O(alpha(n)) bound per operation, where alpha is
# the inverse Ackermann function: it grows extremely slowly (small for practical n). The
# full inverse-Ackermann proof is more advanced than the basic height proof; state the
# standard theorem with conditions rather than pretending that the doubling argument alone
# proves it. One individual operation can still take logarithmic time. Across m
# finds/unions after initialization, total is O(m*alpha(n)) under the standard union-find
# analysis.
class PathCompression(UnionByRank):
    # Time Complexity: O(log(n+1)+1) worst case, O(alpha(n)) amortized with rank
    # Auxiliary Space Complexity: O(1)
    def find(self, item: int) -> int:
        root = super().find(item)
        while item != root:
            parent = self._parent[item]
            self._parent[item] = root
            item = parent
        return root


# Complexity Analysis — Implementation 5: Union by Rank with iterative Path Compression
#
# 1. __init__ (inherited)
# Time Complexity: O(n+1). Initializes rank-balanced parent structure.
# Auxiliary Space Complexity: O(1) excluding retained arrays. Retained arrays.
#
# 2. find
# Time Complexity: O(log(n+1)+1) worst case, O(alpha(n)) amortized with rank. First pass
# reaches root along rank-bounded path; second pass redirects visited nodes to root,
# reducing future paths. Classical union-find amortized theorem applies to rank plus
# compression.
# Auxiliary Space Complexity: O(1). Two iterative passes use current/root/old-parent
# indices, not recursive stack.
#
# 3. _link (inherited)
# Time Complexity: O(1). Joins roots using rank.
# Auxiliary Space Complexity: O(1). Fixed scalar state.
#
# 4. union (inherited)
# Time Complexity: O(log(n+1)+1) worst case, O(alpha(n)) amortized. Two compressing finds
# followed by constant rank link.
# Auxiliary Space Complexity: O(1). Root indices and iterative find state.
#
# 5. connected (inherited)
# Time Complexity: O(log(n+1)+1) worst case, O(alpha(n)) amortized. Two compressing finds
# and representative comparison.
# Auxiliary Space Complexity: O(1). Fixed scalar state.
#
# Storage Space Complexity and Trade-offs
# O(n+1) parent/rank arrays. This is the most efficient general-purpose variant here for
# long sequences of connectivity operations. The amortized theorem is not a constant
# worst-case guarantee.
