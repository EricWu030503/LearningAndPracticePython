# Section 1 — Binary Tree Definition
# A binary tree distinguishes left and right child positions and allows
# either position to be empty. Inorder traversal uses this distinction.
# Every node has at most two children, and their positions are ordered.
# Binary trees describe branching expressions and form the basis of
# binary search trees. Inorder visits the left branch, node and right
# branch in that sequence.

from dataclasses import dataclass


# Section 2 — Explicit Binary Nodes and Inorder Traversal
# Each node stores explicit child references. The search-tree variants
# also use the node's key, value, height or color fields. Iterative
# inorder keeps a stack of unfinished ancestors.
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


# Section 3 — Complexity Analysis
# Node storage is O(n). Inorder visits each node once for O(n) time
# and uses O(h) auxiliary space for a tree of height h.
