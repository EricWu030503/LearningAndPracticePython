# A rooted tree connects nodes by parent-child edges. Every node but the root
# has one parent, with a unique path from the root. Height is the longest
# root-to-leaf path; degree counts children. Trees organize hierarchies,
# ordered maps and sets, disk indexes, and interval aggregates. They may
# use explicit links or implicit positions in an array.


# General and binary trees provide explicit hierarchies and traversal.
# Binary search trees add ordering. AVL height balance and red-black
# color constraints keep search paths logarithmic. B and B+ trees fit
# many keys per node to reduce the number of visited nodes, with B+
# leaves supporting sequential range scans.
#
# Segment and Fenwick trees index intervals in arrays. Both build in
# linear time and support logarithmic updates and sum queries. Fenwick
# uses fewer slots for sums, while a segment tree can also maintain
# associative aggregates that lack an inverse. Tries share string
# prefixes in paths and can compress nonbranching paths into one edge.
