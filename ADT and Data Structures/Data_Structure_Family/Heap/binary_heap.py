# Section 1 — Definition and Fundamental Concepts
#
# Motivation: suppose tasks arrive over time and we repeatedly need the task with the
# highest priority. An unsorted array requires a scan to find an extreme. A Binary Heap
# keeps an extreme immediately accessible and repairs order along a short path after an
# edit.
# A Binary Tree is a tree in which a node has at most two children, called left and right.
# The root has no parent; a leaf has no children. Depth counts edges from the root, and
# height is the largest depth. A Complete Binary Tree fills every level except possibly
# the last; the last level fills left to right with no gaps. For n>=1, its height is
# floor(log2(n)): depth h first appears at 2^h nodes and the last node lies before
# 2^(h+1). A Binary Heap is a Complete Binary Tree satisfying a consistent Heap Order
# Property. These two properties are jointly necessary and sufficient.
# Min Heap: every parent is <= each child, so values along any downward path are
# nondecreasing; the root is a minimum. Max Heap: every parent is >= each child, so values
# along a downward path are nonincreasing; the root is a maximum. For example, a max heap
# in level order [16,14,10,8,7,9,3] has root 16, children 14 and 10, and leaves 8,7,9,3. A
# min heap example is [3,7,9,8,14,10,16]. Siblings need not be ordered. Nodes in unrelated
# branches need not be ordered. A heap is not a completely sorted sequence or a binary
# search tree. Searching for an arbitrary value can require O(n) visits.
# An invariant is a property maintained whenever the structure is valid. Insertion and
# extraction maintain both complete shape and chosen heap order. Peek reads root; insert
# adds a value; extract removes root and returns it; size counts elements; is_empty tests
# whether size is zero.
# Sift Up (Bubble Up): put a new element at the next complete-tree position. In min mode,
# swap with parent while smaller; in max mode, while larger. The old parent remains
# correctly ordered with descendants after moving down because it was ordered before the
# insertion. Only the new element may violate its relationship with its next parent. Stop
# at root or valid parent relation.
# Sift Down (Bubble Down): replace the removed root with the last leaf's value and delete
# the last position. Complete shape is preserved. The two child subtrees already obey heap
# order. Choose the smaller child in min mode, larger child in max mode, and exchange only
# if that child should precede the current value. This restores order against both
# children; choosing the other child could leave an immediate violation. Continue along
# the affected path until no child exists or the current value is correctly ordered.
# Preconditions: child subtrees obey the same order. Postcondition: the subtree rooted at
# the starting node obeys that order. Shape never changes during exchanges.
# Heap order and physical representation are independent. An array can encode positions
# implicitly, while pointer-based nodes store explicit references. Each representation
# supports both min and max order. Applications include priority queues, heapsort, top-k
# selection, scheduling, event simulation and shortest-path algorithms. A priority queue
# retrieves items by priority rather than insertion order.


from ._interface import Heap


# Section 2 — Implementations

# Implementation 1: Array-based Binary Heap — Min and Max orders
#
# Store nodes in breadth-first order (level by level, left to right). For zero-based
# position i, left child is 2*i+1, right child 2*i+2 and parent (i-1)//2 for i>0. An index
# is valid only when less than the active size. All indices from floor(n/2) onward are
# leaves. Append a new value then bubble up. Extract saves root, pops last value and,
# unless now empty, places it at index zero and bubbles down. Both order variants share
# these operations using a strict order predicate; use a<b for minimum and b<a for
# maximum. The original class and ArrayHeap alias default to minimum order. The explicitly
# named wrappers fix the order so a caller can tell which extreme is returned.
# Building from an existing collection: copy values into the array. Leaves already obey
# heap order, so begin at n//2-1 and repair parents in reverse index order. When repairing
# a parent, both children have already been repaired or are leaves. By induction the root
# subtree becomes a valid heap. The current array implementation uses an iterative upward
# loop and recursive downward repair. Let n denote heap size before an operation
# (constructor n is the number of supplied values). Assume constant-cost comparisons.

