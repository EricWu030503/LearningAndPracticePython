# Section 1 — Doubly Linked List Definition
# Bidirectional links let a known node be removed without finding its
# predecessor. A linear list can track its head and tail separately; a
# circular list can use a shared sentinel to represent both boundaries.
# Each element has both a predecessor and a successor link. The two links
# allow traversal in either direction and support endpoint reads and edits
# for lists, queues and deques.


# Section 2 — Circular Sentinel Implementation
# The existing bidirectional list is also circular. Its implementation
# lives in circular_linked_list, where the sentinel and link invariants
# are documented. This import exposes the same class through this type.
from .circular_linked_list import DoublyLinkedList as DoublyLinkedList


# Section 3 — Complexity Analysis
# Two links per node still cost O(n) total storage. Bidirectional
# traversal can start at the nearer endpoint. The imported circular
# implementation documents its exact traversal and edit costs.
