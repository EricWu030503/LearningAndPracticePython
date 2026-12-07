# Section 1 — Definition and Fundamental Concepts
#
# A B+ Tree is a balanced multiway search tree designed for ordered indexes and efficient
# range scans. Like a B-Tree, it stores many keys per node and keeps all leaves at the
# same depth. Unlike this project's B-Tree, all actual key-value records live in leaves;
# internal keys are separator copies that guide search. Each separator is the minimum key
# of the child immediately to its right. To find a key equal to a separator, descend to
# the right of that separator. Leaves are linked in increasing key order, allowing a
# search for all keys in an interval to find the first leaf once and then follow
# neighboring leaves. Minimum degree t>=2 defines occupancy: non-root leaves hold t-1
# through 2t-1 data keys; non-root internal nodes have t through 2t children; root
# exceptions allow empty tree and shrinking. A node with too many entries is split into
# two; a node with too few entries borrows from a sibling or merges. Separator keys must
# be refreshed whenever a child's minimum changes. This is useful in databases where both
# exact lookup and range queries are common.


from dataclasses import dataclass, field

from ._key_search import _matches, _position


# Section 2 — Implementations

# Implementation 1: Internal separator arrays and linked leaves
#
# Each node has keys, values, children, next_leaf and first. A leaf stores data keys and
# values; next_leaf points to the next leaf. An internal node stores children and
# separator copies, while first caches the smallest key in its subtree. _refresh sets
# first and rebuilds separators from children's cached first fields; it need not search
# each descendant. Search uses upper bound in internal nodes (equal separators go right)
# and lower bound in leaf. Insertion recursively adds key to leaf; splits when leaf
# reaches 2t keys or internal node exceeds 2t children, propagating a new right sibling
# upward. Leaf splitting repairs next_leaf. Deletion removes the data key, then on return
# repairs a child below minimum occupancy by borrowing or merging and updates separators.
# Merging leaves reconnects next_leaf to preserve range traversal. Root with one child
# collapses. Let n be live keys, h height in edges, t minimum degree, k output entries.
# Internal fan-out at least t implies exponentially many leaves in height, so
# h=O(log_t(n+1)) for nonempty tree (root exceptions only change constants).

# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
@dataclass
class _BPlusNode:
    keys: list = field(default_factory=list)
    values: list = field(default_factory=list)
    children: list = field(default_factory=list)
    next_leaf: object = None
    first: object = None

class BPlusTree:
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, degree: int = 2):
        if degree < 2:
            raise ValueError("Minimum degree must be at least two")
        self.degree = degree
        self.root = _BPlusNode()
        self._size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._size

    # Time Complexity: O(t) internal, O(1) leaf
    # Auxiliary Space Complexity: O(t) internal, O(1) leaf
    @staticmethod
    def _refresh(node):
        if node.children:
            node.first = node.children[0].first
            node.keys = [node.children[i].first for i in range(1, len(node.children))]
        else:
            node.first = node.keys[0] if node.keys else None

    # Time Complexity: O((h+1)*log t)
    # Auxiliary Space Complexity: O(1)
    def _leaf(self, key):
        node = self.root
        while node.children:
            node = node.children[_position(node.keys, key, right=True)]
        return node

    # Time Complexity: O((h+1)*log t)
    # Auxiliary Space Complexity: O(1)
    def get(self, key):
        node = self._leaf(key)
        i = _position(node.keys, key)
        if not _matches(node.keys, i, key):
            raise KeyError(key)
        return node.values[i]

    # Time Complexity: O(t*(h+1))
    # Auxiliary Space Complexity: O(h+t+1)
    def put(self, key, value):
        right = self._insert(self.root, key, value)
        if right is not None:
            self.root = _BPlusNode(children=[self.root, right])
            self._refresh(self.root)

    # Time Complexity: O(t*(h+1))
    # Auxiliary Space Complexity: O(h+t+1)
    def _insert(self, node, key, value):
        t = self.degree
        if node.children:
            i = _position(node.keys, key, right=True)
            right = self._insert(node.children[i], key, value)
            if right is not None:
                node.children.insert(i + 1, right)
            if len(node.children) > 2 * t:
                right = _BPlusNode(children=node.children[t:])
                del node.children[t:]
                self._refresh(node)
                self._refresh(right)
                return right
        else:
            i = _position(node.keys, key)
            if _matches(node.keys, i, key):
                node.values[i] = value
                return None
            node.keys.insert(i, key)
            node.values.insert(i, value)
            self._size += 1
            if len(node.keys) == 2 * t:
                right = _BPlusNode(node.keys[t:], node.values[t:], next_leaf=node.next_leaf)
                del node.keys[t:]
                del node.values[t:]
                node.next_leaf = right
                self._refresh(node)
                self._refresh(right)
                return right
        self._refresh(node)
        return None

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _spare(self, node):
        if node.children:
            return len(node.children) - self.degree
        return len(node.keys) - (self.degree - 1)

    # Time Complexity: O(t)
    # Auxiliary Space Complexity: O(t)
    def _repair(self, parent, i):
        node = parent.children[i]
        left = parent.children[i - 1] if i else None
        right = parent.children[i + 1] if i + 1 < len(parent.children) else None
        if left is not None and self._spare(left) > 0:
            if node.children:
                node.children.insert(0, left.children.pop())
            else:
                node.keys.insert(0, left.keys.pop())
                node.values.insert(0, left.values.pop())
            self._refresh(left)
            self._refresh(node)
        elif right is not None and self._spare(right) > 0:
            if node.children:
                node.children.append(right.children.pop(0))
            else:
                node.keys.append(right.keys.pop(0))
                node.values.append(right.values.pop(0))
            self._refresh(right)
            self._refresh(node)
        else:
            j = i - 1 if left is not None else i
            first = parent.children[j]
            second = parent.children.pop(j + 1)
            if first.children:
                first.children.extend(second.children)
            else:
                first.keys.extend(second.keys)
                first.values.extend(second.values)
                first.next_leaf = second.next_leaf
            self._refresh(first)

    # Time Complexity: O(t*(h+1))
    # Auxiliary Space Complexity: O(h+t+1)
    def remove(self, key):
        value = self._delete(self.root, key)
        if len(self.root.children) == 1:
            self.root = self.root.children[0]
        self._size -= 1
        return value

    # Time Complexity: O(t*(h+1))
    # Auxiliary Space Complexity: O(h+t+1)
    def _delete(self, node, key):
        if node.children:
            i = _position(node.keys, key, right=True)
            child = node.children[i]
            value = self._delete(child, key)
            if self._spare(child) < 0:
                self._repair(node, i)
        else:
            i = _position(node.keys, key)
            if not _matches(node.keys, i, key):
                raise KeyError(key)
            node.keys.pop(i)
            value = node.values.pop(i)
        self._refresh(node)
        return value

    # Time Complexity: O(h+n+1) to consume
    # Auxiliary Space Complexity: O(1)
    def items(self):
        node = self.root
        while node.children:
            node = node.children[0]
        while node is not None:
            yield from zip(node.keys, node.values)
            node = node.next_leaf

    # Time Complexity: O((h+1)*log t+k+1) to consume
    # Auxiliary Space Complexity: O(1)
    def range_items(self, start, stop):
        """Yield entries whose keys lie in the half-open interval [start, stop)."""
        node = self._leaf(start)
        i = _position(node.keys, start)
        while node is not None:
            while i < len(node.keys):
                if not node.keys[i] < stop:
                    return
                yield node.keys[i], node.values[i]
                i += 1
            node, i = node.next_leaf, 0


