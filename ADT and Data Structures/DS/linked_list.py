# Section 1 — General Linked List Definition
# Linked lists connect separately allocated nodes with links. They support
# incremental growth and constant-time splices given the adjacent nodes.
# Finding an indexed position usually requires a traversal. Lists, stacks,
# queues, deques, and hash buckets can use singly or doubly linked nodes.
# Circular links return to a sentinel or the first data node instead of None.


from random import Random


# Section 2 — Singly Linked List
# Sentinel-based representation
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


# Head-only representation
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


# Section 3 — Doubly Linked List
# Bidirectional links let a known node be removed without finding its
# predecessor. A linear list can track its head and tail separately; a
# circular list can use a shared sentinel to represent both boundaries.


# Section 4 — Circular Linked List
# In a circular singly linked list the tail points back to the first
# node or to a sentinel. The doubly linked variant below forms a ring.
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


# Section 5 — Skip List
# A skip list is an ordered linked list augmented by levels of forward links.
# Every key appears at the base; taller towers appear at higher levels.
# A search starts at the highest level and moves right until it would
# overshoot, then drops a level. Skip lists provide ordered maps, sets
# and range iteration without tree rotations.

# Each fair coin success adds one level to the new node's tower. Insertion
# records the predecessor at each level and joins the tower into them.
# Removal bypasses the target at each level and trims empty top levels.
class SkipList:
    class Node:
        # Time O(level), auxiliary O(1) excluding the allocated link array.
        def __init__(self, key, value, level: int):
            self.key = key
            self.value = value
            self.links = [None] * level

    # Time O(1), auxiliary O(1).
    def __init__(self, rng=None):
        self._head = self.Node(None, None, 1)
        self._size = 0
        self._rng = Random() if rng is None else rng

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(1) expected, O(k) for the k generated levels, auxiliary O(1).
    def _random_level(self):
        level = 1
        while self._rng.getrandbits(1):
            level += 1
        return level

    # Time O(log(n + 1)) expected, O(n + L) worst for height L;
    # auxiliary O(1), or O(L) when the caller allocated a predecessor array.
    def _search(self, key, path=None):
        node = self._head
        for level in range(len(node.links) - 1, -1, -1):
            following = node.links[level]
            while following is not None and following.key < key:
                node = following
                following = node.links[level]
            if path is not None:
                path[level] = node
        return node.links[0]

    # Time O(log(n + 1)) expected, O(n + L) worst; auxiliary O(1).
    def get(self, key):
        node = self._search(key)
        if node is None or key < node.key:
            raise KeyError(key)
        return node.value

    # Time O(log(n + 1)) expected, O(n + L + k) for new height k;
    # auxiliary O(L + k) beyond the new node's retained links.
    def put(self, key, value):
        path = [self._head] * len(self._head.links)
        found = self._search(key, path)
        if found is not None and not key < found.key:
            found.value = value
            return
        level = self._random_level()
        extra = max(0, level - len(path))
        self._head.links.extend([None] * extra)
        path.extend([self._head] * extra)
        node = self.Node(key, value, level)
        for i in range(level):
            node.links[i] = path[i].links[i]
            path[i].links[i] = node
        self._size += 1

    # Time O(log(n + 1)) expected, O(n + L) worst; auxiliary O(L).
    def remove(self, key):
        path = [self._head] * len(self._head.links)
        node = self._search(key, path)
        if node is None or key < node.key:
            raise KeyError(key)
        for i, following in enumerate(node.links):
            path[i].links[i] = following
        while len(self._head.links) > 1 and self._head.links[-1] is None:
            self._head.links.pop()
        self._size -= 1
        return node.value

    # Time O(n) to consume, auxiliary O(1).
    def items(self):
        node = self._head.links[0]
        while node is not None:
            yield node.key, node.value
            node = node.links[0]


# Section 6 — Complexity Analysis
# Each representation stores O(n) nodes and uses O(1) workspace for splicing
# and traversal. Singly linked tails take O(n) to locate without a tail link.
# The head-only chain avoids an extra node and suits LIFO access. The circular
# doubly linked structure pays for a second link per node and uses it for
# O(1) access and removal at either endpoint and for shorter indexed traversals.
#
# A node reaches level i with probability 2**(-i) for zero-based i.
# Expected total links are O(n), and a union bound on tall towers gives
# expected maximum height O(log n). A backward view of search finds one
# higher-level predecessor after a constant expected number of horizontal
# moves. Edits store one predecessor per level. An unlucky list can scan
# all keys or contain a tall tower; the explicit height bounds express
# these worst cases. Base traversal visits each key once in sorted order.
