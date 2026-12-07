# Section 1 — ADT Definition
# A set stores distinct elements. Membership checks whether an element
# exists, add is idempotent, and removal deletes the member. Sets support
# deduplication and membership filters. A hash set requires hashable
# values; an ordered tree set requires a consistent total order.

from abc import ABC, abstractmethod

from Data_Structure_Family.Hash_Table.chaining_hash_table import SeparateChainingHashTable
from Data_Structure_Family.Tree.avl_tree import AVLTree


# Section 2 — Abstract Interface
class Set(ABC):
    @abstractmethod
    def __len__(self) -> int:
        """Return the number of distinct elements."""

    @abstractmethod
    def __contains__(self, value) -> bool:
        """Report whether value belongs to this set."""

    @abstractmethod
    def __iter__(self):
        """Iterate over the current elements."""

    @abstractmethod
    def add(self, value):
        """Insert value if it is absent."""

    @abstractmethod
    def remove(self, value):
        """Remove value or raise KeyError if it is absent."""


# Section 3 — Implementations
class _KeySet(Set):
    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._data)

    # Time O(1) expected/O(n) worst for hash; O(log n) for tree; auxiliary O(1).
    def __contains__(self, value):
        try:
            self._data.get(value)
        except KeyError:
            return False
        return True

    # Hash: time O(1) expected amortized, O(n) worst; auxiliary O(1), O(n) on growth.
    # Tree: O(log n) time and auxiliary space.
    def add(self, value):
        self._data.put(value, None)

    # Hash: time O(1) expected, O(n) worst; auxiliary O(1).
    # Tree: O(log n) time and auxiliary space.
    def remove(self, value):
        self._data.remove(value)

    # Hash: O(c + n) time, auxiliary O(1); tree: O(n) time, auxiliary O(log n).
    def __iter__(self):
        for key, _ in self._data.items():
            yield key


class HashSet(_KeySet):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = SeparateChainingHashTable()


class TreeSet(_KeySet):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = AVLTree()


# Section 4 — Complexity Analysis
# HashSet retains the hash table's bucket capacity and previously grown bucket arrays. Expected
# constant membership work assumes even hash distribution, bounded load
# and constant hash and equality cost; adversarial collisions force a scan.
# TreeSet uses O(n) AVL nodes and compares along one logarithmic path.
# Rotations preserve ordering, so iteration yields ascending elements at
# the cost of a traversal stack. Hashing favors membership-only workloads;
# the tree also provides ordered iteration and stable worst-case lookup.
