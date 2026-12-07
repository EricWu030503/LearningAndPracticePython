# Section 1 — General Tree Definition
# A general tree stores an ordered sequence of children per node. The
# generic traversals below accept a function yielding a node's children.
# A node may have any number of children, each with one parent. Neither
# a key order nor a fixed degree is required. Preorder, postorder and
# level order visit the same hierarchical data in different orders.

from dataclasses import dataclass, field

from Data_Structure_Family.Linked_List.circular_linked_list import DoublyLinkedList


# Section 2 — Ordered Child Lists and Generic Traversals
# A node keeps its children in a list. Depth-first traversal keeps a
# stack of child iterators. Breadth-first traversal uses a linked FIFO
# frontier.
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


# Section 3 — Complexity Analysis
# Explicit nodes and links use O(n) total storage. Traversal visits every
# node once. Depth-first traversal uses O(h) space for height h, assuming
# a constant-space iterator per child sequence. Level-order traversal
# uses O(w) frontier space for maximum level width w.
