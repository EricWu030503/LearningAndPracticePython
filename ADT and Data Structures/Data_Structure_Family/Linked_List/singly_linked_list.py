# Section 1 — Singly Linked List Definition
# A singly linked list stores one successor link per node. Traversal follows
# successors from the head, and a splice uses the predecessor's link. A
# linear chain ends at None. This layout supports both ordered sequences
# and head-only stacks.


# Section 2 — Sentinel-Based Singly Linked List
# The dummy head gives the first item a predecessor. Keeping only this head
# preserves the original traversal to find or remove the last item.
class SinglyLinkedList:
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, item, next_node=None):
            self.item = item
            self.next = next_node

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.sentinel = self.Node(None)
        self.size = 0

    # Time O(1), auxiliary O(1).
    def add_first(self, x):
        self.sentinel.next = self.Node(x, self.sentinel.next)
        self.size += 1

    # Time O(1), auxiliary O(1).
    def get_first(self):
        if not self.size:
            raise IndexError("List is empty")
        return self.sentinel.next.item

    # Time O(n), auxiliary O(1).
    def add_last(self, x):
        p = self.sentinel
        while p.next:
            p = p.next
        p.next = self.Node(x)
        self.size += 1

    # Time O(n), auxiliary O(1).
    def get_last(self):
        if not self.size:
            raise IndexError("List is empty")
        p = self.sentinel
        while p.next:
            p = p.next
        return p.item

    # Time O(n), auxiliary O(1).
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

    # Time O(n), auxiliary O(1).
    def get(self, i: int):
        if not 0 <= i < self.size:
            raise IndexError("Invalid element index")
        return self._predecessor(i).next.item

    # Time O(i + 1), auxiliary O(1).
    def _predecessor(self, i: int):
        p = self.sentinel
        for _ in range(i):
            p = p.next
        return p

    # Time O(1), auxiliary O(1).
    def remove_first(self):
        first = self.get_first()
        self.sentinel.next = self.sentinel.next.next
        self.size -= 1
        return first

    # Time O(position + 1), auxiliary O(1).
    def insert(self, value, position: int):
        if not 0 <= position <= self.size:
            raise IndexError("Invalid insertion position")
        p = self._predecessor(position)
        p.next = self.Node(value, p.next)
        self.size += 1

    # Time O(n) to consume, auxiliary O(1).
    def __iter__(self):
        p = self.sentinel.next
        while p:
            yield p.item
            p = p.next


# Section 3 — Head-Only Singly Linked Chain
# The stack representation needs only head insertion and removal. An empty
# chain has no node, so the access and removal methods check the head link.
class HeadLinkedChain:
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, value, next_node=None):
            self.value = value
            self.next = next_node

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.head = None

    # Time O(1), auxiliary O(1).
    def empty(self):
        return self.head is None

    # Time O(1), auxiliary O(1).
    def add_first(self, element):
        self.head = self.Node(element, self.head)

    # Time O(1), auxiliary O(1).
    def get_first(self):
        if self.empty():
            raise IndexError("Chain is empty")
        return self.head.value

    # Time O(1), auxiliary O(1).
    def remove_first(self):
        if self.empty():
            raise IndexError("Chain is empty")
        value = self.head.value
        self.head = self.head.next
        return value


# Section 4 — Complexity Analysis
# Both implementations use O(n) nodes and O(1) auxiliary space for
# traversal and splicing. The sentinel-based list walks O(i + 1) links
# for index i and O(n) to find or remove the tail because it has no tail
# link. The head-only chain saves a dummy node and touches O(1) links
# per operation, which fits LIFO access.
