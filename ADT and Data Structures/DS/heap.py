# Section 1 — General Definition
# A heap organizes one or more trees under heap order. In a min-heap each
# parent is <= its children; in a max-heap each is >= its children. Reversing
# the comparison reverses which extreme is accessible. Insert adds a value,
# peek reads the extreme, and extract removes it. Heaps support priority
# queues, heapsort and frontier selection in algorithms such as Dijkstra's.
# Heap families differ in their shape constraints and how they maintain order.

from abc import ABC, abstractmethod

class Heap(ABC):
    @abstractmethod
    def insert(self, value):
        pass  # Insert a value into the heap

    @abstractmethod
    def extract(self):
        pass  # Extract the root (max/min) element

    @abstractmethod
    def peek(self):
        pass  # Peek at the root element without removing it

    @abstractmethod
    def size(self):
        pass  # Return the number of elements in the heap

    @abstractmethod
    def is_empty(self):
        pass  # Check if the heap is empty


# Section 2 — Binary Heap
# A complete binary tree fills every level except possibly the last, which
# fills left to right. In the dense zero-based array, children of i are
# 2*i+1 and 2*i+2, and the parent is (i-1)//2. Inserting at the last
# position preserves shape; sifting up restores order. Extraction moves the
# last value to the root and sifts it down through its smaller child.
# The pointer representation follows a 1-based position's binary digits:
# after the leading 1, a 0 moves left and a 1 moves right. It stores parent
# links for sifting up and uses explicit links rather than slot arithmetic.
class ArrayBinaryHeap(Heap):
    # Time O(n), auxiliary O(log(n + 1)) excluding the stored array.
    def __init__(self, values=()):
        self.heap = list(values)
        # Leaves already satisfy heap order. Work backward through parents.
        for index in range(len(self.heap) // 2 - 1, -1, -1):
            self._bubble_down(index)

    # Time O(log(n + 1)) amortized, O(n) on growth; auxiliary O(1), O(n) on growth.
    def insert(self, value):
        self.heap.append(value)  # Add to the end of the array
        self._bubble_up(len(self.heap) - 1)  # Restore the heap property

    # Time O(log n) amortized, O(n) if the array shrinks; auxiliary O(log n), O(n) on resizing.
    def extract(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        root = self.heap[0]  # The root element
        last = self.heap.pop()  # Remove the last element
        if not self.is_empty():
            self.heap[0] = last  # Move the last element to the root
            self._bubble_down(0)  # Restore the heap property
        return root

    # Time O(1), auxiliary O(1).
    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        return self.heap[0]

    # Time O(1), auxiliary O(1).
    def size(self):
        return len(self.heap)

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return len(self.heap) == 0

    # Restore heap property after insertion
    # Time O(log n), auxiliary O(1).
    def _bubble_up(self, index):
        parent = (index - 1) // 2
        while index > 0 and self.heap[index] < self.heap[parent]:
            self._swap(index, parent)
            index = parent
            parent = (index - 1) // 2

    # Restore heap property after extraction
    # Time O(log n), auxiliary O(log n) for recursion.
    def _bubble_down(self, index):
        left_child = 2 * index + 1
        right_child = 2 * index + 2
        smallest = index

        if left_child < len(self.heap) and self.heap[left_child] < self.heap[smallest]:
            smallest = left_child
        if right_child < len(self.heap) and self.heap[right_child] < self.heap[smallest]:
            smallest = right_child
        if smallest != index:
            self._swap(index, smallest)
            self._bubble_down(smallest)

    # Time O(1), auxiliary O(1).
    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]



class PointerBinaryHeap(Heap):
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, value):
            self.value = value
            self.left = None
            self.right = None
            self.parent = None

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.root = None
        self._size = 0

    # Time O(log(n + 1)), auxiliary O(log(n + 1)) for the path string.
    def insert(self, value):
        new_node = self.Node(value)
        if self.root is None:
            self.root = new_node
        else:
            parent = self._find_parent(self._size + 1)  # Find the parent of the next insertion point
            if parent.left is None:
                parent.left = new_node
            else:
                parent.right = new_node
            new_node.parent = parent
            self._bubble_up(new_node)  # Restore heap property
        self._size += 1

    # Time O(log n), auxiliary O(log n) for the path string.
    def extract(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        root_value = self.root.value

        if self._size == 1:
            self.root = None
        else:
            last_node = self._find_node(self._size)  # Find the last node
            self.root.value = last_node.value  # Move last node's value to root
            if last_node.parent.right == last_node:
                last_node.parent.right = None
            else:
                last_node.parent.left = None
            self._bubble_down(self.root)  # Restore heap property
        self._size -= 1
        return root_value

    # Time O(1), auxiliary O(1).
    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        return self.root.value

    # Time O(1), auxiliary O(1).
    def size(self):
        return self._size

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return self._size == 0

    # Restore heap property after insertion
    # Time O(log n), auxiliary O(1).
    def _bubble_up(self, node):
        while node.parent is not None and node.value < node.parent.value:
            self._swap(node, node.parent)
            node = node.parent

    # Restore heap property after extraction
    # Time O(log n), auxiliary O(1).
    def _bubble_down(self, node):
        while node is not None:
            smallest = node
            if node.left is not None and node.left.value < smallest.value:
                smallest = node.left
            if node.right is not None and node.right.value < smallest.value:
                smallest = node.right
            if smallest != node:
                self._swap(node, smallest)
                node = smallest
            else:
                break

    # Time O(1), auxiliary O(1).
    def _swap(self, a, b):
        a.value, b.value = b.value, a.value

    # Find the parent of the next insertion point (1-based index)
    # Time O(log n), auxiliary O(log n) for the 1-based binary path.
    def _find_parent(self, index):
        path = bin(index)[3:]  # Binary path to the node
        current = self.root
        for direction in path[:-1]:
            current = current.left if direction == '0' else current.right
        return current

    # Find the node at a specific 1-based index
    # Time O(log n), auxiliary O(log n) for the 1-based binary path.
    def _find_node(self, index):
        path = bin(index)[3:]  # Binary path to the node
        current = self.root
        for direction in path:
            current = current.left if direction == '0' else current.right
        return current


ArrayHeap = ArrayBinaryHeap
BinaryTreeHeap = PointerBinaryHeap


# Section 3 — d-ary Heap
# A complete d-ary heap keeps up to d children per node. In a zero-based
# array the first child of i is d*i + 1, and the parent is (i-1)//d.
# Increasing d shortens upward paths but makes each downward step inspect
# more children. The array accepts any fixed degree d >= 2.
class DaryHeap(Heap):
    # Time O(1), auxiliary O(1).
    def __init__(self, degree: int = 4):
        if degree < 2:
            raise ValueError("Degree must be at least two")
        self.degree = degree
        self._values = []

    # Time O(1), auxiliary O(1).
    def size(self):
        return len(self._values)

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return not self._values

    # Time O(1), auxiliary O(1).
    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        return self._values[0]

    # Time O(1 + log_d n) amortized, O(n) on growth; auxiliary O(1), O(n) on growth.
    def insert(self, value):
        i = len(self._values)
        self._values.append(value)
        while i:
            parent = (i - 1) // self.degree
            if not value < self._values[parent]:
                break
            self._values[i] = self._values[parent]
            i = parent
        self._values[i] = value

    # Time O(min(n, d * (1 + log_d n))) amortized, O(n) on shrinking;
    # auxiliary O(1), O(n) on resizing.
    def extract(self):
        result = self.peek()
        value = self._values.pop()
        if self._values:
            i = 0
            while True:
                first = self.degree * i + 1
                if first >= len(self._values):
                    break
                smallest = first
                for child in range(first + 1, min(first + self.degree, len(self._values))):
                    if self._values[child] < self._values[smallest]:
                        smallest = child
                if not self._values[smallest] < value:
                    break
                self._values[i] = self._values[smallest]
                i = smallest
            self._values[i] = value
        return result


# Section 4 — Binomial Heap
# A binomial tree of rank r has 2**r nodes and one child of each smaller
# rank. The forest has at most one root per rank. Linking equal ranks
# attaches the larger root below the smaller, like a carry in binary addition.
class BinomialHeap(Heap):
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, value):
            self.value = value
            self.rank = 0
            self.child = None
            self.sibling = None

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._roots = []
        self._size = 0

    # Time O(1), auxiliary O(1).
    def size(self):
        return self._size

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return self._size == 0

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _link(a, b):
        if b.value < a.value:
            a, b = b, a
        b.sibling = a.child
        a.child = b
        a.rank += 1
        return a

    # Time O(log(n + 1)) worst, auxiliary O(log(n + 1)) if the root array grows.
    def _add_tree(self, node):
        while node.rank < len(self._roots) and self._roots[node.rank] is not None:
            other = self._roots[node.rank]
            self._roots[node.rank] = None
            node = self._link(node, other)
        if node.rank == len(self._roots):
            self._roots.append(node)
        else:
            self._roots[node.rank] = node

    # Time O(log(n + 1)) worst, O(1) amortized over insertions on their own;
    # auxiliary O(log(n + 1)) if root-array storage moves.
    def insert(self, value):
        self._add_tree(self.Node(value))
        self._size += 1

    # Time O(log(n + 1)), auxiliary O(1).
    def _minimum(self):
        smallest = None
        for root in self._roots:
            if root is not None and (smallest is None or root.value < smallest.value):
                smallest = root
        if smallest is None:
            raise IndexError("Heap is empty")
        return smallest

    # Time O(log(n + 1)), auxiliary O(1).
    def peek(self):
        return self._minimum().value

    # Time O(log(n + 1)), auxiliary O(log(n + 1)) if the root array resizes.
    def extract(self):
        smallest = self._minimum()
        self._roots[smallest.rank] = None
        self._size -= 1
        node = smallest.child
        while node is not None:
            following = node.sibling
            node.sibling = None
            self._add_tree(node)
            node = following
        while self._roots and self._roots[-1] is None:
            self._roots.pop()
        return smallest.value

    # Time O(log(n + m + 1)), auxiliary O(log(n + m + 1)) on array growth.
    def meld(self, other):
        """Move all nodes from another binomial heap into this one."""
        if other is self:
            raise ValueError("Cannot meld a heap with itself")
        for root in other._roots:
            if root is not None:
                self._add_tree(root)
        self._size += other._size
        other._roots = []
        other._size = 0


