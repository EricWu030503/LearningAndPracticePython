# Section 1 — Definition and Fundamental Concepts
#
# A B-Tree is a balanced search tree that stores several sorted keys in one node.
# Motivation: visiting a storage block can be expensive, so one large node can hold many
# keys and select among many children in one visit. A node with k keys separates its
# children into k+1 key ranges. The first child contains keys below the first key, the
# last contains keys above the final key, and an intermediate child contains keys between
# adjacent separators. Each key stores its associated value in this B-Tree, whether in a
# leaf or an internal node. Minimum degree t>=2 controls occupancy: a non-root node has
# t-1 to 2t-1 keys; an internal node has one more child than key. Root is allowed fewer
# keys; all leaves have equal depth. Fan-out means number of children. Splitting a full
# node moves its middle key to the parent, leaving two legal nodes. Borrowing moves a key
# from a neighboring sibling through the parent to a deficient child. Merging combines two
# children with the separating parent key. These operations preserve key ranges, occupancy
# and equal leaf depth. Insertion splits full children before descending; deletion ensures
# the target child has enough keys before descent. B-Trees are useful for block-oriented
# storage indexes.


from dataclasses import dataclass, field

from ._key_search import _matches, _position


# Section 2 — Implementations

# Implementation 1: Parallel key, value and child arrays
#
# Each node stores separate aligned arrays of keys and values plus child references.
# _position uses binary search to find the first key not smaller than the target; _matches
# checks equality. A full node has 2t-1 keys. Split it around the median at t-1: promote
# the middle key/value, leave t-1 keys in each side, and distribute children if internal.
# In deletion, when the target is internal, use a predecessor or successor from a child
# with at least t keys, otherwise merge the adjacent children. Before descending to a
# child with t-1 keys, borrow from a sibling with spare keys or merge. If root loses its
# last key but has a child, replace root with that child; all leaf depths decrease
# together. Let n be live keys, t minimum degree, h height in edges. At depth j>=1 there
# are at least 2*t^(j-1) nodes if root is internal; each contains at least t-1 keys. Thus
# n>=2*t^h-1 for h>=1 and h=O(log_t(n+1)). Searching within one node costs O(log t),
# shifting or copying node arrays costs O(t).

# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
@dataclass
class _BNode:
    keys: list = field(default_factory=list)
    values: list = field(default_factory=list)
    children: list = field(default_factory=list)

class BTree:
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, degree: int = 2):
        if degree < 2:
            raise ValueError("Minimum degree must be at least two")
        self.degree = degree
        self.root = _BNode()
        self._size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._size

    # Time Complexity: O((h+1)*log t)
    # Auxiliary Space Complexity: O(1)
    def get(self, key):
        node = self.root
        while True:
            i = _position(node.keys, key)
            if _matches(node.keys, i, key):
                return node.values[i]
            if not node.children:
                raise KeyError(key)
            node = node.children[i]

    # Time Complexity: O(t)
    # Auxiliary Space Complexity: O(t)
    def _split(self, parent, index):
        child = parent.children[index]
        middle = self.degree - 1
        right = _BNode(child.keys[middle + 1:], child.values[middle + 1:],
                       child.children[middle + 1:])
        parent.keys.insert(index, child.keys[middle])
        parent.values.insert(index, child.values[middle])
        parent.children.insert(index + 1, right)
        del child.keys[middle:]
        del child.values[middle:]
        del child.children[middle + 1:]

    # Time Complexity: O(t*(h+1))
    # Auxiliary Space Complexity: O(t) excluding retained nodes
    def put(self, key, value):
        limit = 2 * self.degree - 1
        if len(self.root.keys) == limit:
            self.root = _BNode(children=[self.root])
            self._split(self.root, 0)
        node = self.root
        while True:
            i = _position(node.keys, key)
            if _matches(node.keys, i, key):
                node.values[i] = value
                return
            if not node.children:
                node.keys.insert(i, key)
                node.values.insert(i, value)
                self._size += 1
                return
            if len(node.children[i].keys) == limit:
                self._split(node, i)
                if node.keys[i] < key:
                    i += 1
                elif not key < node.keys[i]:
                    node.values[i] = value
                    return
            node = node.children[i]

    # Time Complexity: O(t)
    # Auxiliary Space Complexity: O(t) worst case on node-array growth
    def _borrow(self, parent, i, from_left):
        child = parent.children[i]
        if from_left:
            sibling = parent.children[i - 1]
            child.keys.insert(0, parent.keys[i - 1])
            child.values.insert(0, parent.values[i - 1])
            parent.keys[i - 1], parent.values[i - 1] = sibling.keys.pop(), sibling.values.pop()
            if sibling.children:
                child.children.insert(0, sibling.children.pop())
        else:
            sibling = parent.children[i + 1]
            child.keys.append(parent.keys[i])
            child.values.append(parent.values[i])
            parent.keys[i], parent.values[i] = sibling.keys.pop(0), sibling.values.pop(0)
            if sibling.children:
                child.children.append(sibling.children.pop(0))

    # Time Complexity: O(t)
    # Auxiliary Space Complexity: O(t) worst case
    @staticmethod
    def _merge(parent, i):
        left, right = parent.children[i], parent.children.pop(i + 1)
        left.keys.append(parent.keys.pop(i))
        left.values.append(parent.values.pop(i))
        left.keys.extend(right.keys)
        left.values.extend(right.values)
        left.children.extend(right.children)
        return left

    # Time Complexity: O(h+1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _extreme(node, last):
        i = -1 if last else 0
        while node.children:
            node = node.children[i]
        return node.keys[i], node.values[i]

    # Time Complexity: O(t*(h+1))
    # Auxiliary Space Complexity: O(h+t+1)
    def remove(self, key):
        value = self.get(key)
        self._delete(self.root, key)
        if not self.root.keys and self.root.children:
            self.root = self.root.children[0]
        self._size -= 1
        return value

    # Time Complexity: O(t*(h+1))
    # Auxiliary Space Complexity: O(h+t+1)
    def _delete(self, node, key):
        t = self.degree
        i = _position(node.keys, key)
        if _matches(node.keys, i, key):
            if not node.children:
                node.keys.pop(i)
                node.values.pop(i)
                return
            left, right = node.children[i:i + 2]
            if len(left.keys) >= t:
                node.keys[i], node.values[i] = self._extreme(left, True)
                self._delete(left, node.keys[i])
            elif len(right.keys) >= t:
                node.keys[i], node.values[i] = self._extreme(right, False)
                self._delete(right, node.keys[i])
            else:
                self._delete(self._merge(node, i), key)
            return
        child = node.children[i]
        if len(child.keys) < t:
            if i > 0 and len(node.children[i - 1].keys) >= t:
                self._borrow(node, i, True)
            elif i + 1 < len(node.children) and len(node.children[i + 1].keys) >= t:
                self._borrow(node, i, False)
            else:
                child = self._merge(node, min(i, len(node.keys) - 1))
        self._delete(child, key)

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(h+1)
    def items(self):
        stack = [(self.root, 0)]
        while stack:
            node, i = stack.pop()
            if i > 0:
                yield node.keys[i - 1], node.values[i - 1]
            if i < len(node.keys):
                stack.append((node, i + 1))
            if node.children:
                stack.append((node.children[i], 0))


