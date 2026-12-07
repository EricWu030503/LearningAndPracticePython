# Section 1 — Definition and Fundamental Concepts
#
# A Doubly Linked List has two links per data node: next points toward the successor and
# prev points toward the predecessor. Example: A <-> B <-> C. This permits movement in
# both directions. Given B, removing it requires connecting A.next to C and C.prev to A;
# no search for A is needed. A linear doubly linked list can store head and tail
# references, and a circular doubly linked list can use a dummy boundary node called a
# sentinel. Circularity and link direction are separate properties. The type is useful for
# Deques, ordered lists and caches that frequently remove a known node.


# Section 2 — Implementations

# Implementation 1: Circular sentinel-based Doubly Linked List (canonical shared
# implementation)
#
# The actual class is defined in circular_linked_list.py because its shape is also
# circular. Re-export the same class here; do not create a second implementation. The
# sentinel's next and prev identify the first and last data nodes. Indexed traversal
# starts at the nearer end. The following bounds apply to that exact shared class; n is
# size, i is an element index and p an insertion position.
from .circular_linked_list import DoublyLinkedList as DoublyLinkedList


# Complexity Analysis — Implementation 1: Circular sentinel-based Doubly Linked List
# (canonical shared implementation)
#
# 1. Node.__init__
# Time Complexity: O(1). Assigns item and two links.
# Auxiliary Space Complexity: O(1). Only fixed fields.
#
# 2. __init__
# Time Complexity: O(1). Creates sentinel pointing to itself.
# Auxiliary Space Complexity: O(1). Constant dummy storage.
#
# 3. add_first
# Time Complexity: O(1). Splices between sentinel and first.
# Auxiliary Space Complexity: O(1). One retained node and fixed references.
#
# 4. add_last
# Time Complexity: O(1). Splices between last and sentinel.
# Auxiliary Space Complexity: O(1). One retained node and fixed references.
#
# 5. remove_first
# Time Complexity: O(1). Reconnects sentinel to second node.
# Auxiliary Space Complexity: O(1). Constant references.
#
# 6. remove_last
# Time Complexity: O(1). Reconnects previous node to sentinel.
# Auxiliary Space Complexity: O(1). Constant references.
#
# 7. get_first
# Time Complexity: O(1). Reads sentinel.next.
# Auxiliary Space Complexity: O(1). No traversal.
#
# 8. get_last
# Time Complexity: O(1). Reads sentinel.prev.
# Auxiliary Space Complexity: O(1). No traversal.
#
# 9. _node_at
# Time Complexity: O(min(i+1,n-i+1)). Traverses from nearer endpoint, including sentinel
# for insertion at n.
# Auxiliary Space Complexity: O(1). Reuses a pointer.
#
# 10. get
# Time Complexity: O(min(i+1,n-i)). Checks index and locates node from nearer endpoint.
# Auxiliary Space Complexity: O(1). Constant traversal state.
#
# 11. insert
# Time Complexity: O(min(p+1,n-p+1)). Finds insertion successor and splices four links.
# Auxiliary Space Complexity: O(1). One retained node and fixed references.
#
# 12. __iter__
# Time Complexity: O(n+1) to consume. Visits data nodes until sentinel.
# Auxiliary Space Complexity: O(1). One current pointer.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes and two links per node. See the canonical circular module for the same
# detailed mechanism. Do not duplicate source code or annotations on nonexistent
# definitions.
