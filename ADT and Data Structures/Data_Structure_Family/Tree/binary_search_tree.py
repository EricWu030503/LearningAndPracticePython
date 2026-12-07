# Section 1 — Binary Search Tree Definition
# All keys in the left subtree precede the node's key; all right keys follow
# it. Equivalent keys update one value. Removing a two-child node copies
# its successor (the first node of its right subtree) and deletes that copy.
# This ordering supports lookup, insertion, removal and ordered
# iteration for maps and sets. A plain binary search tree leaves its
# shape unconstrained.

from .binary_tree import BinaryTreeNode, inorder


# Section 2 — Explicit Nodes and Iterative Edits
# Lookup follows one child at each comparison. Insertion and deletion
# record the ancestors so changed child links can be restored on the
# way back. Inorder traversal yields the key-value pairs in order.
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


# Section 3 — Complexity Analysis
# For height h, a search follows one path in O(h) time and O(1) working
# space. Insertion and deletion use O(h) time and O(h) auxiliary space
# for the explicit path, which avoids Python's call-stack limit on a
# skewed tree. Sorted input can make h linear because this variant
# does not rebalance. The tree stores O(n) nodes.
