# Section 1 — Definition and Fundamental Concepts
#
# A Circular Buffer is a fixed-capacity array whose logical order can wrap from the final
# slot back to slot zero. Motivation: removing the first element of a normal array queue
# might shift all later elements, although only the front has changed. Instead, keep
# indices for the first and last active elements. When an index passes the end, modulo
# capacity wraps it back to zero. For capacity 5, indices 3, 4, 0 can represent three
# consecutive logical elements. Size distinguishes an empty buffer from a full one. The
# buffer supports both ends and is useful for bounded queues, deques and streams.


from .static_array import StaticArray


# Section 2 — Implementations

# Implementation 1: Fixed array with wrapping endpoint indices
#
# The StaticArray contains c slots. front identifies the first active element, rear the
# last, and size counts active elements. On an empty buffer endpoint reads are invalid.
# Append advances rear modulo c; append_left moves front backward and sets rear when
# necessary. The two removal operations clear the vacated slot and move the relevant
# endpoint, without shifting other values. Insertion into a full buffer raises an error.
# For c=0 the full check rejects insertion before modulo is evaluated.
class CircularBuffer:
    # Time Complexity: O(c+1)
    # Auxiliary Space Complexity: O(1) excluding retained slots
    def __init__(self, capacity: int):
        self._items = StaticArray(capacity)
        self.front = 0
        self.rear = -1
        self.size = 0

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __len__(self):
        return self.size

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def is_full(self) -> bool:
        return self.size == len(self._items)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def append(self, value):
        if self.is_full():
            raise OverflowError("Buffer is full")
        self.rear = (self.rear + 1) % len(self._items)
        self._items[self.rear] = value
        self.size += 1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def append_left(self, value):
        if self.is_full():
            raise OverflowError("Buffer is full")
        self.front = (self.front - 1) % len(self._items)
        if not self.size:
            self.rear = self.front
        self._items[self.front] = value
        self.size += 1

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def first(self):
        if not self.size:
            raise IndexError("Buffer is empty")
        return self._items[self.front]

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def last(self):
        if not self.size:
            raise IndexError("Buffer is empty")
        return self._items[self.rear]

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop_left(self):
        value = self.first()
        self._items[self.front] = None
        self.front = (self.front + 1) % len(self._items)
        self.size -= 1
        return value

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def pop(self):
        value = self.last()
        self._items[self.rear] = None
        self.rear = (self.rear - 1) % len(self._items)
        self.size -= 1
        return value


# Complexity Analysis — Implementation 1: Fixed array with wrapping endpoint indices
#
# 1. __init__
# Time Complexity: O(c+1). Initializes c slots and three metadata fields.
# Auxiliary Space Complexity: O(1) excluding retained slots. No extra block beyond the
# retained array.
#
# 2. __len__
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). Returns one integer.
#
# 3. is_full
# Time Complexity: O(1). Compares size with capacity.
# Auxiliary Space Complexity: O(1). Two scalar quantities.
#
# 4. append
# Time Complexity: O(1). Checks capacity, advances rear, writes one slot and increments
# size.
# Auxiliary Space Complexity: O(1). Fixed number of indices and references.
#
# 5. append_left
# Time Complexity: O(1). Moves front backward modulo capacity, handles the empty case and
# writes one slot.
# Auxiliary Space Complexity: O(1). No shifting or copying.
#
# 6. first
# Time Complexity: O(1). Validates nonempty state and reads front.
# Auxiliary Space Complexity: O(1). Returns one reference.
#
# 7. last
# Time Complexity: O(1). Validates nonempty state and reads rear.
# Auxiliary Space Complexity: O(1). Returns one reference.
#
# 8. pop_left
# Time Complexity: O(1). Reads and clears one slot, advances front and decrements size.
# Auxiliary Space Complexity: O(1). Retains one returned value and an index.
#
# 9. pop
# Time Complexity: O(1). Reads and clears one slot, moves rear backward and decrements
# size.
# Auxiliary Space Complexity: O(1). Retains one returned value and an index.
#
# Storage Space Complexity and Trade-offs
# O(c+1) storage irrespective of current size. All endpoint changes are constant time; the
# fixed capacity is the trade-off. Verify endpoint invariants when empty and upon reuse;
# report any existing defect rather than changing unrelated behavior.
