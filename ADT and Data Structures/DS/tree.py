# Section 1 — General Tree Definition
# A rooted tree connects nodes by parent-child edges. Every node but the root
# has one parent, with a unique path from the root. Height is the longest
# root-to-leaf path; degree counts children. Trees organize hierarchies,
# ordered maps and sets, disk indexes, and interval aggregates. They may
# use explicit links or implicit positions in an array.

from dataclasses import dataclass, field

from DS.linked_list import DoublyLinkedList


# Section 2 — General Tree
# A general tree stores an ordered sequence of children per node. The
# generic traversals below accept a function yielding a node's children.
@dataclass(eq=False)
class GeneralTreeNode:
    # Generated constructor: time O(1), auxiliary O(1).
    value: object
    children: list = field(default_factory=list)


# Time O(n) to consume, auxiliary O(h) for active child iterators.
def preorder(root, children):
    """Yield each node before its descendants."""
    stack = [iter(()) if root is None else iter((root,))]
    while stack:
        node = next(stack[-1], None)
        if node is None:
            stack.pop()
        else:
            yield node
            stack.append(iter(children(node)))


# Time O(n) to consume, auxiliary O(h).
def postorder(root, children):
    """Yield each node after its descendants."""
    if root is None:
        return
    stack = [(root, iter(children(root)))]
    while stack:
        node, pending = stack[-1]
        child = next(pending, None)
        if child is None:
            stack.pop()
            yield node
        else:
            stack.append((child, iter(children(child))))


# Time O(n) to consume, auxiliary O(w) for maximum width.
def level_order(root, children):
    """Yield nodes by increasing depth, in sibling order within a level."""
    if root is None:
        return
    pending = DoublyLinkedList()
    pending.add_last(root)
    while pending.size:
        node = pending.remove_first()
        yield node
        for child in children(node):
            pending.add_last(child)


# Section 3 — Binary Tree
# A binary tree distinguishes left and right child positions and allows
# either position to be empty. Inorder traversal uses this distinction.
@dataclass(eq=False)
class BinaryTreeNode:
    # Generated constructor: time O(1), auxiliary O(1).
    key: object
    value: object = None
    left: object = None
    right: object = None
    height: int = 1
    red: bool = False


# Time O(n) to consume, auxiliary O(h).
def inorder(root):
    """Yield a binary tree's nodes in left, root, right order."""
    stack = []
    node = root
    while stack or node is not None:
        while node is not None:
            stack.append(node)
            node = node.left
        node = stack.pop()
        yield node
        node = node.right


# Section 4 — Binary Search Tree
# All keys in the left subtree precede the node's key; all right keys follow
# it. Equivalent keys update one value. Removing a two-child node copies
# its successor (the first node of its right subtree) and deletes that copy.
class BinarySearchTree:
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.root = None
        self._size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(h), auxiliary O(1).
    def get(self, key):
        node = self.root
        while node is not None:
            if key < node.key:
                node = node.left
            elif node.key < key:
                node = node.right
            else:
                return node.value
        raise KeyError(key)

    # Time O(h), auxiliary O(h).
    def _path_to(self, key):
        path = []
        node = self.root
        while node is not None:
            if key < node.key:
                path.append((node, True))
                node = node.left
            elif node.key < key:
                path.append((node, False))
                node = node.right
            else:
                break
        return node, path

    # Time O(h), auxiliary O(1) beyond the supplied ancestor path.
    def _rebuild(self, path, child):
        for parent, left in reversed(path):
            if left:
                parent.left = child
            else:
                parent.right = child
            child = self._balance(parent)
        self.root = child

    # Time O(h), auxiliary O(h).
    def put(self, key, value):
        node, path = self._path_to(key)
        if node is not None:
            node.value = value
            return
        self._rebuild(path, BinaryTreeNode(key, value))
        self._size += 1

    # Time O(h), auxiliary O(h).
    def remove(self, key):
        node, path = self._path_to(key)
        if node is None:
            raise KeyError(key)
        value = node.value
        if node.left is not None and node.right is not None:
            path.append((node, False))
            successor = node.right
            while successor.left is not None:
                path.append((successor, True))
                successor = successor.left
            node.key, node.value = successor.key, successor.value
            node = successor
        replacement = node.left if node.left is not None else node.right
        self._rebuild(path, replacement)
        self._size -= 1
        return value

    # Time O(h), auxiliary O(1).
    @staticmethod
    def _minimum(node):
        while node.left is not None:
            node = node.left
        return node

    # Time O(1), auxiliary O(1). The plain BST imposes no balance invariant.
    def _balance(self, node):
        return node

    # Time O(n) to consume, auxiliary O(h).
    def items(self):
        for node in inorder(self.root):
            yield node.key, node.value


