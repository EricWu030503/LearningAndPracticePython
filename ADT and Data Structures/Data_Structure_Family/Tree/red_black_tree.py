# Section 1 — Definition and Fundamental Concepts
#
# A Red-Black Tree is a BST with a color associated with each node/link to constrain its
# shape. Each node is red or black; missing children are treated as black. A standard
# red-black tree has a black root, no red node with a red child, and the same count of
# black nodes on every path from a node to an empty child. The number of black nodes on
# such a path is called black height. This implementation uses the Left-Leaning Red-Black
# (LLRB) variant: a red link represents the two connected keys of one conceptual 3-node
# and must lean left in a finished tree. A 2-3 tree is a balanced search tree whose nodes
# contain one key with two children or two keys with three children, with leaves at equal
# depth. The black nodes encode these conceptual nodes; joining a black node with its red
# left child represents two keys in one conceptual node. This gives another way to
# understand why the colors maintain short paths.
# A rotation changes parent-child links without changing key order. A color flip changes a
# node's color and its children's colors, representing splitting or merging a conceptual
# multi-key node. Insertion adds a red leaf, repairs right-leaning red links, consecutive
# left red links and pairs of red children, then makes root black. Deletion must avoid
# removing the only key from a conceptual 2-node without first borrowing/merging; this
# implementation moves red links toward the chosen descent and repairs invariants on
# return. The colors do not determine priority; they control balance.


from .binary_search_tree import BinarySearchTree
from .binary_tree import BinaryTreeNode


# Section 2 — Implementations

# Implementation 1: Left-leaning Red-Black Tree with recursive edits
#
# Reuse BinaryTreeNode, inherited iterative get and inorder items. _red treats None as
# black. A left rotation turns a right-leaning red link into a left-leaning one; right
# rotation fixes two consecutive left-red links; colors are transferred so the new root
# inherits the old subtree color and the old root becomes red. A flip toggles
# parent/children colors. During delete, _move_red_left or _move_red_right uses flips and
# rotations to make the descent safe. Removing a two-child key uses its successor and
# deletes that successor from the right subtree. After an edit, _balance repairs local
# ordering of red links and the public operation makes the root black. Let n be key count,
# h height and b black height. A subtree with black height b has at least 2^b-1 internal
# nodes (induction over its two children); no consecutive red nodes means a path has at
# most about twice as many nodes as black nodes. Hence h<=2*log2(n+1) up to
# convention-dependent constants.
class RedBlackTree(BinarySearchTree):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _red(node):
        return node is not None and node.red

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _rotate_left(node):
        pivot = node.right
        node.right, pivot.left = pivot.left, node
        pivot.red, node.red = node.red, True
        return pivot

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _rotate_right(node):
        pivot = node.left
        node.left, pivot.right = pivot.right, node
        pivot.red, node.red = node.red, True
        return pivot

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _flip(node):
        node.red = not node.red
        node.left.red = not node.left.red
        node.right.red = not node.right.red

    # Time Complexity: O(1) per node
    # Auxiliary Space Complexity: O(1)
    def _balance(self, node):
        if self._red(node.right) and not self._red(node.left):
            node = self._rotate_left(node)
        if self._red(node.left) and self._red(node.left.left):
            node = self._rotate_right(node)
        if self._red(node.left) and self._red(node.right):
            self._flip(node)
        return node

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
    def put(self, key, value):
        self.root = self._insert(self.root, key, value)
        self.root.red = False

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
    def _insert(self, node, key, value):
        if node is None:
            self._size += 1
            return BinaryTreeNode(key, value, red=True)
        if key < node.key:
            node.left = self._insert(node.left, key, value)
        elif node.key < key:
            node.right = self._insert(node.right, key, value)
        else:
            node.value = value
        return self._balance(node)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _move_red_left(self, node):
        self._flip(node)
        if self._red(node.right.left):
            node.right = self._rotate_right(node.right)
            node = self._rotate_left(node)
            self._flip(node)
        return node

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _move_red_right(self, node):
        self._flip(node)
        if self._red(node.left.left):
            node = self._rotate_right(node)
            self._flip(node)
        return node

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
    def remove(self, key):
        value = self.get(key)
        if not self._red(self.root.left) and not self._red(self.root.right):
            self.root.red = True
        self.root = self._delete(self.root, key)
        if self.root is not None:
            self.root.red = False
        self._size -= 1
        return value

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
    def _delete_min(self, node):
        if node.left is None:
            return None
        if not self._red(node.left) and not self._red(node.left.left):
            node = self._move_red_left(node)
        node.left = self._delete_min(node.left)
        return self._balance(node)

    # Time Complexity: O(log(n+1)+1)
    # Auxiliary Space Complexity: O(log(n+1)+1)
    def _delete(self, node, key):
        if key < node.key:
            if not self._red(node.left) and not self._red(node.left.left):
                node = self._move_red_left(node)
            node.left = self._delete(node.left, key)
        else:
            if self._red(node.left):
                node = self._rotate_right(node)
            if not node.key < key and node.right is None:
                return None
            if not self._red(node.right) and not self._red(node.right.left):
                node = self._move_red_right(node)
            if not node.key < key:
                successor = self._minimum(node.right)
                node.key, node.value = successor.key, successor.value
                node.right = self._delete_min(node.right)
            else:
                node.right = self._delete(node.right, key)
        return self._balance(node)


