# Section 1 — ADT Definition and Fundamental Concepts
#
# A Map is an ADT that stores key-value pairs. A key identifies a record and is unique
# within the map; values can repeat. For example, a student ID is a key and the student
# name is its value. put(key,value) inserts a new pair or replaces the value for an
# existing key; get(key) retrieves value; remove(key) removes and returns it; items()
# iterates current pairs; length counts distinct keys. Missing-key reads/removals raise
# KeyError. A Map does not necessarily preserve sorted key order; an ordered Map may
# provide it. Sequential tables, hash tables and search trees realize the same abstract
# operations with different costs. Hashing maps keys to storage locations; ordered search
# trees compare keys. The appropriate implementation depends on whether fast membership,
# sorted traversal, or simple storage matters.


from abc import ABC, abstractmethod

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Hash_Table.chaining_hash_table import SeparateChainingHashTable
from Data_Structure_Family.Tree.avl_tree import AVLTree


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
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
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return len(self._data)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def get(self, key):
        return self._data.get(key)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def put(self, key, value):
        self._data.put(key, value)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def remove(self, key):
        return self._data.remove(key)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def items(self):
        return self._data.items()


# Implementation 1: Separate Chaining Hash Table-based Map
#
# Reuse SeparateChainingHashTable. It hashes each key to one bucket (a container of
# colliding entries) and searches only that bucket. A collision is when distinct keys
# choose the same bucket. Load factor n/c is live keys divided by outer capacity c. The
# table doubles when n>c. _StorageMap forwards operations to the backend; preserve this
# shared base rather than duplicate code. Let n be key count and c bucket capacity;
# expected bounds assume well-distributed stable hashes, bounded load and constant-cost
# hashing/equality.
class HashMap(_StorageMap):
    # Time Complexity: O(1) at fixed default capacity
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = SeparateChainingHashTable()


# Complexity Analysis — Implementation 1: Separate Chaining Hash Table-based Map
#
# 1. __init__
# Time Complexity: O(1) at fixed default capacity. Creates default bucket table.
# Auxiliary Space Complexity: O(1). Constant initial retained slots.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads backend count.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. get (inherited)
# Time Complexity: O(1) expected, O(n+1) worst case. Hashes to bucket and scans it;
# expected n/c bounded, worst all n keys collide.
# Auxiliary Space Complexity: O(1). Constant probe/scan state.
#
# 4. put (inherited)
# Time Complexity: O(1) expected amortized, O(n+c+1) worst case on growth. Searches for
# existing pair, updates or appends, occasionally doubles/rebuilds. Geometric growth pays
# for copies across inserts.
# Auxiliary Space Complexity: O(1) normally, O(n+c+1) during growth plus historical bucket
# storage caveat. Bucket/outer array growth holds old/new storage temporarily.
#
# 5. remove (inherited)
# Time Complexity: O(1) expected, O(n+1) worst case. Finds pair in selected bucket then
# removes it by shifting bucket suffix.
# Auxiliary Space Complexity: O(1). No second array needed for removal.
#
# 6. items (inherited)
# Time Complexity: O(c+n) to consume. Iterates all bucket slots and live pairs.
# Auxiliary Space Complexity: O(1). Constant nested iterator state.
#
# Storage Space Complexity and Trade-offs
# O(c+n) active storage plus spare capacity in nonempty bucket arrays; iteration is not
# sorted. Hash-based lookup is fast in expectation, not guaranteed constant in worst case.


# Implementation 2: AVL Tree-based ordered Map
#
# Reuse AVLTree, a binary search tree whose left/right subtree heights differ by at most
# one at every node. A rotation reconnects a few nodes to restore this balance without
# changing ascending key order. The height bound is logarithmic, so lookup does not depend
# on hashing. The shared Map methods delegate to the tree. Let n be distinct keys.
class TreeMap(_StorageMap):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = AVLTree()


# Complexity Analysis — Implementation 2: AVL Tree-based ordered Map
#
# 1. __init__
# Time Complexity: O(1). Creates empty AVL tree.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads tree's size counter.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. get (inherited)
# Time Complexity: O(log(n+1)+1). Follows one logarithmic search path.
# Auxiliary Space Complexity: O(1). Iterative current-node reference.
#
# 4. put (inherited)
# Time Complexity: O(log(n+1)+1). Inserts/replaces then balances each visited ancestor in
# constant work per ancestor.
# Auxiliary Space Complexity: O(log(n+1)+1). Backend stores explicit ancestor path.
#
# 5. remove (inherited)
# Time Complexity: O(log(n+1)+1). Searches, removes or replaces with successor and repairs
# ancestor balance.
# Auxiliary Space Complexity: O(log(n+1)+1). Backend stores explicit path.
#
# 6. items (inherited)
# Time Complexity: O(n+1) to consume. Inorder traversal yields ascending key order.
# Auxiliary Space Complexity: O(log(n+1)+1). Active ancestor stack.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes with key/value, child references and height field. Deterministic
# logarithmic lookup and sorted traversal, trading pointer/rotation overhead for these
# guarantees.


