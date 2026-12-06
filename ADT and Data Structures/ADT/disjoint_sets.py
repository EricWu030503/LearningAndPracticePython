# Section 1 — ADT Definition
# Disjoint sets partition a universe into nonoverlapping components. Find
# returns a representative, union joins two components, and connected
# tests whether two elements share a component. Representatives may change
# after union. Applications include connectivity, image segmentation, and
# Kruskal's algorithm. Core strategies use labels or parent forests.

from abc import ABC, abstractmethod


# Section 2 — Abstract Interface
class DisjointSets(ABC):
    @abstractmethod
    def find(self, item: int) -> int:
        """Return the representative of an item in [0, n), or raise IndexError."""

    @abstractmethod
    def union(self, first: int, second: int) -> bool:
        """Merge the items' components, returning whether they were distinct."""

    # Time and auxiliary space as for two calls to find.
    def connected(self, first: int, second: int) -> bool:
        return self.find(first) == self.find(second)


# Section 3 — Implementations
# Time O(1), auxiliary O(1).
def _check_size(size: int):
    if size < 0:
        raise ValueError("Universe size must be nonnegative")


# Time O(1), auxiliary O(1).
def _check_item(item: int, size: int):
    if not 0 <= item < size:
        raise IndexError("Invalid item")


class QuickFind(DisjointSets):
    # Time O(n), auxiliary O(1) excluding the labels.
    def __init__(self, size: int):
        _check_size(size)
        self._labels = list(range(size))

    # Time O(1), auxiliary O(1).
    def find(self, item: int) -> int:
        _check_item(item, len(self._labels))
        return self._labels[item]

    # Time O(1) for the same component, O(n) for a merge; auxiliary O(1).
    def union(self, first: int, second: int) -> bool:
        source, target = self.find(first), self.find(second)
        if source == target:
            return False
        for i, label in enumerate(self._labels):
            if label == source:
                self._labels[i] = target
        return True


class QuickUnion(DisjointSets):
    # Time O(n), auxiliary O(1) excluding the parent array.
    def __init__(self, size: int):
        _check_size(size)
        self._parent = list(range(size))

    # Time O(h), O(n) worst; auxiliary O(1).
    def find(self, item: int) -> int:
        _check_item(item, len(self._parent))
        while item != self._parent[item]:
            item = self._parent[item]
        return item

    # Time O(1) after both roots are found, auxiliary O(1).
    def _link(self, first: int, second: int):
        self._parent[first] = second

    # Time as for two root searches plus O(1) linking, auxiliary O(1).
    def union(self, first: int, second: int) -> bool:
        a, b = self.find(first), self.find(second)
        if a == b:
            return False
        self._link(a, b)
        return True


class UnionBySize(QuickUnion):
    # Time O(n), auxiliary O(1) excluding the parent and size arrays.
    def __init__(self, size: int):
        super().__init__(size)
        self._sizes = [1] * size

    # Time O(1) after both roots are found, auxiliary O(1).
    def _link(self, first: int, second: int):
        if self._sizes[first] < self._sizes[second]:
            first, second = second, first
        self._parent[second] = first
        self._sizes[first] += self._sizes[second]


class UnionByRank(QuickUnion):
    # Time O(n), auxiliary O(1) excluding the parent and rank arrays.
    def __init__(self, size: int):
        super().__init__(size)
        self._ranks = [0] * size

    # Time O(1) after both roots are found, auxiliary O(1).
    def _link(self, first: int, second: int):
        if self._ranks[first] < self._ranks[second]:
            first, second = second, first
        self._parent[second] = first
        if self._ranks[first] == self._ranks[second]:
            self._ranks[first] += 1


class PathCompression(UnionByRank):
    # Time O(log(n + 1)) worst, O(alpha(n)) amortized with rank;
    # auxiliary O(1) using two iterative passes.
    def find(self, item: int) -> int:
        root = super().find(item)
        while item != root:
            parent = self._parent[item]
            self._parent[item] = root
            item = parent
        return root


# Section 4 — Complexity Analysis
# All variants store O(n) labels or parent links and O(1) working space.
# QuickFind reads a label directly at the cost of scanning all labels for a
# merge. QuickUnion links roots directly, but adversarial unions form an
# O(n)-deep chain. With union by size, each depth increase at least doubles
# the component size. With rank, a rank-r root covers at least 2**r items,
# and ranks increase strictly on a parent path. Both bound h by O(log n).
# Path compression redirects an entire visited path at once. Combined
# with rank, the aggregate bound is O(m alpha(n)) for m operations after
# initialization, with alpha the inverse Ackermann function.
