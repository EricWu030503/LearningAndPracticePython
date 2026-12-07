"""Binary searches within sorted B-tree and B+ tree nodes."""


# Time O(log m), auxiliary O(1), where m is the number of keys in this list.
def _position(keys, key, right=False):
    low, high = 0, len(keys)
    while low < high:
        middle = (low + high) // 2
        if keys[middle] < key or (right and not key < keys[middle]):
            low = middle + 1
        else:
            high = middle
    return low


# Time O(1), auxiliary O(1). Position must be a lower bound.
def _matches(keys, index, key):
    return index < len(keys) and not key < keys[index]