# Implementation 3: Unsorted Dynamic Array-based Table Map
#
# Store (key,value) pairs in DynamicArray with no ordering requirement. To get, update or
# remove a key, scan until equal key is found. If put does not find it, append at end.
# Because the sequence is unsorted, binary search cannot be used. This design is simple
# for small collections. Let n be keys and c array capacity.
class UnsortedTableMap(Map):
    # Time Complexity: O(1) at default capacity
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._data = DynamicArray()

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return len(self._data)

    # Time Complexity: O(1) best case, O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _find(self, key):
        for i, (stored, _) in enumerate(self._data):
            if stored is key or stored == key:
                return i
        return -1

    # Time Complexity: O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def get(self, key):
        i = self._find(key)
        if i < 0:
            raise KeyError(key)
        return self._data[i][1]

    # Time Complexity: O(n+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on growth
    def put(self, key, value):
        i = self._find(key)
        if i < 0:
            self._data.append((key, value))
        else:
            self._data[i] = (self._data[i][0], value)

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def remove(self, key):
        i = self._find(key)
        if i < 0:
            raise KeyError(key)
        return self._data.remove(i)[1]

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(1)
    def items(self):
        return iter(self._data)


# Complexity Analysis — Implementation 3: Unsorted Dynamic Array-based Table Map
#
# 1. __init__
# Time Complexity: O(1) at default capacity. Creates default DynamicArray.
# Auxiliary Space Complexity: O(1). Constant initial slots.
#
# 2. __len__
# Time Complexity: O(1). Reads array size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. _find
# Time Complexity: O(1) best case, O(n+1) worst case. Scans pairs until key matches or
# sequence ends.
# Auxiliary Space Complexity: O(1). One iterator/index.
#
# 4. get
# Time Complexity: O(n+1) worst case. Calls find then reads located pair.
# Auxiliary Space Complexity: O(1). No extra collection.
#
# 5. put
# Time Complexity: O(n+1) worst case. Scans for duplicate; updates a pair or appends.
# Growth may copy n references but still linear.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on growth. Growth may allocate a
# temporary array.
#
# 6. remove
# Time Complexity: O(n+1). Scans then shifts later pairs left in DynamicArray.
# Auxiliary Space Complexity: O(1). Fixed index/reference state.
#
# 7. items
# Time Complexity: O(n+1) to consume. Iterates all active pairs.
# Auxiliary Space Complexity: O(1). Constant iterator state.
#
# Storage Space Complexity and Trade-offs
# O(c+1) storage, capacity reflects peak. Very simple but lookup scales linearly.


# Implementation 4: Sorted Dynamic Array-based Table Map
#
# Reuse UnsortedTableMap's storage and most operations, but maintain ascending key order.
# Binary search repeatedly halves a candidate interval and finds the lower bound: first
# index whose key is not less than target. This makes lookup logarithmic. Inserting at
# that position requires shifting later pairs; deleting also shifts them. This
# implementation favors workloads with many reads and fewer updates.
class SortedTableMap(UnsortedTableMap):
    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(1)
    def _position(self, key):
        low, high = 0, len(self)
        while low < high:
            middle = (low + high) // 2
            if self._data[middle][0] < key:
                low = middle + 1
            else:
                high = middle
        return low

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(1)
    def _find(self, key):
        i = self._position(key)
        if i < len(self) and not key < self._data[i][0]:
            return i
        return -1

    # Time Complexity: O(log(n+1)+1) for replacement, O(n+1) worst case for insertion
    # Auxiliary Space Complexity: O(1) normally, O(n+1) on growth
    def put(self, key, value):
        i = self._position(key)
        if i < len(self) and not key < self._data[i][0]:
            self._data[i] = (self._data[i][0], value)
        else:
            self._data.insert((key, value), i)


# Complexity Analysis — Implementation 4: Sorted Dynamic Array-based Table Map
#
# 1. __init__ (inherited)
# Time Complexity: O(1) at default capacity. Creates empty dynamic array.
# Auxiliary Space Complexity: O(1). Constant initial retained slots.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. _position
# Time Complexity: O(log(n+1)+1). Halves the candidate index range on each comparison
# until lower bound located.
# Auxiliary Space Complexity: O(1). Stores low, high, middle only.
#
# 4. _find
# Time Complexity: O(log(n+1)+1). Finds lower bound and checks key equivalence.
# Auxiliary Space Complexity: O(1). Fixed indices.
#
# 5. get (inherited)
# Time Complexity: O(log(n+1)+1). Calls overridden binary-search find then reads pair.
# Auxiliary Space Complexity: O(1). No extra collection.
#
# 6. put
# Time Complexity: O(log(n+1)+1) for replacement, O(n+1) worst case for insertion.
# Binary-searches target position. If new, moves suffix right and possibly grows array.
# Auxiliary Space Complexity: O(1) normally, O(n+1) on growth. Only growth requires
# scalable temporary storage.
#
# 7. remove (inherited)
# Time Complexity: O(n+1) worst case. Uses overridden find then shifts suffix left;
# shifting can dominate logarithmic search.
# Auxiliary Space Complexity: O(1). Fixed loop state.
#
# 8. items (inherited)
# Time Complexity: O(n+1) to consume. Iterates stored pairs in ascending order.
# Auxiliary Space Complexity: O(1). Constant iterator state.
#
# Storage Space Complexity and Trade-offs
# O(c+1) retained slots. The same dynamic-array representation supports faster lookup by
# preserving a stronger order invariant, at the cost of insertion shifts.
