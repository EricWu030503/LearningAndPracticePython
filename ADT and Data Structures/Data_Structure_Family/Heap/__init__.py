# A heap maintains an ordering between a parent and its children. In a min heap, every
# parent is no greater than its children; in a max heap, every parent is no smaller.
# Following a path from a root therefore leads away from an extreme. A single-tree heap
# has its extreme at the root; a collection of trees (a forest) can find the extreme among
# its roots. Peek reads the extreme, extract removes it, and insert adds an element. A
# priority queue retrieves items according to priority and can use a heap as its storage.
# Binary and d-ary heaps fill levels from left to right, giving a compact array layout and
# short paths. Binomial heaps organize trees by rank (a number describing their size) and
# merge equal ranks. Fibonacci heaps postpone these merges, which makes changing a
# priority to a smaller value inexpensive on an amortized basis. Meld means combining two
# heaps. The existing nonbinary heap implementations are min-order; this task adds both
# orders only to Binary Heap. Heaps support priority queues, sorting, top-k selection and
# shortest-path frontiers.
