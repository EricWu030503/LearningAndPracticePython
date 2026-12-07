# Section 1 — Definition and Fundamental Concepts
#
# A linked list stores values in separate nodes. A node contains a value and a reference,
# called a link, to another node. In a Singly Linked List each node has one next link, so
# traversal proceeds in one direction. The head identifies the beginning; the tail is the
# last data node and its next link is None in a linear list. For example: head -> A -> B
# -> C -> None. A sentinel is a dummy node used to simplify boundary cases; it does not
# count as an element. A predecessor is the node immediately before another. To insert X
# after A, point X to A's old successor and then point A to X. To remove B, change A.next
# to B.next. This local link change is called a splice. It is constant work once the
# relevant node is known, but finding that node may require traversal. Linked lists can
# grow without moving existing data, at the cost of additional references and slower
# indexed access.


# Section 2 — Implementations

# Implementation 1: Sentinel-based Singly Linked List without a tail pointer
#
# The sentinel always exists and points to the first data node, or None when empty. Size
# is maintained explicitly. A dummy head gives even the first element a predecessor, so
# insertion and removal at the front use ordinary link changes. This version does not
# store a tail pointer; reaching the last node requires traversing the chain. Let n be the
# number of data nodes, i a zero-based index and p an insertion position.
class SinglyLinkedList:
    class Node:
        # Time Complexity: O(1)
        # Auxiliary Space Complexity: O(1)
        def __init__(self, item, next_node=None):
            self.item = item
            self.next = next_node

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self.sentinel = self.Node(None)
        self.size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def add_first(self, x):
        self.sentinel.next = self.Node(x, self.sentinel.next)
        self.size += 1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def get_first(self):
        if not self.size:
            raise IndexError("List is empty")
        return self.sentinel.next.item

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def add_last(self, x):
        p = self.sentinel
        while p.next:
            p = p.next
        p.next = self.Node(x)
        self.size += 1

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def get_last(self):
        if not self.size:
            raise IndexError("List is empty")
        p = self.sentinel
        while p.next:
            p = p.next
        return p.item

    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(1)
    def remove_last(self):
        if self.size == 0:
            raise IndexError("List is empty")
        p = self.sentinel
        while p.next.next:
            p = p.next
        last_item = p.next.item
        p.next = None
        self.size -= 1
        return last_item

    # Time Complexity: O(i+1), O(n) worst case for n>=1
    # Auxiliary Space Complexity: O(1)
    def get(self, i: int):
        if not 0 <= i < self.size:
            raise IndexError("Invalid element index")
        return self._predecessor(i).next.item

    # Time Complexity: O(i+1)
    # Auxiliary Space Complexity: O(1)
    def _predecessor(self, i: int):
        p = self.sentinel
        for _ in range(i):
            p = p.next
        return p

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def remove_first(self):
        first = self.get_first()
        self.sentinel.next = self.sentinel.next.next
        self.size -= 1
        return first

    # Time Complexity: O(p+1), O(n+1) worst case
    # Auxiliary Space Complexity: O(1)
    def insert(self, value, position: int):
        if not 0 <= position <= self.size:
            raise IndexError("Invalid insertion position")
        p = self._predecessor(position)
        p.next = self.Node(value, p.next)
        self.size += 1

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(1)
    def __iter__(self):
        p = self.sentinel.next
        while p:
            yield p.item
            p = p.next


