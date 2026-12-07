# Section 1 — Definition and Fundamental Concepts
#
# An AVL Tree is a Binary Search Tree that maintains a height balance condition. Recall:
# in a BST every left key is smaller and every right key larger. Height is the length of
# the longest downward path; this implementation counts height in nodes, so None has
# height 0 and a leaf height 1. Balance factor is height(left)-height(right). At every
# node it must be -1, 0 or 1. The purpose is to prevent a long chain from making lookup
# linear. After insertion or deletion, ancestors may become unbalanced. A rotation changes
# local parent-child links while preserving the sorted inorder sequence. For a right
# rotation at y with left child x, x becomes the new subtree root, y becomes its right
# child and x's old right subtree becomes y's left subtree. The left rotation is the
# mirror operation. If the imbalance is on the left-left or right-right side, one rotation
# suffices; for left-right or right-left, first rotate the child and then the parent.
# Recompute heights after each rotation. The shape invariant plus BST order ensures
# efficient ordered map and set operations.


from .binary_search_tree import BinarySearchTree


# Section 2 — Implementations

# Implementation 1: BST nodes with cached heights and single/double rotations
#
# Reuse the BinarySearchTree code for lookup, insertion, deletion and inorder. The
# inherited _rebuild visits affected ancestors bottom-up; its _balance hook updates cached
# heights and restores balance. The balance routine checks which child's subtree is taller
# before choosing rotation direction. No whole-tree height recalculation is needed: each
# node stores its height as 1+max(left height,right height). Let n be key count, h height
# in nodes. To prove logarithmic height, define N(h) as the fewest nodes in an AVL of
# height h. N(0)=0, N(1)=1; for h>=2 the shortest permitted children have heights h-1 and
# h-2, so N(h)=1+N(h-1)+N(h-2). Thus N(h)>=2*N(h-2)+1, growing at least exponentially in
# h. Since n>=N(h), h=O(log(n+1)+1).
class AVLTree(BinarySearchTree):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _height(node):
        return 0 if node is None else node.height

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _update_height(self, node):
        node.height = 1 + max(self._height(node.left), self._height(node.right))

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _rotate_left(self, node):
        pivot = node.right
        node.right, pivot.left = pivot.left, node
        self._update_height(node)
        self._update_height(pivot)
        return pivot

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _rotate_right(self, node):
        pivot = node.left
        node.left, pivot.right = pivot.right, node
        self._update_height(node)
        self._update_height(pivot)
        return pivot

    # Time Complexity: O(1) per ancestor
    # Auxiliary Space Complexity: O(1)
    def _balance(self, node):
        self._update_height(node)
        difference = self._height(node.left) - self._height(node.right)
        if difference > 1:
            if self._height(node.left.left) < self._height(node.left.right):
                node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if difference < -1:
            if self._height(node.right.right) < self._height(node.right.left):
                node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        return node


# Complexity Analysis — Implementation 1: BST nodes with cached heights and single/double
# rotations
#
# 1. __init__ (inherited)
# Time Complexity: O(1). Initializes empty root and size.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). One integer.
#
# 3. _height
# Time Complexity: O(1). Reads cached field or returns zero for None.
# Auxiliary Space Complexity: O(1). Does not traverse subtree.
#
# 4. _update_height
# Time Complexity: O(1). Reads two child heights and writes one height.
# Auxiliary Space Complexity: O(1). Fixed scalar state.
#
# 5. _rotate_left
# Time Complexity: O(1). Reassigns a fixed set of links, recomputes the two affected
# heights. Inorder ordering is unchanged.
# Auxiliary Space Complexity: O(1). Two node references and constant metadata.
#
# 6. _rotate_right
# Time Complexity: O(1). Mirror of left rotation: reconnects a fixed number of links and
# heights.
# Auxiliary Space Complexity: O(1). No copied subtree.
#
# 7. _balance
# Time Complexity: O(1) per ancestor. Computes factor and performs at most two rotations
# to restore local balance.
# Auxiliary Space Complexity: O(1). Fixed references, no recursion in this method.
#
# 8. get (inherited)
# Time Complexity: O(log(n+1)+1). Follows one path of logarithmic height.
# Auxiliary Space Complexity: O(1). Iterative current pointer.
#
# 9. _path_to (inherited)
# Time Complexity: O(log(n+1)+1). Records ancestors on one logarithmic path.
# Auxiliary Space Complexity: O(log(n+1)+1). Stores one pair per ancestor.
#
# 10. _rebuild (inherited)
# Time Complexity: O(log(n+1)+1). Visits each ancestor once with constant-cost balance
# work.
# Auxiliary Space Complexity: O(1) beyond supplied path. Iterates existing path without
# another list.
#
# 11. put (inherited)
# Time Complexity: O(log(n+1)+1). Searches, attaches/updates and repairs each ancestor;
# each visit constant.
# Auxiliary Space Complexity: O(log(n+1)+1). Explicit ancestor path, not recursive calls.
#
# 12. remove (inherited)
# Time Complexity: O(log(n+1)+1). Searches, optionally finds successor, reconnects and
# balances along the path.
# Auxiliary Space Complexity: O(log(n+1)+1). Explicit path has logarithmic length.
#
# 13. _minimum (inherited)
# Time Complexity: O(log(n+1)+1). Follows left links down one path.
# Auxiliary Space Complexity: O(1). One pointer.
#
# 14. items (inherited)
# Time Complexity: O(n+1) to consume. Yields every key via inorder.
# Auxiliary Space Complexity: O(log(n+1)+1). Traversal stack bounded by AVL height.
#
# Storage Space Complexity and Trade-offs
# O(n+1) retained nodes including one cached height each. Compared with plain BST,
# rotations and height updates add constant work per ancestor but guarantee logarithmic
# search paths.