# Section 5 — Fibonacci Heap
# Heap-ordered trees occupy a circular doubly linked root list. Insertion
# and meld defer consolidation. Extraction promotes the minimum's children
# and links roots of equal degree. Decrease-key cuts an out-of-order node;
# a non-root losing its first child is marked, and a second loss cuts it.
class FibonacciHeap(Heap):
    class Node:
        # Time O(1), auxiliary O(1).
        def __init__(self, value):
            self.value = value
            self.parent = self.child = None
            self.left = self.right = self
            self.degree = 0
            self.marked = False
            self.active = True

    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._min = None
        self._size = 0

    # Time O(1), auxiliary O(1).
    def size(self):
        return self._size

    # Time O(1), auxiliary O(1).
    def is_empty(self):
        return self._min is None

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _join(a, b):
        if a is None:
            return b
        if b is None:
            return a
        a.right.left, b.right.left = b, a
        a.right, b.right = b.right, a.right
        return a

    # Time O(1), auxiliary O(1).
    @staticmethod
    def _detach(node):
        following = node.right if node.right is not node else None
        node.left.right = node.right
        node.right.left = node.left
        node.left = node.right = node
        return following

    # Time O(1), auxiliary O(1).
    def _add_root(self, node):
        self._join(node, self._min)
        if self._min is None or node.value < self._min.value:
            self._min = node

    # Time O(1), auxiliary O(1) excluding the retained node.
    def insert(self, value):
        node = self.Node(value)
        self._add_root(node)
        self._size += 1
        return node

    # Time O(1), auxiliary O(1).
    def peek(self):
        if self._min is None:
            raise IndexError("Heap is empty")
        return self._min.value

    # Time O(1), auxiliary O(1).
    def meld(self, other):
        """Move all nodes from another Fibonacci heap, including their handles."""
        if other is self:
            raise ValueError("Cannot meld a heap with itself")
        if other._min is not None:
            self._add_root(other._min)
        self._size += other._size
        other._min = None
        other._size = 0

    # Time O(r + log n) for r roots, auxiliary O(log n).
    def _consolidate(self, root):
        ranks = []
        while root is not None:
            node = root
            root = self._detach(node)
            while node.degree < len(ranks) and ranks[node.degree] is not None:
                other = ranks[node.degree]
                ranks[node.degree] = None
                if other.value < node.value:
                    node, other = other, node
                other.parent = node
                other.marked = False
                node.child = self._join(node.child, other)
                node.degree += 1
            while len(ranks) <= node.degree:
                ranks.append(None)
            ranks[node.degree] = node
        for node in ranks:
            if node is not None:
                self._add_root(node)

    # Time O(log(n + 1)) amortized, O(n) worst; auxiliary O(log(n + 1)).
    def extract(self):
        self.peek()
        smallest = self._min
        root = self._detach(smallest)
        child = smallest.child
        if child is not None:
            node = child
            while True:
                node.parent = None
                node.marked = False
                node = node.right
                if node is child:
                    break
        self._min = None
        self._consolidate(self._join(root, child))
        smallest.active = False
        smallest.child = None
        smallest.degree = 0
        self._size -= 1
        return smallest.value

    # Time O(1), auxiliary O(1).
    def _cut(self, node, parent):
        following = self._detach(node)
        if parent.child is node:
            parent.child = following
        parent.degree -= 1
        node.parent = None
        node.marked = False
        self._add_root(node)

    # Time O(1) amortized, O(n) worst; auxiliary O(1).
    def decrease_key(self, node, value):
        """Lower the value of a live handle returned by this heap's insert or meld."""
        if not node.active or node.value < value:
            raise ValueError("Expected a live handle and a nonincreasing value")
        changed = node
        node.value = value
        parent = node.parent
        if parent is not None and value < parent.value:
            self._cut(node, parent)
            node = parent
            while node.parent is not None:
                if not node.marked:
                    node.marked = True
                    break
                parent = node.parent
                self._cut(node, parent)
                node = parent
        if value < self._min.value:
            self._min = changed


# Section 6 — Complexity Analysis
# The complete binary heap has logarithmic height. Array indexing gives
# locality and avoids link storage, while pointer nodes fit incremental
# allocation and use O(log n) path strings. Both store O(n) elements.
# Array sift-up uses constant workspace; recursive sift-down uses a stack.
# Bottom-up construction visits the short subtrees most often: summing
# O(height) over O(n / 2**height) nodes at each height gives O(n) time.
# A d-ary heap trades one level of O(d) child comparisons for reduced
# height, which favors workloads with more insertion than extraction.
# Array resize costs are separate from sifting and can dominate a single call.
# A binomial forest stores O(n) nodes. The number of links in insert, meld
# or extract is bounded by the ranks handled, since each link eliminates
# one root. Insert alone averages O(1) links by the binary-counter argument.
# Fibonacci heaps store O(n) nodes; the child-loss rule gives a Fibonacci
# lower bound on subtree size by degree, so maximum degree is O(log n).
# With potential equal to roots plus twice marked nodes, consolidation
# pays for the root scan, and clearing marks pays for cascading cuts.
# Fibonacci heaps minimize amortized decrease-key work at the cost of
# extra pointer/mark storage and larger constants than simple array heaps.