# Complexity Analysis — Implementation 1: Sentinel-based Singly Linked List without a tail
# pointer
#
# 1. Node.__init__
# Time Complexity: O(1). Sets the item and next fields.
# Auxiliary Space Complexity: O(1). One retained node, constant workspace.
#
# 2. __init__
# Time Complexity: O(1). Creates one sentinel and initializes size.
# Auxiliary Space Complexity: O(1). Only one retained dummy node.
#
# 3. add_first
# Time Complexity: O(1). Creates a node whose next is the old first node and updates the
# sentinel.
# Auxiliary Space Complexity: O(1). New node is retained; no traversal.
#
# 4. get_first
# Time Complexity: O(1). Checks size and follows one link.
# Auxiliary Space Complexity: O(1). A fixed number of references.
#
# 5. add_last
# Time Complexity: O(n+1). Follows next links until the last node and attaches a new node.
# Auxiliary Space Complexity: O(1). Reuses one traversal reference.
#
# 6. get_last
# Time Complexity: O(n+1). Walks from the sentinel to the node with no successor.
# Auxiliary Space Complexity: O(1). Reuses one reference.
#
# 7. remove_last
# Time Complexity: O(n+1). Finds the predecessor of the last node and sets its next to
# None.
# Auxiliary Space Complexity: O(1). Keeps the predecessor and returned value only.
#
# 8. _predecessor
# Time Complexity: O(i+1). Takes i next steps from the sentinel.
# Auxiliary Space Complexity: O(1). Uses one current reference and loop counter.
#
# 9. get
# Time Complexity: O(i+1), O(n) worst case for n>=1. Finds the predecessor then reads its
# next node.
# Auxiliary Space Complexity: O(1). Does not create an array or recursive calls.
#
# 10. remove_first
# Time Complexity: O(1). Reads the first item and bypasses its node.
# Auxiliary Space Complexity: O(1). Uses constant references.
#
# 11. insert
# Time Complexity: O(p+1), O(n+1) worst case. Traverses p links and splices the new node
# after the predecessor.
# Auxiliary Space Complexity: O(1). New node is retained; traversal reuses one pointer.
#
# 12. __iter__
# Time Complexity: O(n+1) to consume. Follows each next link once and yields its item.
# Auxiliary Space Complexity: O(1). Keeps only the current node.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes including the sentinel. Efficient front edits; indexed and tail operations
# need traversal because no tail reference is retained.


# Implementation 2: Head-only Singly Linked Chain without a sentinel
#
# The head directly points to the first data node, or None when empty. No dummy node, tail
# pointer or size counter is stored. The supported operations deliberately focus on the
# front, which is enough for a Stack that removes the most recently added element first.
# An empty check must precede a read or removal.
class HeadLinkedChain:
    class Node:
        # Time Complexity: O(1)
        # Auxiliary Space Complexity: O(1)
        def __init__(self, value, next_node=None):
            self.value = value
            self.next = next_node

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self.head = None

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def empty(self):
        return self.head is None

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def add_first(self, element):
        self.head = self.Node(element, self.head)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def get_first(self):
        if self.empty():
            raise IndexError("Chain is empty")
        return self.head.value

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def remove_first(self):
        if self.empty():
            raise IndexError("Chain is empty")
        value = self.head.value
        self.head = self.head.next
        return value


# Complexity Analysis — Implementation 2: Head-only Singly Linked Chain without a sentinel
#
# 1. Node.__init__
# Time Complexity: O(1). Assigns value and next.
# Auxiliary Space Complexity: O(1). One retained node, constant workspace.
#
# 2. __init__
# Time Complexity: O(1). Sets head to None.
# Auxiliary Space Complexity: O(1). No data nodes allocated.
#
# 3. empty
# Time Complexity: O(1). Tests whether head is None.
# Auxiliary Space Complexity: O(1). Single test.
#
# 4. add_first
# Time Complexity: O(1). Links a new node in front of the old head.
# Auxiliary Space Complexity: O(1). New node is retained; no copy.
#
# 5. get_first
# Time Complexity: O(1). Checks and reads the head value.
# Auxiliary Space Complexity: O(1). One reference.
#
# 6. remove_first
# Time Complexity: O(1). Saves the head value and advances head to its successor.
# Auxiliary Space Complexity: O(1). One returned reference and constant state.
#
# Storage Space Complexity and Trade-offs
# O(n+1) storage. No sentinel overhead; unlike a general indexed list, this interface is
# specifically for constant-time head access.
