# Section 1 — Definition and Fundamental Concepts
#
# A Circular Linked List connects the last node back toward the beginning instead of
# terminating at None. A singly linked ring has one forward link per node. A doubly linked
# ring has both forward and backward links. A sentinel is a dummy boundary node that
# represents the gap between the logical last and first elements. For example: S <-> A <->
# B <-> S, where the two S labels refer to the same object. The sentinel is not an
# element. This representation avoids many special cases at either end, making it useful
# for queues and deques. Traversal must stop on returning to the sentinel rather than
# looking for None.


# Section 2 — Implementations

# Implementation 1: Doubly linked ring with a sentinel
#
# Invariant: for every node x in the ring, x.next.prev is x and x.prev.next is x. In an
# empty list, both sentinel links point to itself. Insertion between adjacent nodes a and
# b sets the new node's prev to a and next to b, then changes a.next and b.prev. Removal
# reconnects the neighbors of the deleted node. Both endpoints are directly reachable from
# the sentinel. For indexing, choose the nearer endpoint; position n identifies the
# sentinel as insertion successor. Let n be size, i an element index and p an insertion
# position.
class DoublyLinkedList:
    class Node:
        # Time Complexity: O(1)
        # Auxiliary Space Complexity: O(1)
        def __init__(self, item, prev=None, next_node=None):
            self.item = item
            self.prev = prev
            self.next = next_node

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self.sentinel = self.Node(None)
        self.sentinel.prev = self.sentinel
        self.sentinel.next = self.sentinel
        self.size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def add_first(self, item):
        new_node = self.Node(item, self.sentinel, self.sentinel.next)
        self.sentinel.next.prev = new_node
        self.sentinel.next = new_node
        self.size += 1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def add_last(self, item):
        new_node = self.Node(item, self.sentinel.prev, self.sentinel)
        self.sentinel.prev.next = new_node
        self.sentinel.prev = new_node
        self.size += 1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def remove_first(self):
        if self.size == 0:
            raise IndexError("List is empty")
        first = self.sentinel.next
        self.sentinel.next = first.next
        first.next.prev = self.sentinel
        self.size -= 1
        return first.item

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def remove_last(self):
        if self.size == 0:
            raise IndexError("List is empty")
        last = self.sentinel.prev
        self.sentinel.prev = last.prev
        last.prev.next = self.sentinel
        self.size -= 1
        return last.item

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def get_first(self):
        if not self.size:
            raise IndexError("List is empty")
        return self.sentinel.next.item

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def get_last(self):
        if not self.size:
            raise IndexError("List is empty")
        return self.sentinel.prev.item

    # Time Complexity: O(min(i+1,n-i+1))
    # Auxiliary Space Complexity: O(1)
    def _node_at(self, i: int):
        if i < self.size // 2:
            node = self.sentinel.next
            for _ in range(i):
                node = node.next
        else:
            node = self.sentinel
            for _ in range(self.size - i):
                node = node.prev
        return node

    # Time Complexity: O(min(i+1,n-i))
    # Auxiliary Space Complexity: O(1)
    def get(self, i: int):
        if not 0 <= i < self.size:
            raise IndexError("Invalid element index")
        return self._node_at(i).item

    # Time Complexity: O(min(p+1,n-p+1))
    # Auxiliary Space Complexity: O(1)
    def insert(self, value, position: int):
        if not 0 <= position <= self.size:
            raise IndexError("Invalid insertion position")
        node = self._node_at(position)
        previous = node.prev
        new_node = self.Node(value, previous, node)
        previous.next = new_node
        node.prev = new_node
        self.size += 1

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(1)
    def __iter__(self):
        p = self.sentinel.next
        while p is not self.sentinel:
            yield p.item
            p = p.next


# Complexity Analysis — Implementation 1: Doubly linked ring with a sentinel
#
# 1. Node.__init__
# Time Complexity: O(1). Assigns item, prev and next.
# Auxiliary Space Complexity: O(1). Fixed fields in retained node.
#
# 2. __init__
# Time Complexity: O(1). Creates sentinel, makes both links self-referential, initializes
# size.
# Auxiliary Space Complexity: O(1). Fixed retained dummy node.
#
# 3. add_first
# Time Complexity: O(1). Connects new node between sentinel and its next.
# Auxiliary Space Complexity: O(1). Fixed link changes; retained node excluded.
#
# 4. add_last
# Time Complexity: O(1). Connects new node between sentinel.prev and sentinel.
# Auxiliary Space Complexity: O(1). Fixed link changes; retained node excluded.
#
# 5. remove_first
# Time Complexity: O(1). Bypasses first node using sentinel and successor links.
# Auxiliary Space Complexity: O(1). Saves one reference and adjusts a fixed number of
# links.
#
# 6. remove_last
# Time Complexity: O(1). Bypasses last node using sentinel and predecessor links.
# Auxiliary Space Complexity: O(1). No traversal or array copy.
#
# 7. get_first
# Time Complexity: O(1). Checks size then reads sentinel.next.item.
# Auxiliary Space Complexity: O(1). One reference.
#
# 8. get_last
# Time Complexity: O(1). Checks size then reads sentinel.prev.item.
# Auxiliary Space Complexity: O(1). One reference.
#
# 9. _node_at
# Time Complexity: O(min(i+1,n-i+1)). Walks forward i positions or backward n-i positions
# from sentinel; i=n is valid for insertion.
# Auxiliary Space Complexity: O(1). One node reference and loop counter.
#
# 10. get
# Time Complexity: O(min(i+1,n-i)). Checks valid element index and traverses from closer
# end.
# Auxiliary Space Complexity: O(1). No extra collection.
#
# 11. insert
# Time Complexity: O(min(p+1,n-p+1)). Locates successor then reconnects its predecessor
# and new node.
# Auxiliary Space Complexity: O(1). New node is retained; traversal uses constant state.
#
# 12. __iter__
# Time Complexity: O(n+1) to consume. Visits each data node once before reaching sentinel.
# Auxiliary Space Complexity: O(1). Maintains a single current node.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes, each with two links. Both endpoints are fast and middle indexed access is
# linear in the distance to the closer endpoint.
