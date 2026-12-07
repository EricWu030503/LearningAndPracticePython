# Section 1 — AVL Tree Definition
# AVL balance allows a height difference of at most one at every node.
# Single or double rotations restore balance while retaining key order.
# The search ordering supports ordered maps and sets. The balance
# condition bounds the height after both insertion and removal.

from .binary_search_tree import BinarySearchTree


# Section 2 — Height Metadata and Rotations
# The inherited search-tree edits return through their ancestor path.
# This type updates the cached heights and rotates the affected
# subtrees to restore the balance condition.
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


# Section 3 — Complexity Analysis
# The minimum node count N(h) of an AVL tree of height h satisfies
# N(h) = 1 + N(h - 1) + N(h - 2) with N(0) = 0 and N(1) = 1.
# The count grows exponentially in h, so h is O(log n). Each visited
# ancestor takes constant work to update or rotate. Lookup, insertion
# and removal take O(log n) time. Edits store O(log n) ancestors,
# while lookup uses O(1) workspace. The nodes use O(n) total storage.