# Time Complexity: O(1) assuming constant-cost comparison
# Auxiliary Space Complexity: O(1)
def _precedes(a, b, max_order):
    return b < a if max_order else a < b

class ArrayBinaryHeap(Heap):
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(log(n+1)+1) excluding retained array
    def __init__(self, values=(), *, _max_order=False):
        self._max_order = _max_order
        self.heap = list(values)
        # Leaves already satisfy heap order. Work backward through parents.
        for index in range(len(self.heap) // 2 - 1, -1, -1):
            self._bubble_down(index)

    # Time Complexity: O(log(n+1)+1) amortized, O(n+1) worst case on growth
    # Auxiliary Space Complexity: O(1) normally, O(n+1) if backing list reallocates
    def insert(self, value):
        self.heap.append(value)  # Add to the end of the array
        self._bubble_up(len(self.heap) - 1)  # Restore the heap property

    # Time Complexity: O(log(n+1)+1) amortized, O(n+1) worst case on shrinking
    # Auxiliary Space Complexity: O(log(n+1)+1) normally, O(n+1) if backing list reallocates
    def extract(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        root = self.heap[0]  # The root element
        last = self.heap.pop()  # Remove the last element
        if not self.is_empty():
            self.heap[0] = last  # Move the last element to the root
            self._bubble_down(0)  # Restore the heap property
        return root

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        return self.heap[0]

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def size(self):
        return len(self.heap)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return len(self.heap) == 0

    # Restore heap property after insertion
    # Time Complexity: O(log(n+1)+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _bubble_up(self, index):
        parent = (index - 1) // 2
        while index > 0 and _precedes(self.heap[index], self.heap[parent], self._max_order):
            self._swap(index, parent)
            index = parent
            parent = (index - 1) // 2

    # Restore heap property after extraction
    # Time Complexity: O(log(n+1)+1) worst case
    # Auxiliary Space Complexity: O(log(n+1)+1) worst case
    def _bubble_down(self, index):
        left_child = 2 * index + 1
        right_child = 2 * index + 2
        smallest = index

        if left_child < len(self.heap) and _precedes(self.heap[left_child], self.heap[smallest], self._max_order):
            smallest = left_child
        if right_child < len(self.heap) and _precedes(self.heap[right_child], self.heap[smallest], self._max_order):
            smallest = right_child
        if smallest != index:
            self._swap(index, smallest)
            self._bubble_down(smallest)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]

class ArrayMinBinaryHeap(ArrayBinaryHeap):
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(log(n+1)+1) excluding retained array
    def __init__(self, values=()):
        super().__init__(values)

class ArrayMaxBinaryHeap(ArrayBinaryHeap):
    # Time Complexity: O(n+1)
    # Auxiliary Space Complexity: O(log(n+1)+1) excluding retained array
    def __init__(self, values=()):
        super().__init__(values, _max_order=True)


# Complexity Analysis — Implementation 1: Array-based Binary Heap — Min and Max orders
#
# 1. __init__
# Time Complexity: O(n+1). Copies n values and builds bottom-up. A node at height k above
# its deepest leaf needs at most k exchanges. There are at most O(n/2^k) nodes of height
# at least k. Sum work across heights as O(sum_{k>=1} n/2^k)=O(n), plus O(n)
# copying/parent visits. This is tighter than multiplying n by the maximum height.
# Auxiliary Space Complexity: O(log(n+1)+1) excluding retained array. Recursive repairs
# happen one at a time; their deepest stack has O(log(n+1)+1) frames.
#
# 2. insert
# Time Complexity: O(log(n+1)+1) amortized, O(n+1) worst case on growth. Appends in
# amortized constant time then climbs at most the height of the tree. Python list growth
# occasionally copies references.
# Auxiliary Space Complexity: O(1) normally, O(n+1) if backing list reallocates. Upward
# loop uses fixed indices; resizing may need temporary backing storage.
#
# 3. extract
# Time Complexity: O(log(n+1)+1) amortized, O(n+1) worst case on shrinking. Saves root and
# pops last, then repairs at most one path. Empty and singleton cases avoid unnecessary
# repair. List pop is amortized constant, but a resize can copy storage.
# Auxiliary Space Complexity: O(log(n+1)+1) normally, O(n+1) if backing list reallocates.
# Recursive downward repair has one constant-size frame per level; resize can dominate.
#
# 4. peek
# Time Complexity: O(1). Root is stored at index zero; checks empty state and reads it.
# Auxiliary Space Complexity: O(1). One reference.
#
# 5. size
# Time Complexity: O(1). Reads list length.
# Auxiliary Space Complexity: O(1). One integer.
#
# 6. is_empty
# Time Complexity: O(1). Checks length.
# Auxiliary Space Complexity: O(1). Constant scalar state.
#
# 7. _bubble_up
# Time Complexity: O(log(n+1)+1) worst case. Repeatedly computes parent and moves one
# level upward only when order is violated.
# Auxiliary Space Complexity: O(1). One loop frame and fixed indices.
#
# 8. _bubble_down
# Time Complexity: O(log(n+1)+1) worst case. Checks at most two children, chooses the one
# that precedes the other in selected order, swaps if needed, then recursively repairs
# that child. Stops at a valid relation or leaf.
# Auxiliary Space Complexity: O(log(n+1)+1) worst case. Each recursive call retains a
# fixed number of indices until return; at most one call per level.
#
# 9. _swap
# Time Complexity: O(1). Exchanges two stored references.
# Auxiliary Space Complexity: O(1). A fixed number of temporaries.
#
# 10. _precedes (new shared ordering helper)
# Time Complexity: O(1). Evaluates one comparison in the chosen direction.
# Auxiliary Space Complexity: O(1). No copy or traversal.
#
# 11. Named wrapper constructors
# Time Complexity: Same as __init__. Select a fixed order and delegate to the shared
# constructor; no second build.
# Auxiliary Space Complexity: Same as __init__. No additional asymptotic memory beyond
# base initialization.
#
# Storage Space Complexity and Trade-offs
# O(n+1) retained array slots under standard Python list allocation behavior, with spare
# capacity. Dense indexing avoids parent/child link storage. Min and max order have
# identical bounds. Recursive downward repair uses more workspace than an iterative
# version; preserve this existing choice.


# Implementation 2: Pointer-based Binary Heap — Min and Max orders
#
# Each node stores value, left, right and parent references. The root reference and a size
# counter are retained. To preserve complete shape without an array, number positions
# starting at 1. The binary digits of a position describe the path from root after
# removing the leading 1: 0 means left, 1 means right. Example: position 6 is binary 110,
# so go right then left. To insert at size+1, follow all but the final digit to find its
# parent; choose its available child position. To extract, locate position size, move its
# value to root, and detach that last node. Bubble up follows parent links; bubble down
# inspects children and walks downward iteratively. The min and max variants differ only
# in the shared order predicate, not in the shape or navigation. Original
# PointerBinaryHeap and BinaryTreeHeap names keep minimum-order behavior. Let n be heap
# size.
class PointerBinaryHeap(Heap):
    class Node:
        # Time Complexity: O(1)
        # Auxiliary Space Complexity: O(1)
        def __init__(self, value):
            self.value = value
            self.left = None
            self.right = None
            self.parent = None

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, *, _max_order=False):
        self._max_order = _max_order
        self.root = None
        self._size = 0

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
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

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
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

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def peek(self):
        if self.is_empty():
            raise IndexError("Heap is empty")
        return self.root.value

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def size(self):
        return self._size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_empty(self):
        return self._size == 0

    # Restore heap property after insertion
    # Time Complexity: O(log(n+1)+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _bubble_up(self, node):
        while node.parent is not None and _precedes(node.value, node.parent.value, self._max_order):
            self._swap(node, node.parent)
            node = node.parent

    # Restore heap property after extraction
    # Time Complexity: O(log(n+1)+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _bubble_down(self, node):
        while node is not None:
            smallest = node
            if node.left is not None and _precedes(node.left.value, smallest.value, self._max_order):
                smallest = node.left
            if node.right is not None and _precedes(node.right.value, smallest.value, self._max_order):
                smallest = node.right
            if smallest != node:
                self._swap(node, smallest)
                node = smallest
            else:
                break

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _swap(self, a, b):
        a.value, b.value = b.value, a.value

    # Find the parent of the next insertion point (1-based index)
    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
    def _find_parent(self, index):
        path = bin(index)[3:]  # Binary path to the node
        current = self.root
        for direction in path[:-1]:
            current = current.left if direction == '0' else current.right
        return current

    # Find the node at a specific 1-based index
    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
    def _find_node(self, index):
        path = bin(index)[3:]  # Binary path to the node
        current = self.root
        for direction in path:
            current = current.left if direction == '0' else current.right
        return current

