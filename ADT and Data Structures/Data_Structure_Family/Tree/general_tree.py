# Section 1 — Definition and Fundamental Concepts
#
# A Tree represents a hierarchy, such as folders containing subfolders. A rooted tree has
# a root, each other node has one parent, and there is exactly one path from root to each
# node. A child is a direct descendant; a descendant is any node reachable by moving
# downward; a leaf has no children. A General Tree allows any number of children. Here
# each node's children have an explicit order. Depth is the number of edges from root,
# height h is the largest depth, and width w is the maximum number of nodes at any one
# depth. Traversal means visiting nodes in a systematic order. Depth-first traversal
# completes a branch before moving to its next sibling. Preorder visits a node before its
# descendants; postorder visits descendants before their parent. Breadth-first
# (level-order) visits all nodes of one depth before the next depth. Example: root A with
# children B,C and B with child D gives preorder A,B,D,C; postorder D,B,C,A; level order
# A,B,C,D. These traversals work on hierarchies without assuming numerical key order.


from dataclasses import dataclass, field

from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList


# Section 2 — Implementations

# Implementation 1: Ordered child lists with generic traversal functions
#
# Each node holds a value and a list of child references. The traversal functions accept a
# children(node) function so they can work with other representations as well. A stack is
# a last-in-first-out collection: its top is the most recent unfinished branch. An
# iterator remembers the next element to visit without materializing an entire sequence.
# Preorder and postorder maintain iterators for unfinished ancestors rather than pushing
# all children at once. A queue is first-in-first-out; level order enqueues children at
# the rear and removes nodes from the front using the linked list. Assume a finite tree
# with no cycles or shared child nodes and constant-cost creation/advance of a child
# iterator. Let n be nodes, h height and w maximum width.

# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
@dataclass(eq=False)
class GeneralTreeNode:
    value: object
    children: list = field(default_factory=list)


# Time Complexity: O(n+1) to consume
# Auxiliary Space Complexity: O(h+1)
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


# Time Complexity: O(n+1) to consume
# Auxiliary Space Complexity: O(h+1)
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


# Time Complexity: O(n+1) to consume
# Auxiliary Space Complexity: O(w+1)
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


# Complexity Analysis — Implementation 1: Ordered child lists with generic traversal
# functions
#
# 1. GeneralTreeNode generated constructor
# Time Complexity: O(1). Initializes value and default empty child list or stores supplied
# list reference.
# Auxiliary Space Complexity: O(1). Does not copy a supplied children list.
#
# 2. preorder
# Time Complexity: O(n+1) to consume. Yields each node before starting its children. There
# are n-1 child edges, each traversed once; each iterator is eventually popped.
# Auxiliary Space Complexity: O(h+1). Retains at most one iterator per active depth,
# including root frame.
#
# 3. postorder
# Time Complexity: O(n+1) to consume. Enters each node once, consumes all child edges, and
# yields node when its iterator is exhausted.
# Auxiliary Space Complexity: O(h+1). Stack retains one node and child iterator per active
# ancestor.
#
# 4. level_order
# Time Complexity: O(n+1) to consume. Each node is enqueued and removed once; linked
# endpoint operations are constant time.
# Auxiliary Space Complexity: O(w+1). Queue contains unvisited nodes from at most two
# consecutive levels, at most 2w references/nodes.
#
# Storage Space Complexity and Trade-offs
# O(n+1) active nodes and child links in a tree, plus any spare list capacity retained by
# child arrays. Traversals yield references without copying the whole hierarchy. Deep
# narrow trees favor breadth-first workspace; very wide trees can require a large queue.
