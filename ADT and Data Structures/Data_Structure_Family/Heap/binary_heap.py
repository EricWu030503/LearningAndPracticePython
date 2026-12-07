# Section 1 — Binary Heap Definition
# A complete binary tree fills every level except possibly the last, which
# fills left to right.
# A binary heap combines this shape with heap order. Insertion extends the
# last level and restores order. Extraction replaces the root and restores
# order after removing the final node. Both implementations expose the
# minimum under their input ordering and suit priority queues.

from ._interface import Heap


# Section 2 — Array-based Binary Heap
# In the dense zero-based array, children of i are
# 2*i+1 and 2*i+2, and the parent is (i-1)//2. Inserting at the last
# position preserves shape; sifting up restores order. Extraction moves the
# last value to the root and sifts it down through its smaller child.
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


# Section 3 — Pointer-based Binary Heap
# The pointer representation follows a 1-based position's binary digits:
# after the leading 1, a 0 moves left and a 1 moves right. It stores parent
# links for sifting up and uses explicit links rather than slot arithmetic.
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


# Section 4 — Complexity Analysis
# The complete binary heap has logarithmic height. Array indexing gives
# locality and avoids link storage, while pointer nodes fit incremental
# allocation and use O(log n) path strings. Both store O(n) elements.
# Array sift-up uses constant workspace; recursive sift-down uses a stack.
# Bottom-up construction visits the short subtrees most often: summing
# O(height) over O(n / 2**height) nodes at each height gives O(n) time.
# Array resize costs are separate from sifting and can dominate a single call.
