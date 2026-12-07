# Shared binary search within a sorted array of keys. A lower bound is the first index
# whose key is not less than the target. An upper bound is the first index whose key is
# greater than the target. The right argument selects which bound to return. A half-open
# interval [low, high) contains the candidate positions; each comparison discards about
# half of it. Equal ordered keys are recognized using strict less-than comparisons in both
# directions.
# Use these labels directly above _position: Time Complexity: O(log(m+1)+1); Auxiliary
# Space Complexity: O(1), where m is the number of keys in this node. Each iteration
# halves the remaining interval, and only a fixed number of indices are stored.
# Use these labels directly above _matches: Time Complexity: O(1); Auxiliary Space
# Complexity: O(1). Given a lower-bound index, one boundary test and comparison determine
# whether the target exists. No array is copied.


"""Binary searches within sorted B-tree and B+ tree nodes."""


# Time Complexity: O(log(m+1)+1)
# Auxiliary Space Complexity: O(1)
def _position(keys, key, right=False):
    low, high = 0, len(keys)
    while low < high:
        middle = (low + high) // 2
        if keys[middle] < key or (right and not key < keys[middle]):
            low = middle + 1
        else:
            high = middle
    return low


# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
def _matches(keys, index, key):
    return index < len(keys) and not key < keys[index]
