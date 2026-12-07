# A rooted tree consists of nodes connected by edges. One root has no parent; every other
# node has exactly one parent and a unique path from the root. Children are nodes directly
# below a node. A leaf has no children. Depth counts edges from the root; height is the
# maximum depth in a nonempty tree. The degree of a node counts its children.
# General trees allow many children. Binary trees distinguish left and right positions.
# Binary search trees add key ordering; AVL and red-black trees add balance rules to keep
# search paths short. B-trees and B+ trees store multiple keys per node to reduce the
# number of node visits, and B+ trees link leaves for range scans. Segment trees store
# summaries of intervals; Fenwick trees store selected partial sums in an array. Tries
# share the initial characters (prefixes) of strings and compressed tries combine
# consecutive nonbranching edges.
# These types have different goals: hierarchy traversal, ordered lookup, block-oriented
# indexes, changing range sums, or string search. Tree structures may use explicit object
# references or relationships implied by array indices. No single shape or complexity
# bound applies to all trees.
