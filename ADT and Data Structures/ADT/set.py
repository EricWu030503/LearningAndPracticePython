# Section 1 — ADT Definition and Fundamental Concepts
#
# A Set is an ADT representing a collection of distinct elements. Order is not part of the
# general contract. Adding an element that already belongs to the set does not create a
# duplicate. Membership asks whether an element exists, not where it is stored. For
# example adding 2,3,2 yields a set containing only 2 and 3. add inserts if absent, remove
# deletes an existing element or raises for a missing one, len counts distinct values,
# iteration yields current elements. Sets are useful for removing duplicates and tracking
# visited items in graph search. A Map can implement a Set by storing each set element as
# a key with an unused value (None). The hash and tree implementations here both reuse a
# key-value structure in this way.


from abc import ABC, abstractmethod

from Data_Structure_Family.Hash_Table.chaining_hash_table import SeparateChainingHashTable
from Data_Structure_Family.Tree.avl_tree import AVLTree


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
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
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return len(self._data)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def __contains__(self, value):
        try:
            self._data.get(value)
        except KeyError:
            return False
        return True

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def add(self, value):
        self._data.put(value, None)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def remove(self, value):
        self._data.remove(value)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def __iter__(self):
        for key, _ in self._data.items():
            yield key


# Implementation 1: Separate Chaining Hash Table-based Set
#
# Use the element as a key and None as its associated value. Key uniqueness automatically
# prevents duplicates. Membership calls get and catches KeyError for absence; add calls
# put; remove calls backend remove; iteration yields keys. Expected bounds assume
# well-distributed stable hashes and bounded load n/c; n is distinct element count, c
# bucket capacity.
class HashSet(_KeySet):
    # Time Complexity: O(1) at fixed default capacity
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = SeparateChainingHashTable()


# Complexity Analysis — Implementation 1: Separate Chaining Hash Table-based Set
#
# 1. __init__
# Time Complexity: O(1) at fixed default capacity. Creates empty default hash table.
# Auxiliary Space Complexity: O(1). Constant initial slots.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads distinct key count.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. __contains__ (inherited)
# Time Complexity: O(1) expected, O(n+1) worst case. Searches selected bucket; expected
# constant length, worst linear collision chain.
# Auxiliary Space Complexity: O(1). Fixed lookup state.
#
# 4. add (inherited)
# Time Complexity: O(1) expected amortized, O(n+c+1) worst case on growth. Puts key with
# None; existing key replaces value, new key may trigger rebuild.
# Auxiliary Space Complexity: O(1) normally, O(n+c+1) on growth plus historical capacity
# caveat. Old/new buckets may coexist during resizing.
#
# 5. remove (inherited)
# Time Complexity: O(1) expected, O(n+1) worst case. Finds and removes key in selected
# bucket, shifts bucket suffix.
# Auxiliary Space Complexity: O(1). Constant temporary state.
#
# 6. __iter__ (inherited)
# Time Complexity: O(c+n) to consume. Scans buckets and yields their keys.
# Auxiliary Space Complexity: O(1). Constant nested iterator state.
#
# Storage Space Complexity and Trade-offs
# O(c+n) active storage plus retained spare bucket capacity. No sorted iteration
# guarantee; membership is expected constant under hashing assumptions.


# Implementation 2: AVL Tree-based ordered Set
#
# Use AVLTree with each distinct element as key and None as value. AVL height is
# logarithmic because every node keeps its subtree heights within one. Search follows
# comparisons, while insertion/deletion may rotate local links. Inorder traversal produces
# sorted elements. Let n be distinct elements.
class TreeSet(_KeySet):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = AVLTree()


# Complexity Analysis — Implementation 2: AVL Tree-based ordered Set
#
# 1. __init__
# Time Complexity: O(1). Creates empty AVL backend.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads size counter.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. __contains__ (inherited)
# Time Complexity: O(log(n+1)+1). Follows one logarithmic search path.
# Auxiliary Space Complexity: O(1). Iterative lookup keeps one reference.
#
# 4. add (inherited)
# Time Complexity: O(log(n+1)+1). Inserts/replaces key then repairs affected ancestors.
# Auxiliary Space Complexity: O(log(n+1)+1). Explicit ancestor path in backend.
#
# 5. remove (inherited)
# Time Complexity: O(log(n+1)+1). Deletes key and restores AVL invariants along path.
# Auxiliary Space Complexity: O(log(n+1)+1). Explicit ancestor list.
#
# 6. __iter__ (inherited)
# Time Complexity: O(n+1) to consume. Yields keys from inorder traversal.
# Auxiliary Space Complexity: O(log(n+1)+1). Stack bounded by logarithmic height.
#
# Storage Space Complexity and Trade-offs
# O(n+1) AVL nodes. Deterministic logarithmic membership and sorted iteration trade for
# link/height fields and rotations.
