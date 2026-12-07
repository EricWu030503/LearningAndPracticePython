# Section 1 — Definition and Fundamental Concepts
#
# A Binary Search Tree (BST) is a Binary Tree with an ordering rule: all keys in a node's
# left subtree are smaller than that node's key, and all keys in its right subtree are
# larger. A key identifies a record; value is associated data. Equivalent keys represent
# one record here and update its value. This is a global subtree rule, not merely a
# comparison with immediate children. For example, root 8 with left 3 and right 10 may
# place 6 in 3's right subtree; a value 9 there would violate root 8's left rule. To find
# a key, compare it with the root: if smaller, go left; if larger, go right; if
# equivalent, return its value. This works because the other subtree cannot contain the
# target. Inorder traversal (left, node, right) yields ascending keys. Inserting a missing
# key extends the search path at an empty child. Deletion has three cases: remove a leaf
# directly; replace a one-child node by its child; for two children, copy the successor
# (smallest key of the right subtree), then delete the original successor, which has no
# left child. The successor preserves key order because all remaining right keys are
# greater and left keys are smaller. A plain BST does not guarantee a short height.
# Inserting sorted keys can create a chain; a balanced shape can give logarithmic paths.


from .binary_tree import BinaryTreeNode, inorder


# Section 2 — Implementations

# Implementation 1: Explicit linked binary nodes with iterative ancestor-path edits
#
# BinaryTreeNode stores key, value and child references. _path_to records each visited
# parent and whether the descent went left; _rebuild reconnects the changed subtree while
# traversing that list in reverse. The _balance hook returns the node unchanged here, but
# subclasses can use it to rebalance. This avoids Python recursion for plain BST editing.
# The search uses strict less-than comparisons in both directions to identify equivalent
# keys. Let n be live keys and h be height (edges). Worst case h=n-1; use h+1 for actual
# visited nodes.
class BinarySearchTree:
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self.root = None
        self._size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._size

    # Time Complexity: O(h+1), O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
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

    # Time Complexity: O(h+1)
    # Auxiliary Space Complexity: O(h+1)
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

    # Time Complexity: O(h+1)
    # Auxiliary Space Complexity: O(1) beyond supplied path
    def _rebuild(self, path, child):
        for parent, left in reversed(path):
            if left:
                parent.left = child
            else:
                parent.right = child
            child = self._balance(parent)
        self.root = child

    # Time Complexity: O(h+1), O(n+1) worst case
    # Auxiliary Space Complexity: O(h+1)
    def put(self, key, value):
        node, path = self._path_to(key)
        if node is not None:
            node.value = value
            return
        self._rebuild(path, BinaryTreeNode(key, value))
        self._size += 1

    # Time Complexity: O(h+1), O(n+1) worst case
    # Auxiliary Space Complexity: O(h+1)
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

    # Time Complexity: O(h+1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _minimum(node):
        while node.left is not None:
            node = node.left
        return node

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _balance(self, node):
        return node

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(h+1)
    def items(self):
        for node in inorder(self.root):
            yield node.key, node.value


# Complexity Analysis — Implementation 1: Explicit linked binary nodes with iterative
# ancestor-path edits
#
# 1. __init__
# Time Complexity: O(1). Initializes empty root and size counter.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 2. __len__
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. get
# Time Complexity: O(h+1), O(n+1) worst case. Compares at one node per level and follows
# one child.
# Auxiliary Space Complexity: O(1). Iterative search uses a current reference only.
#
# 4. _path_to
# Time Complexity: O(h+1). Follows search path and records every ancestor/direction pair.
# Auxiliary Space Complexity: O(h+1). Allocates path list with at most h+1 pairs.
#
# 5. _rebuild
# Time Complexity: O(h+1). Reconnects each recorded parent in reverse order and calls
# constant-time plain balance hook.
# Auxiliary Space Complexity: O(1) beyond supplied path. Iterates over existing path
# without copying it.
#
# 6. put
# Time Complexity: O(h+1), O(n+1) worst case. Searches path, replaces existing value or
# attaches one new node and rebuilds ancestors.
# Auxiliary Space Complexity: O(h+1). Stores explicit path; new node retained.
#
# 7. remove
# Time Complexity: O(h+1), O(n+1) worst case. Locates target, follows successor path if
# two children, chooses replacement and reconnects ancestors. Combined paths have O(h+1)
# length.
# Auxiliary Space Complexity: O(h+1). Records ancestor pairs, including successor descent.
#
# 8. _minimum
# Time Complexity: O(h+1). Follows left links to first key in subtree.
# Auxiliary Space Complexity: O(1). One current pointer.
#
# 9. _balance
# Time Complexity: O(1). Returns input node unchanged because this tree has no balance
# condition.
# Auxiliary Space Complexity: O(1). No additional structure.
#
# 10. items
# Time Complexity: O(n+1) to consume. Delegates to inorder, yielding each node's key/value
# once.
# Auxiliary Space Complexity: O(h+1). Inorder retains active ancestor stack.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes. Unlike a balanced BST, no height guarantee; sorted insertion can make
# operations linear. Explicit edit paths avoid call-stack limits but are still
# proportional to height.
