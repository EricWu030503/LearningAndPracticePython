# Section 1 — Definition and Fundamental Concepts
#
# A Binary Tree is a rooted tree with at most two children per node, at distinct left and
# right positions. A node can have only a right child or only a left child; the positions
# are meaningful. No key ordering or completeness is required by this definition. A leaf
# has neither child. A subtree is a node together with all its descendants. Inorder
# traversal means visit the left subtree, then the current node, then the right subtree.
# For root B with left A and right C, inorder gives A,B,C. Inorder becomes sorted only
# when the Binary Search Tree ordering property is added. Binary trees represent branching
# expressions and provide the structure for search trees and heaps.


from dataclasses import dataclass


# Section 2 — Implementations

# Implementation 1: Explicit binary nodes and iterative inorder traversal
#
# Each node stores key, value, left/right references, height and color metadata. A key is
# an identifier used for ordering in search-tree variants; a value is associated data.
# Height and red color are used only by variants that maintain those invariants, not by
# ordinary binary tree shape. Inorder uses a stack of ancestors whose left branches have
# been visited but whose nodes/right branches are unfinished. Walk left until None; pop
# and yield the next unfinished node; then explore its right branch. Let n be nodes and h
# maximum root-to-leaf depth.

# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
@dataclass(eq=False)
class BinaryTreeNode:
    key: object
    value: object = None
    left: object = None
    right: object = None
    height: int = 1
    red: bool = False


# Time Complexity: O(n+1) to consume
# Auxiliary Space Complexity: O(h+1)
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


# Complexity Analysis — Implementation 1: Explicit binary nodes and iterative inorder
# traversal
#
# 1. BinaryTreeNode generated constructor
# Time Complexity: O(1). Assigns a fixed number of fields.
# Auxiliary Space Complexity: O(1). One retained node, no copied subtrees.
#
# 2. inorder
# Time Complexity: O(n+1) to consume. Pushes and pops each node exactly once and visits
# each child link at most a constant number of times.
# Auxiliary Space Complexity: O(h+1). Stack holds at most one node for each level on a
# path; it can be linear on a skewed tree.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes with constant fields per node. Traversal memory depends on shape. A binary
# tree can be tall or balanced; this type imposes neither constraint.
