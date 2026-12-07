# Section 1 — Skip List Definition
# A skip list is an ordered linked list augmented by levels of forward links.
# Every key appears at the base; taller towers appear at higher levels.
# A search starts at the highest level and moves right until it would
# overshoot, then drops a level. Skip lists provide ordered maps, sets
# and range iteration without tree rotations.

from random import Random


# Section 2 — Randomized Towers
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


# Section 3 — Complexity Analysis
# A node reaches level i with probability 2**(-i) for zero-based i.
# Expected total links are O(n), and a union bound on tall towers gives
# expected maximum height O(log n). A backward view of search finds one
# higher-level predecessor after a constant expected number of horizontal
# moves. Edits store one predecessor per level. An unlucky list can scan
# all keys or contain a tall tower; the explicit height bounds express
# these worst cases. Base traversal visits each key once in sorted order.