# Complexity Analysis — Implementation 1: Internal separator arrays and linked leaves
#
# 1. _BPlusNode generated constructor
# Time Complexity: O(1). Initializes list and reference fields, retaining any supplied
# arrays.
# Auxiliary Space Complexity: O(1). Does not copy supplied child arrays.
#
# 2. __init__
# Time Complexity: O(1). Validates t, creates empty leaf and size counter.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 3. __len__
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 4. _refresh
# Time Complexity: O(t) internal, O(1) leaf. Reads cached minimum of each child and
# constructs separator list; leaf just reads first key.
# Auxiliary Space Complexity: O(t) internal, O(1) leaf. New separator list and old list
# coexist temporarily.
#
# 5. _leaf
# Time Complexity: O((h+1)*log t). Binary-searches separators at each internal node and
# descends one child.
# Auxiliary Space Complexity: O(1). Iterative current node and binary-search indices.
#
# 6. get
# Time Complexity: O((h+1)*log t). Finds leaf, binary-searches its keys and reads matching
# value.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 7. put
# Time Complexity: O(t*(h+1)). Calls recursive insertion, creates new root if split
# propagates, refreshes root.
# Auxiliary Space Complexity: O(h+t+1). Ancestor call frames plus O(t) arrays during a
# split/refresh, excluding retained nodes.
#
# 8. _insert
# Time Complexity: O(t*(h+1)). Visits one path and, on return, shifts keys or child
# references, splits overflowing node, refreshes separators. Work per visited level O(t).
# Auxiliary Space Complexity: O(h+t+1). One frame per level and at most node-sized
# temporary slices/arrays for active repair.
#
# 9. _spare
# Time Complexity: O(1). Subtracts required minimum occupancy from list length.
# Auxiliary Space Complexity: O(1). Two scalar quantities.
#
# 10. _repair
# Time Complexity: O(t). Borrows one key/child from neighbor or combines two nodes,
# repairs leaf link and refreshes metadata. List shifting/copying is O(t).
# Auxiliary Space Complexity: O(t). Node-sized temporary array storage on moves/refresh.
#
# 11. remove
# Time Complexity: O(t*(h+1)). Deletes key recursively, collapses root if needed,
# decrements size.
# Auxiliary Space Complexity: O(h+t+1). Same stack and temporary arrays as delete.
#
# 12. _delete
# Time Complexity: O(t*(h+1)). Searches one path, removes leaf item, repairs underfilled
# nodes and refreshes separators at each returning level.
# Auxiliary Space Complexity: O(h+t+1). One frame per level and O(t) local temporary
# arrays.
#
# 13. items
# Time Complexity: O(h+n+1) to consume. Finds leftmost leaf once then follows next_leaf
# and yields all records.
# Auxiliary Space Complexity: O(1). Maintains current leaf and zip iterator.
#
# 14. range_items
# Time Complexity: O((h+1)*log t+k+1) to consume. Finds start leaf and first key >= start,
# follows leaf links until key >= stop or end. Each output entry costs constant work;
# checks at most one extra boundary.
# Auxiliary Space Complexity: O(1). Maintains leaf and index, not a materialized result.
#
# Storage Space Complexity and Trade-offs
# O(n+1) active entries and child/leaf references including internal separator copies;
# actual Python arrays can retain spare capacity. Linked leaves make sequential scans
# efficient. More metadata must be updated than in a simple BST.