# Section 5 — AVL Tree
# AVL balance allows a height difference of at most one at every node.
# Single or double rotations restore balance while retaining key order.
class AVLTree(BinarySearchTree):
    # Time O(1), auxiliary O(1).
    @staticmethod
    def _height(node):
        return 0 if node is None else node.height

    # Time O(1), auxiliary O(1).
    def _update_height(self, node):
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    # Time O(1), auxiliary O(1).
    def _rotate_left(self, node):
        pivot = node.right
        node.right, pivot.left = pivot.left, node
        self._update_height(node)
        self._update_height(pivot)
        return pivot

    # Time O(1), auxiliary O(1).
    def _rotate_right(self, node):
        pivot = node.left
        node.left, pivot.right = pivot.right, node
        self._update_height(node)
        self._update_height(pivot)
        return pivot

    # Time O(1), auxiliary O(1) per ancestor.
    def _balance(self, node):
        self._update_height(node)
        difference = self._height(node.left) - self._height(node.right)
        if difference > 1:
            if self._height(node.left.left) < self._height(node.left.right):
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if difference < -1:
            if self._height(node.right.right) < self._height(node.right.left):
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        return node


# Section 6 — Red-Black Tree
# A left-leaning red-black tree encodes a 2–3 tree. A red link joins two
# keys of a 3-node and leans left. No red node has a red child, and every
# root-to-empty path has the same number of black nodes. Deletion moves a
# red link toward the descent so it can remove a key from a non-2-node.
class RedBlackTree(BinarySearchTree):
    # Time O(1), auxiliary O(1).
    @staticmethod
    def _red(node):
        return node is not None and node.red

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _rotate_left(node):
        pivot = node.right
        node.right, pivot.left = pivot.left, node
        pivot.red, node.red = node.red, True
        return pivot

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _rotate_right(node):
        pivot = node.left
        node.left, pivot.right = pivot.right, node
        pivot.red, node.red = node.red, True
        return pivot

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _flip(node):
        node.red = not node.red
        node.left.red = not node.left.red
        node.right.red = not node.right.red

    # Time O(1), auxiliary O(1).
    def _balance(self, node):
        if self._red(node.right) and not self._red(node.left):
            node = self._rotate_left(node)
        if self._red(node.left) and self._red(node.left.left):
            node = self._rotate_right(node)
        if self._red(node.left) and self._red(node.right):
            self._flip(node)
        return node

    # Time O(log n), auxiliary O(log n).
    def put(self, key, value):
        self.root = self._insert(self.root, key, value)
        self.root.red = False

    # Time O(log n), auxiliary O(log n).
    def _insert(self, node, key, value):
        if node is None:
            self._size += 1
            return BinaryTreeNode(key, value, red=True)
        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif node.key < key:
            node.right = self._insert(node.right, key, value)
        else:
            node.value = value
        return self._balance(node)

    # Time O(1), auxiliary O(1).
    def _move_red_left(self, node):
        self._flip(node)
        if self._red(node.right.left):
            node.right = self._rotate_right(node.right)
            node = self._rotate_left(node)
            self._flip(node)
        return node

    # Time O(1), auxiliary O(1).
    def _move_red_right(self, node):
        self._flip(node)
        if self._red(node.left.left):
            node = self._rotate_right(node)
            self._flip(node)
        return node

    # Time O(log n), auxiliary O(log n).
    def remove(self, key):
        value = self.get(key)
        if not self._red(self.root.left) and not self._red(self.root.right):
            self.root.red = True
        self.root = self._delete(self.root, key)
        if self.root is not None:
            self.root.red = False
        self._size -= 1
        return value

    # Time O(log n), auxiliary O(log n).
    def _delete_min(self, node):
        if node.left is None:
            return None
        if not self._red(node.left) and not self._red(node.left.left):
            node = self._move_red_left(node)
        node.left = self._delete_min(node.left)
        return self._balance(node)

    # Time O(log n), auxiliary O(log n).
    def _delete(self, node, key):
        if key < node.key:
            if not self._red(node.left) and not self._red(node.left.left):
                node = self._move_red_left(node)
            node.left = self._delete(node.left, key)
        else:
            if self._red(node.left):
                node = self._rotate_right(node)
            if not node.key < key and node.right is None:
                return None
            if not self._red(node.right) and not self._red(node.right.left):
                node = self._move_red_right(node)
            if not node.key < key:
                successor = self._minimum(node.right)
                node.key, node.value = successor.key, successor.value
                node.right = self._delete_min(node.right)
            else:
                node.right = self._delete(node.right, key)
        return self._balance(node)


