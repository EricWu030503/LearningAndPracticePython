# An array is a sequence of numbered slots. An index is the integer position of a slot,
# starting at zero here. Access by index is called random access because it does not
# require visiting earlier slots. Conceptually a conventional array stores fixed-width
# slots next to one another; this Python project uses lists of object references as the
# backing block, not contiguous copies of arbitrary objects.
# A Static Array reserves a fixed capacity, the number of available slots. A Dynamic Array
# tracks how many slots are occupied and allocates a larger block when full. A Circular
# Buffer treats the end and beginning of one block as neighbors so endpoint operations do
# not shift the contents. Arrays are useful for List, Stack, Queue, Deque and Heap
# implementations.
# Direct indexing is constant time. Inserting in the middle of an ordered sequence may
# shift many elements. Dynamic growth avoids a fixed limit but occasionally copies the
# entire block. A circular buffer avoids such copies but has a fixed capacity in this
# project.
