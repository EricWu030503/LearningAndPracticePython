# Section 1 — B-Tree Definition
# A B-tree of minimum degree t stores t-1 through 2t-1 keys per non-root
# node, with all leaves at the same depth. Internal entries store values as
# well as separators. Split full children on descent; for deletion, borrow
# or merge before descending into a child with only t-1 keys.
# A node with k keys has k + 1 children when internal. Multi-key nodes
# keep search paths short and suit block-oriented storage indexes.

from dataclasses import dataclass, field

from ._key_search import _matches, _position


# Section 2 — Parallel Key, Value and Child Arrays
@dataclass
class _BNode:
    # Generated constructor: time O(1), auxiliary O(1).
    keys: list = field(default_factory=list)
    values: list = field(default_factory=list)
    children: list = field(default_factory=list)


class BTree:
    # Time O(1), auxiliary O(1).
    def __init__(self, degree: int = 2):
        if degree < 2:
            raise ValueError("Minimum degree must be at least two")
        self.degree = degree
        self.root = _BNode()
        self._size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(h log t), auxiliary O(1).
    def get(self, key):
        node = self.root
        while True:
            i = _position(node.keys, key)
            if _matches(node.keys, i, key):
                return node.values[i]
            if not node.children:
                raise KeyError(key)
            node = node.children[i]

    # Time O(t) plus possible node-array growth, auxiliary O(t).
    def _split(self, parent, index):
        child = parent.children[index]
        middle = self.degree - 1
        right = _BNode(child.keys[middle + 1:], child.values[middle + 1:],
                       child.children[middle + 1:])
        parent.keys.insert(index, child.keys[middle])
        parent.values.insert(index, child.values[middle])
        parent.children.insert(index + 1, right)
        del child.keys[middle:]
        del child.values[middle:]
        del child.children[middle + 1:]

    # Time O(th), auxiliary O(t) excluding retained nodes.
    def put(self, key, value):
        limit = 2 * self.degree - 1
        if len(self.root.keys) == limit:
            self.root = _BNode(children=[self.root])
            self._split(self.root, 0)
        node = self.root
        while True:
            i = _position(node.keys, key)
            if _matches(node.keys, i, key):
                node.values[i] = value
                return
            if not node.children:
                node.keys.insert(i, key)
                node.values.insert(i, value)
                self._size += 1
                return
            if len(node.children[i].keys) == limit:
                self._split(node, i)
                if node.keys[i] < key:
                    i += 1
                elif not key < node.keys[i]:
                    node.values[i] = value
                    return
            node = node.children[i]

    # Time O(t), auxiliary O(t) on node-array growth.
    def _borrow(self, parent, i, from_left):
        child = parent.children[i]
        if from_left:
            sibling = parent.children[i - 1]
            child.keys.insert(0, parent.keys[i - 1])
            child.values.insert(0, parent.values[i - 1])
            parent.keys[i - 1], parent.values[i - 1] = sibling.keys.pop(), sibling.values.pop()
            if sibling.children:
                child.children.insert(0, sibling.children.pop())
        else:
            sibling = parent.children[i + 1]
            child.keys.append(parent.keys[i])
            child.values.append(parent.values[i])
            parent.keys[i], parent.values[i] = sibling.keys.pop(0), sibling.values.pop(0)
            if sibling.children:
                child.children.append(sibling.children.pop(0))

    # Time O(t), auxiliary O(t) on node-array growth.
    @staticmethod
    def _merge(parent, i):
        left, right = parent.children[i], parent.children.pop(i + 1)
        left.keys.append(parent.keys.pop(i))
        left.values.append(parent.values.pop(i))
        left.keys.extend(right.keys)
        left.values.extend(right.values)
        left.children.extend(right.children)
        return left

    # Time O(h), auxiliary O(1).
    @staticmethod
    def _extreme(node, last):
        i = -1 if last else 0
        while node.children:
            node = node.children[i]
        return node.keys[i], node.values[i]

    # Time O(th), auxiliary O(h + t).
    def remove(self, key):
        value = self.get(key)
        self._delete(self.root, key)
        if not self.root.keys and self.root.children:
            self.root = self.root.children[0]
        self._size -= 1
        return value

    # Time O(th), auxiliary O(h + t).
    def _delete(self, node, key):
        t = self.degree
        i = _position(node.keys, key)
        if _matches(node.keys, i, key):
            if not node.children:
                node.keys.pop(i)
                node.values.pop(i)
                return
            left, right = node.children[i:i + 2]
            if len(left.keys) >= t:
                node.keys[i], node.values[i] = self._extreme(left, True)
                self._delete(left, node.keys[i])
            elif len(right.keys) >= t:
                node.keys[i], node.values[i] = self._extreme(right, False)
                self._delete(right, node.keys[i])
            else:
                self._delete(self._merge(node, i), key)
            return
        child = node.children[i]
        if len(child.keys) < t:
            if i > 0 and len(node.children[i - 1].keys) >= t:
                self._borrow(node, i, True)
            elif i + 1 < len(node.children) and len(node.children[i + 1].keys) >= t:
                self._borrow(node, i, False)
            else:
                child = self._merge(node, min(i, len(node.keys) - 1))
        self._delete(child, key)

    # Time O(n) to consume, auxiliary O(h).
    def items(self):
        stack = [(self.root, 0)]
        while stack:
            node, i = stack.pop()
            if i > 0:
                yield node.keys[i - 1], node.values[i - 1]
            if i < len(node.keys):
                stack.append((node, i + 1))
            if node.children:
                stack.append((node.children[i], 0))


# Section 3 — Complexity Analysis
# With minimum degree t, each non-root internal node has at least t
# children. Height is O(log_t n) for a nonempty tree. Binary search
# takes O(log t) per visited node. Shifting entries and splitting,
# borrowing or merging can cost O(t) at each level. Across the tree,
# live keys and child links take O(n) space.