# Section 7 — B-Tree
# A B-tree of minimum degree t stores t-1 through 2t-1 keys per non-root
# node, with all leaves at the same depth. Internal entries store values as
# well as separators. Split full children on descent; for deletion, borrow
# or merge before descending into a child with only t-1 keys.
@dataclass
class _BNode:
    # Generated constructor: time O(1), auxiliary O(1).
    keys: list = field(default_factory=list)
    values: list = field(default_factory=list)
    children: list = field(default_factory=list)


# Time O(log m), auxiliary O(1), where m is the number of keys in this list.
def _position(keys, key, right=False):
    low, high = 0, len(keys)
    while low < high:
        middle = (low + high) // 2
        if keys[middle] < key or (right and not key < keys[middle]):
            low = middle + 1
        else:
            high = middle
    return low


# Time O(1), auxiliary O(1). Position must be a lower bound.
def _matches(keys, index, key):
    return index < len(keys) and not key < keys[index]


class BTree:
    # Time O(1), auxiliary O(1).
    def __init__(self, degree: int = 2):
        if degree < 2:
            raise ValueError("Minimum degree must be at least two")
        self.degree = degree
        self.root = _BNode()
        self._size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(h log t), auxiliary O(1).
    def get(self, key):
        node = self.root
        while True:
            i = _position(node.keys, key)
            if _matches(node.keys, i, key):
                return node.values[i]
            if not node.children:
                raise KeyError(key)
            node = node.children[i]

    # Time O(t) plus possible node-array growth, auxiliary O(t).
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

    # Time O(th), auxiliary O(t) excluding retained nodes.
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

    # Time O(t), auxiliary O(t) on node-array growth.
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

    # Time O(t), auxiliary O(t) on node-array growth.
    @staticmethod
    def _merge(parent, i):
        left, right = parent.children[i], parent.children.pop(i + 1)
        left.keys.append(parent.keys.pop(i))
        left.values.append(parent.values.pop(i))
        left.keys.extend(right.keys)
        left.values.extend(right.values)
        left.children.extend(right.children)
        return left

    # Time O(h), auxiliary O(1).
    @staticmethod
    def _extreme(node, last):
        i = -1 if last else 0
        while node.children:
            node = node.children[i]
        return node.keys[i], node.values[i]

    # Time O(th), auxiliary O(h + t).
    def remove(self, key):
        value = self.get(key)
        self._delete(self.root, key)
        if not self.root.keys and self.root.children:
            self.root = self.root.children[0]
        self._size -= 1
        return value

    # Time O(th), auxiliary O(h + t).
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

    # Time O(n) to consume, auxiliary O(h).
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


# Section 8 — B+ Tree
# Internal keys are copies of the minimum key of each right-hand child.
# Values live only in the leaves, which form a linked chain for range scans.
# Non-root leaves hold t-1 through 2t-1 data keys and non-root internal
# nodes hold t through 2t children. Splits and merges preserve leaf depth.
@dataclass
class _BPlusNode:
    # Generated constructor: time O(1), auxiliary O(1).
    keys: list = field(default_factory=list)
    values: list = field(default_factory=list)
    children: list = field(default_factory=list)
    next_leaf: object = None
    first: object = None


