# Section 1 — ADT Definition
# A map stores one value per key. Put replaces an existing association, get
# reads one, and remove deletes it. Traversal visits current associations;
# only an ordered map promises key order. Maps model indexes, symbol tables
# and caches through sequential tables, hash tables or search trees.

from abc import ABC, abstractmethod

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Hash_Table.chaining_hash_table import SeparateChainingHashTable
from Data_Structure_Family.Tree.avl_tree import AVLTree


# Section 2 — Abstract Interface
class Map(ABC):
    @abstractmethod
    def __len__(self) -> int:
        """Return the number of keys."""

    @abstractmethod
    def get(self, key):
        """Return the associated value or raise KeyError for a missing key."""

    @abstractmethod
    def put(self, key, value):
        """Insert the association or replace the value for an existing key."""

    @abstractmethod
    def remove(self, key):
        """Remove and return the value or raise KeyError for a missing key."""

    @abstractmethod
    def items(self):
        """Iterate over the current key-value pairs."""


# Section 3 — Implementations
class _StorageMap(Map):
    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._data)

    # Time as for backend lookup, auxiliary as for that operation.
    def get(self, key):
        return self._data.get(key)

    # Time and auxiliary space as for backend insertion.
    def put(self, key, value):
        self._data.put(key, value)

    # Time and auxiliary space as for backend removal.
    def remove(self, key):
        return self._data.remove(key)

    # Time and auxiliary space as for traversing the backing structure.
    def items(self):
        return self._data.items()


class HashMap(_StorageMap):
    # Time O(1) at default capacity, auxiliary O(1).
    def __init__(self):
        self._data = SeparateChainingHashTable()


class TreeMap(_StorageMap):
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._data = AVLTree()


class UnsortedTableMap(Map):
    # Time O(1) at default capacity, auxiliary O(1).
    def __init__(self):
        self._data = DynamicArray()

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._data)

    # Time O(1) best, O(n) worst; auxiliary O(1).
    def _find(self, key):
        for i, (stored, _) in enumerate(self._data):
            if stored is key or stored == key:
                return i
        return -1

    # Time O(n) worst, auxiliary O(1).
    def get(self, key):
        i = self._find(key)
        if i < 0:
            raise KeyError(key)
        return self._data[i][1]

    # Time O(n) worst, auxiliary O(1) normally and O(n) on growth.
    def put(self, key, value):
        i = self._find(key)
        if i < 0:
            self._data.append((key, value))
        else:
            self._data[i] = (self._data[i][0], value)

    # Time O(n), auxiliary O(1).
    def remove(self, key):
        i = self._find(key)
        if i < 0:
            raise KeyError(key)
        return self._data.remove(i)[1]

    # Time O(n) to consume, auxiliary O(1).
    def items(self):
        return iter(self._data)


class SortedTableMap(UnsortedTableMap):
    # Time O(log(n + 1)), auxiliary O(1).
    def _position(self, key):
        low, high = 0, len(self)
        while low < high:
            middle = (low + high) // 2
            if self._data[middle][0] < key:
                low = middle + 1
            else:
                high = middle
        return low

    # Time O(log(n + 1)), auxiliary O(1).
    def _find(self, key):
        i = self._position(key)
        if i < len(self) and not key < self._data[i][0]:
            return i
        return -1

    # Time O(log(n + 1)) for replacement, O(n) worst for new keys;
    # auxiliary O(1) normally and O(n) on growth.
    def put(self, key, value):
        i = self._position(key)
        if i < len(self) and not key < self._data[i][0]:
            self._data[i] = (self._data[i][0], value)
        else:
            self._data.insert((key, value), i)


# Section 4 — Complexity Analysis
# Table maps store O(c) slots for capacity c, which reflects peak usage.
# Unsorted lookup scans entries; sorted lookup halves the search interval
# at each comparison. Both may shift a suffix when deleting; sorted put
# also shifts entries to make room. Sorted tables suit read-heavy data.
# HashMap hashes, then searches one bucket. Under uniform hashing and
# bounded load, get/remove take expected O(1) and put expected amortized
# O(1). Collisions can cost O(n). Rebuilds use extra space proportional
# to live entries and bucket capacity. Iteration scans every bucket.
# TreeMap maintains sorted key order and uses O(n) nodes. Search, insertion
# and removal take O(log n) because AVL rotations bound height. Lookup
# uses O(1) workspace; edits and ordered iteration store O(log n) ancestors.