# Complexity Analysis — Implementation 1: Left-leaning Red-Black Tree with recursive edits
#
# 1. __init__ (inherited)
# Time Complexity: O(1). Creates empty tree and size metadata.
# Auxiliary Space Complexity: O(1). Fixed fields.
#
# 2. __len__ (inherited)
# Time Complexity: O(1). Reads size.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 3. _red
# Time Complexity: O(1). Checks node existence and color flag.
# Auxiliary Space Complexity: O(1). No traversal.
#
# 4. _rotate_left
# Time Complexity: O(1). Reconnects two nodes and a middle subtree, then adjusts two color
# fields.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 5. _rotate_right
# Time Complexity: O(1). Mirror operation with left child as pivot.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 6. _flip
# Time Complexity: O(1). Toggles three color flags under the helper's preconditions.
# Auxiliary Space Complexity: O(1). No copied nodes.
#
# 7. _balance
# Time Complexity: O(1) per node. Performs a fixed number of local rotations and flips.
# Auxiliary Space Complexity: O(1). Fixed workspace.
#
# 8. put
# Time Complexity: O(log(n+1)+1). Recursively inserts/updates along one path and resets
# root black.
# Auxiliary Space Complexity: O(log(n+1)+1). Recursive frames along logarithmic height.
#
# 9. _insert
# Time Complexity: O(log(n+1)+1). Descends by key comparisons, creates red leaf if
# missing, balances at each returning ancestor.
# Auxiliary Space Complexity: O(log(n+1)+1). Constant state per recursive frame.
#
# 10. _move_red_left
# Time Complexity: O(1). Flips colors and, when required, rotates right child then parent
# and flips again.
# Auxiliary Space Complexity: O(1). Bounded local work and fixed references.
#
# 11. _move_red_right
# Time Complexity: O(1). Flips and optionally rotates parent to prepare right descent.
# Auxiliary Space Complexity: O(1). Bounded local work.
#
# 12. remove
# Time Complexity: O(log(n+1)+1). Finds existing value, prepares root, invokes delete and
# restores black root. A constant number of logarithmic paths is still logarithmic.
# Auxiliary Space Complexity: O(log(n+1)+1). Recursion stack of deletion.
#
# 13. _delete_min
# Time Complexity: O(log(n+1)+1). Descends left, moves red link if necessary, removes
# minimum and balances on return.
# Auxiliary Space Complexity: O(log(n+1)+1). One frame per level.
#
# 14. _delete
# Time Complexity: O(log(n+1)+1). Descends toward target while ensuring child is suitable
# for deletion; successor replacement may add a descent within right subtree. Each path is
# logarithmic and each level does constant local work.
# Auxiliary Space Complexity: O(log(n+1)+1). Recursive stack bounded by tree height.
#
# 15. get (inherited)
# Time Complexity: O(log(n+1)+1). Compares keys down one path.
# Auxiliary Space Complexity: O(1). Iterative node reference.
#
# 16. _minimum (inherited)
# Time Complexity: O(log(n+1)+1). Follows left links.
# Auxiliary Space Complexity: O(1). One pointer.
#
# 17. items (inherited)
# Time Complexity: O(n+1) to consume. Visits every node in order.
# Auxiliary Space Complexity: O(log(n+1)+1). Inorder stack bounded by height.
#
# 18. _path_to (inherited helper, not used by recursive edits)
# Time Complexity: O(log(n+1)+1). Records one search path if called.
# Auxiliary Space Complexity: O(log(n+1)+1). Ancestor list.
#
# 19. _rebuild (inherited helper, not used by recursive edits)
# Time Complexity: O(log(n+1)+1). Walks path and invokes constant-cost local balance if
# called with valid path.
# Auxiliary Space Complexity: O(1) beyond supplied path. Reuses supplied list.
#
# Storage Space Complexity and Trade-offs
# O(n+1) retained nodes with color fields. The balance guarantee applies to valid
# completed operations. Compared with AVL, color-based balance is a different invariant,
# not a different key ordering; both maintain logarithmic paths.