class BPlusTree:
    # Time O(1), auxiliary O(1).
    def __init__(self, degree: int = 2):
        if degree < 2:
            raise ValueError("Minimum degree must be at least two")
        self.degree = degree
        self.root = _BPlusNode()
        self._size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(t), auxiliary O(t) while refreshing separators, O(1) at a leaf.
    @staticmethod
    def _refresh(node):
        if node.children:
            node.first = node.children[0].first
            node.keys = [node.children[i].first for i in range(1, len(node.children))]
        else:
            node.first = node.keys[0] if node.keys else None

    # Time O(h log t), auxiliary O(1).
    def _leaf(self, key):
        node = self.root
        while node.children:
            node = node.children[_position(node.keys, key, right=True)]
        return node

    # Time O(h log t), auxiliary O(1).
    def get(self, key):
        node = self._leaf(key)
        i = _position(node.keys, key)
        if not _matches(node.keys, i, key):
            raise KeyError(key)
        return node.values[i]

    # Time O(th), auxiliary O(h + t), excluding retained nodes.
    def put(self, key, value):
        right = self._insert(self.root, key, value)
        if right is not None:
            self.root = _BPlusNode(children=[self.root, right])
            self._refresh(self.root)

    # Time O(th), auxiliary O(h + t), excluding retained nodes.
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

    # Time O(1), auxiliary O(1).
    def _spare(self, node):
        if node.children:
            return len(node.children) - self.degree
        return len(node.keys) - (self.degree - 1)

    # Time O(t), auxiliary O(t).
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

    # Time O(th), auxiliary O(h + t).
    def remove(self, key):
        value = self._delete(self.root, key)
        if len(self.root.children) == 1:
            self.root = self.root.children[0]
        self._size -= 1
        return value

    # Time O(th), auxiliary O(h + t).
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

    # Time O(h + n) to consume, auxiliary O(1).
    def items(self):
        node = self.root
        while node.children:
            node = node.children[0]
        while node is not None:
            yield from zip(node.keys, node.values)
            node = node.next_leaf

    # Time O(h log t + k) for k matching entries, auxiliary O(1).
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


# Section 9 — Segment Tree
# Leaves encode individual values; each internal interval stores the sum
# of its two child intervals. Padding to a power of two keeps the indexing
# and layout of equal-sized levels explicit. Ranges are half-open.
class SegmentTree:
    # Time O(n + 1), auxiliary O(n) for the input snapshot.
    def __init__(self, values):
        values = list(values)
        self.size = len(values)
        self._base = 1 << max(0, self.size - 1).bit_length()
        self._nodes = [0] * (2 * self._base)
        for i, value in enumerate(values, self._base):
            self._nodes[i] = value
        for i in range(self._base - 1, 0, -1):
            self._nodes[i] = self._nodes[2 * i] + self._nodes[2 * i + 1]

    # Time O(log n), auxiliary O(1).
    def update(self, i: int, value):
        if not 0 <= i < self.size:
            raise IndexError("Invalid element index")
        i += self._base
        self._nodes[i] = value
        while i > 1:
            i //= 2
            self._nodes[i] = self._nodes[2 * i] + self._nodes[2 * i + 1]

    # Time O(log(n + 1)), auxiliary O(1).
    def range_sum(self, start: int, stop: int):
        if not 0 <= start <= stop <= self.size:
            raise IndexError("Invalid range")
        left, right = start + self._base, stop + self._base
        total = 0
        while left < right:
            if left % 2:
                total += self._nodes[left]
                left += 1
            if right % 2:
                right -= 1
                total += self._nodes[right]
            left, right = left // 2, right // 2
        return total


