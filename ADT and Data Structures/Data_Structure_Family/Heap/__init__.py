# A heap organizes one or more trees under heap order. In a min-heap each
# parent is <= its children; in a max-heap each is >= its children. Reversing
# the comparison reverses which extreme is accessible. Insert adds a value,
# peek reads the extreme, and extract removes it. Heaps support priority
# queues, heapsort and frontier selection in algorithms such as Dijkstra's.
# Heap families differ in their shape constraints and how they maintain order.


# Binary and d-ary heaps use complete trees and can use dense arrays with
# predictable navigation. Binomial and Fibonacci heaps use heap-ordered
# forests to support melding. Binomial heaps consolidate by rank eagerly.
# Fibonacci heaps defer work and favor frequent decrease-key operations,
# with extra pointers and marks and larger constants than array heaps.