# Complexity Analysis — Implementation 1: Parallel key, value and child arrays
#
# 1. _BNode generated constructor
# Time Complexity: O(1). Initializes a fixed number of list fields/references, without
# copying provided lists.
# Auxiliary Space Complexity: O(1). Any supplied node arrays are retained.
#
# 2. __init__
# Time Complexity: O(1). Validates t and creates empty root.
# Auxiliary Space Complexity: O(1). Fixed metadata and root.
#
# 3. __len__
# Time Complexity: O(1). Reads live key count.
# Auxiliary Space Complexity: O(1). One integer.
#
# 4. get
# Time Complexity: O((h+1)*log t). Binary-searches keys in each visited node, follows one
# child or returns matching value.
# Auxiliary Space Complexity: O(1). Fixed references and indices, iterative descent.
#
# 5. _split
# Time Complexity: O(t). Copies/moves keys, values and child references around median;
# inserts separator into parent arrays. Each node contains O(t) entries.
# Auxiliary Space Complexity: O(t). Slices and possible list growth hold temporary arrays
# proportional to node size.
#
# 6. put
# Time Complexity: O(t*(h+1)). Checks full root, searches downward, splitting full
# children as needed, inserts at leaf or replaces existing value. At most constant O(t)
# work per level.
# Auxiliary Space Complexity: O(t) excluding retained nodes. Iterative descent; at most
# one split's temporary arrays at a time.
#
# 7. _borrow
# Time Complexity: O(t). Moves a separator and a sibling key/value and possibly child
# link; array edits can shift O(t) entries.
# Auxiliary Space Complexity: O(t) worst case on node-array growth. List resizing may need
# temporary node-sized storage.
#
# 8. _merge
# Time Complexity: O(t). Moves separator and combines arrays of two children, removes
# right child reference.
# Auxiliary Space Complexity: O(t) worst case. Array extension/reallocation can
# temporarily retain O(t) entries.
#
# 9. _extreme
# Time Complexity: O(h+1). Follows first or last child until leaf and reads its boundary
# key/value.
# Auxiliary Space Complexity: O(1). One current node reference.
#
# 10. remove
# Time Complexity: O(t*(h+1)). Locates/removes key using delete procedure and contracts
# root if needed.
# Auxiliary Space Complexity: O(h+t+1). Recursion stack of O(h+1) plus node-array
# temporary allocations O(t).
#
# 11. _delete
# Time Complexity: O(t*(h+1)). Searches one node, borrows/merges or replaces with
# predecessor/successor; follows a descent. The extra extreme search is at most one path.
# Each level does O(t) movement.
# Auxiliary Space Complexity: O(h+t+1). Recursive frames and a node-sized temporary copy;
# verify no retained temporary arrays across all frames beyond these bounds.
#
# 12. items
# Time Complexity: O(n+1) to consume. Traverses child/key sequence in sorted order; visits
# all n keys and O(n) nodes.
# Auxiliary Space Complexity: O(h+1). Explicit stack of active ancestors and positions.
#
# Storage Space Complexity and Trade-offs
# O(n+1) active keys, values, node objects and child references; account separately for
# Python list capacity retained after edits and degree-dependent temporary space. With
# fixed t, lookup/edits are O(log(n+1)+1) time; if t varies, node-level shifts matter. A
# high fan-out reduces expensive node visits.