# Section 10 — Fenwick Tree (Binary Indexed Tree)
# One-based index i stores the sum of the last i & -i values ending at i.
# Clearing the low bit walks disjoint prefix blocks; adding it walks
# ancestors containing an updated point. Public indexes are zero-based.
class FenwickTree:
    # Time O(n + 1), auxiliary O(1) excluding the stored node array.
    def __init__(self, values):
        self._nodes = [0]
        self._nodes.extend(values)
        for i in range(1, len(self._nodes)):
            parent = i + (i & -i)
            if parent < len(self._nodes):
                self._nodes[parent] += self._nodes[i]

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return len(self._nodes) - 1

    # Time O(log n), auxiliary O(1).
    def add(self, i: int, delta):
        if not 0 <= i < len(self):
            raise IndexError("Invalid element index")
        i += 1
        while i <= len(self):
            self._nodes[i] += delta
            i += i & -i

    # Time O(log(n + 1)), auxiliary O(1).
    def prefix_sum(self, stop: int):
        if not 0 <= stop <= len(self):
            raise IndexError("Invalid prefix endpoint")
        total = 0
        while stop:
            total += self._nodes[stop]
            stop -= stop & -stop
        return total

    # Time O(log(n + 1)), auxiliary O(1).
    def range_sum(self, start: int, stop: int):
        if not 0 <= start <= stop <= len(self):
            raise IndexError("Invalid range")
        return self.prefix_sum(stop) - self.prefix_sum(start)


# Section 11 — Trie
# A trie represents strings by paths whose labels form prefixes. Nodes mark
# complete keys independently of whether further descendants exist.
# Insertion follows or extends a path, exact search checks its terminal
# flag, and prefix search locates a matching subtree. Tries support
# autocomplete, dictionaries and ordered string indexes. Children here
# use character-keyed mappings; fixed-alphabet arrays are another option.

# Standard Trie
# Every edge consumes one character. The root represents the empty key.
# Deletion prunes an unmarked suffix with no remaining children.
class _Node:
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.children = {}
        self.terminal = False


class Trie:
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._root = _Node()

    # Time O(m) expected, auxiliary O(1), for a string of length m.
    def _walk(self, text: str):
        node = self._root
        for char in text:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    # Time O(m) expected amortized, auxiliary O(1) excluding new nodes
    # and child maps, which can resize on insertion.
    def add(self, word: str):
        node = self._root
        for char in word:
            if char not in node.children:
                node.children[char] = _Node()
            node = node.children[char]
        node.terminal = True

    # Time O(m) expected, auxiliary O(1).
    def __contains__(self, word: str):
        node = self._walk(word)
        return node is not None and node.terminal

    # Time O(m) expected, auxiliary O(1). The empty prefix names the root.
    def has_prefix(self, prefix: str):
        return self._walk(prefix) is not None

    # Time O(m) expected, auxiliary O(m).
    def remove(self, word: str):
        node = self._root
        path = []
        for char in word:
            if char not in node.children:
                raise KeyError(word)
            path.append((node, char))
            node = node.children[char]
        if not node.terminal:
            raise KeyError(word)
        node.terminal = False
        for parent, char in reversed(path):
            if node.terminal or node.children:
                break
            del parent.children[char]
            node = parent

    # Time O(m + s + output) expected, auxiliary O(h) excluding yielded strings.
    def words_with_prefix(self, prefix: str):
        node = self._walk(prefix)
        if node is not None:
            yield from _words(node, [prefix], False)


# Compressed Trie (Radix Tree)
# A nonterminal unary path can share one string edge. A branching
# insertion splits an edge at the first mismatch. Deletion joins edges
# if their intermediate node becomes nonterminal with one child.
class _RadixNode(_Node):
    # Time O(1), auxiliary O(1).
    def __init__(self, label: str):
        super().__init__()
        self.label = label


# Time O(k + 1) for k matching characters, auxiliary O(1).
def _shared(text: str, offset: int, label: str) -> int:
    match = 0
    while match < len(label) and offset + match < len(text):
        if text[offset + match] != label[match]:
            break
        match += 1
    return match