class PointerMinBinaryHeap(PointerBinaryHeap):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        super().__init__()

class PointerMaxBinaryHeap(PointerBinaryHeap):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        super().__init__(_max_order=True)


# Complexity Analysis — Implementation 2: Pointer-based Binary Heap — Min and Max orders
#
# 1. Node.__init__
# Time Complexity: O(1). Initializes value and three links.
# Auxiliary Space Complexity: O(1). A single retained node.
#
# 2. __init__
# Time Complexity: O(1). Initializes empty root and size.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 3. insert
# Time Complexity: O(log(n+1)+1). Finds the insertion parent by its binary path, attaches
# a new node, then sifts upward at most tree height.
# Auxiliary Space Complexity: O(log(n+1)+1). Path conversion stores a binary string of
# logarithmic length; sifting itself is iterative with constant workspace.
#
# 4. extract
# Time Complexity: O(log(n+1)+1). Handles singleton directly; otherwise finds last node,
# detaches it, copies its value to root and follows one downward path.
# Auxiliary Space Complexity: O(log(n+1)+1). Position-to-binary path uses logarithmic
# space; the downward loop uses fixed references.
#
# 5. peek
# Time Complexity: O(1). Checks root and reads its value.
# Auxiliary Space Complexity: O(1). Constant references.
#
# 6. size
# Time Complexity: O(1). Reads stored counter.
# Auxiliary Space Complexity: O(1). One integer.
#
# 7. is_empty
# Time Complexity: O(1). Tests size zero.
# Auxiliary Space Complexity: O(1). Constant scalar state.
#
# 8. _bubble_up
# Time Complexity: O(log(n+1)+1) worst case. Follows parent links and swaps values while
# order is violated.
# Auxiliary Space Complexity: O(1). Reuses one node reference.
#
# 9. _bubble_down
# Time Complexity: O(log(n+1)+1) worst case. Chooses the preferred child, swaps if
# necessary, and follows that child.
# Auxiliary Space Complexity: O(1). Iterative loop keeps only fixed references.
#
# 10. _swap
# Time Complexity: O(1). Exchanges the two node values, not their structural links.
# Auxiliary Space Complexity: O(1). Fixed temporaries.
#
# 11. _find_parent
# Time Complexity: O(log(n+1)+1). Converts one-based position to binary, removes leading
# bit and walks all but last direction.
# Auxiliary Space Complexity: O(log(n+1)+1). Binary string and slice have logarithmic
# length.
#
# 12. _find_node
# Time Complexity: O(log(n+1)+1). Converts one-based position to binary and follows each
# direction after leading bit.
# Auxiliary Space Complexity: O(log(n+1)+1). Binary string has logarithmic length.
#
# 13. _precedes (new shared ordering helper)
# Time Complexity: O(1). Uses one strict comparison in selected direction.
# Auxiliary Space Complexity: O(1). Fixed temporary state.
#
# 14. Named wrapper constructors
# Time Complexity: O(1). Select fixed order and initialize shared empty representation.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# Storage Space Complexity and Trade-offs
# O(n+1) nodes and metadata, with a fixed number of references per node. Pointer storage
# permits separate allocation and does not require array resizing, but costs link storage
# and logarithmic temporary navigation strings. Both heap orders have the same bounds.

ArrayHeap = ArrayBinaryHeap
BinaryTreeHeap = PointerBinaryHeap
