# An array stores homogeneous slots addressable by integer offset. A Python list
# here supplies fixed blocks of reference slots, whose referenced objects can be
# anywhere in memory. Arrays support lists, stacks, heaps, and indexed tables.
# A static array fixes capacity; a dynamic array copies into a larger block.
# A circular buffer reuses slots at the front of a fixed block after removal.


# Static arrays and circular buffers reserve capacity for bounded workloads.
# Dynamic arrays trade spare capacity and occasional copying for growth.
# All three reuse indexed slots. Their invariants determine which slots are
# active and whether logical order coincides with physical order.
