# Section 1 — B+ Tree Definition
# Internal keys are copies of the minimum key of each right-hand child.
# Values live only in the leaves, which form a linked chain for range scans.
# Non-root leaves hold t-1 through 2t-1 data keys and non-root internal
# nodes hold t through 2t children. Splits and merges preserve leaf depth.
# Internal nodes guide lookup while the leaf chain serves ordered
# scans. This layout is useful for indexes that support both point
# queries and ranges.

from dataclasses import dataclass, field

from ._key_search import _matches, _position


# Section 2 — Internal Separators and Linked Leaves
# Updates refresh separator keys after splits, borrowing or merging.
# Leaf changes also maintain the next-leaf link so a range read finds
# its starting leaf once and follows links from there.
@dataclass
class _BPlusNode:
    # Generated constructor: time O(1), auxiliary O(1).
    keys: list = field(default_factory=list)
    values: list = field(default_factory=list)
    children: list = field(default_factory=list)
    next_leaf: object = None
    first: object = None


class BPlusTree:
    # Time O(1), auxiliary O(1).
    def __init__(self, degree: int = 2):
        if degree < 2:
            raise ValueError("Minimum degree must be at least two")
        self.degree = degree
        self.root = _BPlusNode()
        self._size = 0

    # Time O(1), auxiliary O(1).
    def __len__(self):
        return self._size

    # Time O(t), auxiliary O(t) while refreshing separators, O(1) at a leaf.
    @staticmethod
    def _refresh(node):
        if node.children:
            node.first = node.children[0].first
            node.keys = [node.children[i].first for i in range(1, len(node.children))]
        else:
            node.first = node.keys[0] if node.keys else None

    # Time O(h log t), auxiliary O(1).
    def _leaf(self, key):
        node = self.root
        while node.children:
            node = node.children[_position(node.keys, key, right=True)]
        return node

    # Time O(h log t), auxiliary O(1).
    def get(self, key):
        node = self._leaf(key)
        i = _position(node.keys, key)
        if not _matches(node.keys, i, key):
            raise KeyError(key)
        return node.values[i]

    # Time O(th), auxiliary O(h + t), excluding retained nodes.
    def put(self, key, value):
        right = self._insert(self.root, key, value)
        if right is not None:
            self.root = _BPlusNode(children=[self.root, right])
            self._refresh(self.root)

    # Time O(th), auxiliary O(h + t), excluding retained nodes.
    def _insert(self, node, key, value):
        t = self.degree
        if node.children:
            i = _position(node.keys, key, right=True)
            right = self._insert(node.children[i], key, value)
            if right is not None:
                node.children.insert(i + 1, right)
            if len(node.children) > 2 * t:
                right = _BPlusNode(children=node.children[t:])
                del node.children[t:]
                self._refresh(node)
                self._refresh(right)
                return right
        else:
            i = _position(node.keys, key)
            if _matches(node.keys, i, key):
                node.values[i] = value
                return None
            node.keys.insert(i, key)
            node.values.insert(i, value)
            self._size += 1
            if len(node.keys) == 2 * t:
                right = _BPlusNode(node.keys[t:], node.values[t:], next_leaf=node.next_leaf)
                del node.keys[t:]
                del node.values[t:]
                node.next_leaf = right
                self._refresh(node)
                self._refresh(right)
                return right
        self._refresh(node)
        return None

    # Time O(1), auxiliary O(1).
    def _spare(self, node):
        if node.children:
            return len(node.children) - self.degree
        return len(node.keys) - (self.degree - 1)

    # Time O(t), auxiliary O(t).
    def _repair(self, parent, i):
        node = parent.children[i]
        left = parent.children[i - 1] if i else None
        right = parent.children[i + 1] if i + 1 < len(parent.children) else None
        if left is not None and self._spare(left) > 0:
            if node.children:
                node.children.insert(0, left.children.pop())
            else:
                node.keys.insert(0, left.keys.pop())
                node.values.insert(0, left.values.pop())
            self._refresh(left)
            self._refresh(node)
        elif right is not None and self._spare(right) > 0:
            if node.children:
                node.children.append(right.children.pop(0))
            else:
                node.keys.append(right.keys.pop(0))
                node.values.append(right.values.pop(0))
            self._refresh(right)
            self._refresh(node)
        else:
            j = i - 1 if left is not None else i
            first = parent.children[j]
            second = parent.children.pop(j + 1)
            if first.children:
                first.children.extend(second.children)
            else:
                first.keys.extend(second.keys)
                first.values.extend(second.values)
                first.next_leaf = second.next_leaf
            self._refresh(first)

    # Time O(th), auxiliary O(h + t).
    def remove(self, key):
        value = self._delete(self.root, key)
        if len(self.root.children) == 1:
            self.root = self.root.children[0]
        self._size -= 1
        return value

    # Time O(th), auxiliary O(h + t).
    def _delete(self, node, key):
        if node.children:
            i = _position(node.keys, key, right=True)
            child = node.children[i]
            value = self._delete(child, key)
            if self._spare(child) < 0:
                self._repair(node, i)
        else:
            i = _position(node.keys, key)
            if not _matches(node.keys, i, key):
                raise KeyError(key)
            node.keys.pop(i)
            value = node.values.pop(i)
        self._refresh(node)
        return value

    # Time O(h + n) to consume, auxiliary O(1).
    def items(self):
        node = self.root
        while node.children:
            node = node.children[0]
        while node is not None:
            yield from zip(node.keys, node.values)
            node = node.next_leaf

    # Time O(h log t + k) for k matching entries, auxiliary O(1).
    def range_items(self, start, stop):
        """Yield entries whose keys lie in the half-open interval [start, stop)."""
        node = self._leaf(start)
        i = _position(node.keys, start)
        while node is not None:
            while i < len(node.keys):
                if not node.keys[i] < stop:
                    return
                yield node.keys[i], node.values[i]
                i += 1
            node, i = node.next_leaf, 0


# Section 3 — Complexity Analysis
# Non-root internal fan-out of at least t bounds the height of a
# nonempty tree by O(log_t n). Each visited node binary-searches its
# keys for O(log t) comparisons. Rebuilding separators and moving entries
# can take O(t) time
# per level. The tree uses O(n) entries and links including copies of
# separator keys. After locating the starting leaf, a range scan
# takes O(1) workspace and time proportional to the entries produced.
