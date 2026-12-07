# Section 1 — Red-Black Tree Definition
# A left-leaning red-black tree encodes a 2–3 tree. A red link joins two
# keys of a 3-node and leans left. No red node has a red child, and every
# root-to-empty path has the same number of black nodes. Deletion moves a
# red link toward the descent so it can remove a key from a non-2-node.
# The root is black. The order and color invariants support ordered
# lookup and updates with logarithmic height.

from .binary_search_tree import BinarySearchTree
from .binary_tree import BinaryTreeNode


# Section 2 — Left-Leaning Red Links
# Rotations fix the direction of red links, and color flips move color
# between a node and its children. Recursive edits restore the local
# link invariants as they return. Lookup and ordered traversal reuse
# binary search tree behavior.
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


# Section 3 — Complexity Analysis
# All paths have equal black depth. The branching at black levels
# forces exponential growth in the number of nodes with black depth.
# A path can have at most one red node between black nodes, so the
# height is O(log n). Edits do constant balancing work per level for
# O(log n) time and recursion space. Iterative lookup takes O(log n)
# time and O(1) workspace. The tree stores O(n) nodes.
