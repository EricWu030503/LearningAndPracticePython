# Section 1 — Definition and Fundamental Concepts
#
# A Skip List is a sorted linked list with additional forward links at higher levels.
# Searching a normal sorted linked list still requires walking many nodes because there is
# no direct index. Skip links allow a search to jump over several smaller keys at once.
# Level 0 contains every key. Level 1 contains a random subset of those keys, level 2 a
# subset of level 1, and so on. A node present in several levels is sometimes drawn as a
# tower. For example:
# Level 2: head --------> 30 ----------------> end
# Level 1: head -> 10 --> 30 --------> 50 ----> end
# Level 0: head -> 10 -> 20 -> 30 -> 40 -> 50 -> end
# To find 40, start at the highest level and move right while the next key is less than
# 40; if the next key is too large or absent, drop one level. When level 0 is reached, the
# next node is the first key not less than 40. This is an ordered search without tree
# rotations. Randomization gives short search paths on average over random level
# assignments, not a guaranteed balanced shape. Skip Lists support ordered maps, sets and
# range iteration.


from random import Random


# Section 2 — Implementations

# Implementation 1: Randomized forward-link towers
#
# Each node has a key, value, and array of next links, one for each level in its tower.
# The dummy head has as many links as the highest level currently needed. The height of a
# new node starts at one; each independent fair coin success increases it by one. A search
# can optionally save the predecessor at every level. Insert a new tower by connecting
# each level to its saved predecessor; existing keys update their value. Remove by
# bypassing the target at every level and trimming empty top head levels. Let n be live
# keys, L the current number of head levels, k a newly sampled tower height. Assume
# independent fair bits and constant-cost key comparisons.
class SkipList:
    class Node:
        # Time Complexity: O(k)
        # Auxiliary Space Complexity: O(1) excluding retained links
        def __init__(self, key, value, level: int):
            self.key = key
            self.value = value
            self.links = [None] * level

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, rng=None):
        self._head = self.Node(None, None, 1)
        self._size = 0
        self._rng = Random() if rng is None else rng

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self._size

    # Time Complexity: O(1) expected, O(k) for realized height k
    # Auxiliary Space Complexity: O(1)
    def _random_level(self):
        level = 1
        while self._rng.getrandbits(1):
            level += 1
        return level

    # Time Complexity: O(log(n+1)+1) expected, O(n+L) worst case
    # Auxiliary Space Complexity: O(1) beyond optional caller-owned path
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

    # Time Complexity: O(log(n+1)+1) expected, O(n+L) worst case
    # Auxiliary Space Complexity: O(1)
    def get(self, key):
        node = self._search(key)
        if node is None or key < node.key:
            raise KeyError(key)
        return node.value

    # Time Complexity: O(log(n+1)+1) expected, O(n+L+k) for realized k worst case
    # Auxiliary Space Complexity: O(L+k) worst case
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

    # Time Complexity: O(log(n+1)+1) expected, O(n+L) worst case
    # Auxiliary Space Complexity: O(L)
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

    # Time Complexity: O(n+1) to consume
    # Auxiliary Space Complexity: O(1)
    def items(self):
        node = self._head.links[0]
        while node is not None:
            yield node.key, node.value
            node = node.links[0]


# Complexity Analysis — Implementation 1: Randomized forward-link towers
#
# 1. Node.__init__
# Time Complexity: O(k). Allocates k initialized next references.
# Auxiliary Space Complexity: O(1) excluding retained links. Link array is retained in the
# node.
#
# 2. __init__
# Time Complexity: O(1). Creates one-level head, size and random generator.
# Auxiliary Space Complexity: O(1). Fixed retained state.
#
# 3. __len__
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). Returns one integer.
#
# 4. _random_level
# Time Complexity: O(1) expected, O(k) for realized height k. P(K>=j)=2^(-(j-1));
# E[K]=1+1/2+1/4+...=2. Each successful bit adds one iteration, so expected work is
# constant, though there is no deterministic finite height cap.
# Auxiliary Space Complexity: O(1). Stores a counter only.
#
# 5. _search
# Time Complexity: O(log(n+1)+1) expected, O(n+L) worst case. At each level moves only
# right, then drops one level. In reverse, conditional on appearing at a level, a node has
# probability 1/2 of also appearing one level higher, so a constant expected number of
# horizontal steps reaches a higher-level predecessor. Expected L is logarithmic: P(L>=j)
# <= min(1,n*2^(-(j-1))); summing this tail gives O(log(n+1)+1). At worst horizontal
# movement passes all n nodes and L levels.
# Auxiliary Space Complexity: O(1) beyond optional caller-owned path. Iterative search
# keeps current node and level; optional path is supplied by caller, with O(L) storage.
#
# 6. get
# Time Complexity: O(log(n+1)+1) expected, O(n+L) worst case. Calls search then verifies
# equality with the candidate.
# Auxiliary Space Complexity: O(1). No path list requested.
#
# 7. put
# Time Complexity: O(log(n+1)+1) expected, O(n+L+k) for realized k worst case. Allocates
# predecessor array, searches, updates existing value or samples k levels, extends head
# and path, and splices k links. Expected L logarithmic and expected k=2.
# Auxiliary Space Complexity: O(L+k) worst case. Saves one predecessor per level;
# extension may allocate a temporary list and new backing slots.
#
# 8. remove
# Time Complexity: O(log(n+1)+1) expected, O(n+L) worst case. Searches while recording
# predecessors, bypasses target at each of its levels, removes empty top levels.
# Auxiliary Space Complexity: O(L). Stores the predecessor array of length L.
#
# 9. items
# Time Complexity: O(n+1) to consume. Follows only the sorted base-level chain, one step
# per key.
# Auxiliary Space Complexity: O(1). One current reference.
#
# Storage Space Complexity and Trade-offs
# Expected O(n+1) links: at zero-based level i, expected nodes = n/2^i; summing over i
# gives 2n. Head has expected O(log(n+1)+1) links. Actual storage is O(n+L+sum of node
# tower heights), not deterministically linear for an uncapped random height. Search is
# expected logarithmic but adversarial/randomly unlucky shapes may be linear. The benefit
# is simpler randomized ordering rather than deterministic balance.
