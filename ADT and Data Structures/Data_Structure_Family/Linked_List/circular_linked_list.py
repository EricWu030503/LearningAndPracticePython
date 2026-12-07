# Section 1 — Circular Linked List Definition
# In a circular singly linked list the tail points back to the first
# node or to a sentinel. A circular doubly linked list also links backward.
# The ring lets either logical endpoint share boundary rules. It is useful
# for buffers and other sequences that need repeated endpoint edits.


# Section 2 — Doubly Linked Ring with a Sentinel
# Each node knows its predecessor and successor. Both sentinel links point to
# itself when empty, so splicing at either end follows the same boundary rules.
class DoublyLinkedList:
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, item, prev=None, next_node=None):
            self.item = item
            self.prev = prev
            self.next = next_node

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.sentinel = self.Node(None)
        self.sentinel.prev = self.sentinel
        self.sentinel.next = self.sentinel
        self.size = 0

    # Time O(1), auxiliary O(1).
    def add_first(self, item):
        new_node = self.Node(item, self.sentinel, self.sentinel.next)
        self.sentinel.next.prev = new_node
        self.sentinel.next = new_node
        self.size += 1

    # Time O(1), auxiliary O(1).
    def add_last(self, item):
        new_node = self.Node(item, self.sentinel.prev, self.sentinel)
        self.sentinel.prev.next = new_node
        self.sentinel.prev = new_node
        self.size += 1

    # Time O(1), auxiliary O(1).
    def remove_first(self):
        if self.size == 0:
            raise IndexError("List is empty")
        first = self.sentinel.next
        self.sentinel.next = first.next
        first.next.prev = self.sentinel
        self.size -= 1
        return first.item

    # Time O(1), auxiliary O(1).
    def remove_last(self):
        if self.size == 0:
            raise IndexError("List is empty")
        last = self.sentinel.prev
        self.sentinel.prev = last.prev
        last.prev.next = self.sentinel
        self.size -= 1
        return last.item

    # Time O(1), auxiliary O(1).
    def get_first(self):
        if not self.size:
            raise IndexError("List is empty")
        return self.sentinel.next.item

    # Time O(1), auxiliary O(1).
    def get_last(self):
        if not self.size:
            raise IndexError("List is empty")
        return self.sentinel.prev.item

    # Time O(min(i + 1, n - i)) for an element, auxiliary O(1).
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

    # Time O(min(i + 1, n - i)), auxiliary O(1).
    def get(self, i: int):
        if not 0 <= i < self.size:
            raise IndexError("Invalid element index")
        return self._node_at(i).item

    # Time O(min(position + 1, n - position + 1)), auxiliary O(1).
    def insert(self, value, position: int):
        if not 0 <= position <= self.size:
            raise IndexError("Invalid insertion position")
        node = self._node_at(position)
        previous = node.prev
        new_node = self.Node(value, previous, node)
        previous.next = new_node
        node.prev = new_node
        self.size += 1

    # Time O(n) to consume, auxiliary O(1).
    def __iter__(self):
        p = self.sentinel.next
        while p is not self.sentinel:
            yield p.item
            p = p.next


# Section 3 — Complexity Analysis
# The sentinel and n data nodes use O(n + 1) total storage. Accessing or
# editing either endpoint uses O(1) time and auxiliary space, since only
# the adjacent links change. Indexed operations start at the nearer end
# and use O(1) auxiliary space. Full traversal returns to the sentinel
# after visiting each data node once.