class CompressedTrie:
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._root = _RadixNode("")

    # Time O(m) expected, auxiliary O(1). Return the offset at the start
    # of the final edge so prefix search can include the rest of its label.
    def _walk(self, text: str):
        node = self._root
        offset = start = 0
        while offset < len(text):
            child = node.children.get(text[offset])
            if child is None:
                return None, offset
            shared = _shared(text, offset, child.label)
            start = offset
            offset += shared
            if shared != len(child.label) and offset != len(text):
                return None, offset
            node = child
        return node, start

    # Time O(m + L) expected amortized, auxiliary O(1) excluding retained
    # labels and node maps; L is the copied suffix of any split edge.
    def add(self, word: str):
        node = self._root
        offset = 0
        while offset < len(word):
            char = word[offset]
            child = node.children.get(char)
            if child is None:
                child = _RadixNode(word[offset:])
                child.terminal = True
                node.children[char] = child
                return
            shared = _shared(word, offset, child.label)
            if shared != len(child.label):
                split = _RadixNode(child.label[:shared])
                child.label = child.label[shared:]
                split.children[child.label[0]] = child
                node.children[char] = split
                node = split
            else:
                node = child
            offset += shared
        node.terminal = True

    # Time O(m) expected, auxiliary O(1).
    def __contains__(self, word: str):
        node, start = self._walk(word)
        return node is not None and start + len(node.label) == len(word) and node.terminal

    # Time O(m) expected, auxiliary O(1). The empty prefix names the root.
    def has_prefix(self, prefix: str):
        node, _ = self._walk(prefix)
        return node is not None

    # Time O(m + L) expected, auxiliary O(m + L) during label copying;
    # L is the total length of copied labels.
    def remove(self, word: str):
        node = self._root
        path = []
        offset = 0
        while offset < len(word):
            char = word[offset]
            child = node.children.get(char)
            if child is None or not word.startswith(child.label, offset):
                raise KeyError(word)
            path.append((node, char))
            node = child
            offset += len(node.label)
        if not node.terminal:
            raise KeyError(word)
        node.terminal = False
        for parent, char in reversed(path):
            if node.terminal or len(node.children) > 1:
                break
            if node.children:
                descendant = next(iter(node.children.values()))
                descendant.label = node.label + descendant.label
                parent.children[char] = descendant
                break
            del parent.children[char]
            node = parent

    # Time O(m + s + output) expected, auxiliary O(m + h) excluding output.
    def words_with_prefix(self, prefix: str):
        node, start = self._walk(prefix)
        if node is not None:
            yield from _words(node, [prefix[:start], node.label], True)


# Time O(s + output) to consume s visited nodes, auxiliary O(h).
# The stack holds child iterators, and the shared path holds the edge labels.
def _words(node, path, compressed):
    if node.terminal:
        yield "".join(path)
    stack = [iter(node.children.items())]
    while stack:
        entry = next(stack[-1], None)
        if entry is None:
            stack.pop()
            if stack:
                path.pop()
        else:
            char, child = entry
            path.append(child.label if compressed else char)
            if child.terminal:
                yield "".join(path)
            stack.append(iter(child.children.items()))


# Section 12 — Complexity Analysis
# Explicit trees store O(n) nodes and links. Traversal visits each node once;
# depth-first stacks take O(h) space with O(1)-workspace child iterators,
# while breadth-first traversal stores O(w) frontier nodes. A plain BST
# follows a single search path but ordered input can make h linear. Edits
# record ancestors explicitly, so skewed inputs do not hit the call stack.
# AVL's minimum node count grows at least as the sum of its two smaller
# height cases, so h is O(log n). Red-black paths have at most one red
# between black nodes, and equal black depth forces exponential growth.
# Both use O(log n) time and edit space, with iterative lookup. AVL stores
# an explicit edit path while the red-black implementation uses recursion.
# B and B+ trees fit many keys in each node and reduce height to O(log_t n)
# for nonempty trees. Search performs binary search in each visited node;
# array shifts, splits and merges can cost O(t) at each level. Both store
# O(n) live keys and child links. B+ duplicates separators to keep values
# in linked leaves and support range scans without repeated root searches.
# Segment and Fenwick trees both build in O(n) time and store O(n) values.
# The segment tree consumes at most two boundary intervals per level; the
# Fenwick prefix clears one set bit per iteration. Fenwick uses fewer slots
# for sums, while segment trees also support associative aggregates that
# lack an inverse. Both query and update in O(log n) time and O(1) workspace.
#
# Lookup inspects each matched character once, assuming expected constant
# work per character-map access. A standard trie has one node per stored
# distinct prefix, so storage is bounded by the total inserted characters.
# Compression reduces branching/terminal node count to O(number of keys)
# and keeps labels on edges. Their total length is still bounded by the
# number of distinct prefixes. Comparing labels walks the same characters;
# splitting and concatenation allocate string copies where edges change.
# Prefix enumeration descends to the matching subtree, then visits each
# descendant once and pays additionally for every character it emits.
