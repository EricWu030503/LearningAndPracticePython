# A linked list stores elements in nodes, each of which contains a value and references to
# other nodes. A reference (or link) identifies another object. Unlike an array, nodes
# need not occupy adjacent memory. A singly linked node has a next link; a doubly linked
# node has both next and previous links. A circular list makes the last node link back to
# the first or to a sentinel (a dummy boundary node). Circular and doubly linked describe
# independent properties, so one implementation can belong to both types. A skip list adds
# higher levels of forward links above a sorted base list to speed search.
# Changing a known neighboring link takes constant time, but finding a numbered position
# usually requires following links. Doubly linked nodes allow backward movement at the
# cost of a second reference per node. Skip lists provide expected logarithmic search
# using random levels. Linked structures are useful in List, Stack, Queue, Deque and hash
# table implementations.
