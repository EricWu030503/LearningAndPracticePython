# Section 1 — ADT Definition and Fundamental Concepts
#
# A Graph is an ADT representing objects and relationships. A vertex is an object (for
# example, a city); an edge connects two vertices (for example, a road). A directed edge
# goes from source to target; an undirected edge connects both ways. A loop is an edge
# from a vertex to itself. These implementations allow loops and at most one edge payload
# per ordered endpoint pair, so repeated add_edge replaces the existing payload. A payload
# is associated information such as a weight. A neighbor of a vertex is a vertex reachable
# by one outgoing edge. Out-degree counts outgoing edges; an incident edge touches a
# vertex at either endpoint. Removing a vertex must remove all incident edges. A graph
# with few edges relative to the possible pairs is sparse; one with many is dense. V is
# vertex count and E is edge count. The ADT registers hashable vertex keys, adds/removes
# edges, reads edge payloads, and iterates vertices and neighbors. It does not prescribe
# storage. Applications include routes, social networks and dependency analysis. Edge
# lists store triples, adjacency matrices store a cell per ordered pair, adjacency lists
# store outgoing entries per vertex, and adjacency maps use hash tables per vertex. An
# undirected non-loop edge is stored as two directed records (arcs) here; a loop is stored
# once. This changes counts by at most a constant factor.


from abc import ABC, abstractmethod
from dataclasses import dataclass

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Hash_Table.chaining_hash_table import SeparateChainingHashTable


# Section 2 — Abstract Interface
# Preserve the abstract methods and their behavioral contracts.
class Graph(ABC):
    @abstractmethod
    def add_vertex(self, vertex) -> bool:
        """Register a hashable vertex, returning whether it was added."""

    @abstractmethod
    def remove_vertex(self, vertex):
        """Remove the vertex and its incident edges, or raise KeyError."""

    @abstractmethod
    def vertices(self):
        """Yield the graph's vertices in unspecified order."""

    @abstractmethod
    def add_edge(self, source, target, value=None):
        """Store or replace the edge payload. Both vertices must exist."""

    @abstractmethod
    def get_edge(self, source, target):
        """Return the edge payload or raise KeyError for missing data."""

    @abstractmethod
    def remove_edge(self, source, target):
        """Remove the edge and return its payload, or raise KeyError."""

    @abstractmethod
    def neighbors(self, vertex):
        """Yield outgoing (neighbor, payload) pairs or raise KeyError."""


# Section 3 — Implementations

# Implementation 1: Edge List Graph with a shared hash-based vertex registry
#
# The shared _StoredGraph class uses SeparateChainingHashTable to find a vertex record by
# its key. A record contains key, optional index and outgoing container reference. The
# registry is the mapping from vertex keys to these records. The edge list itself stores
# triples (source record, target record, payload) in a DynamicArray. Lookup scans for the
# pair; removal fills a gap with the final edge record, since edge order is unspecified.
# Removing a vertex compacts all remaining edges in one pass. For undirected edges the
# shared methods store/remove both arcs. Let V be vertices, E live arcs (at most twice
# logical edges), c registry bucket capacity, A edge-array capacity. Registry lookup is
# expected O(1) assuming bounded load and well-distributed hashes, worst O(V+1); registry
# insertion is expected amortized O(1), can rebuild at O(V+c+1). Shared method annotations
# must combine registry and backend costs, while the following concrete analysis gives
# this backend's actual bounds.

# Time Complexity: O(1)
# Auxiliary Space Complexity: O(1)
@dataclass(eq=False)
class _Vertex:
    key: object
    index: int = -1
    outgoing: object = None

class _StoredGraph(Graph):
    # Time Complexity: O(1) at the fixed default capacity
    # Auxiliary Space Complexity: O(1)
    def __init__(self, directed: bool = False):
        self._directed = directed
        self._vertices = SeparateChainingHashTable()

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def add_vertex(self, vertex):
        try:
            self._vertices.get(vertex)
        except KeyError:
            record = _Vertex(vertex)
            self._add_vertex(record)
            self._vertices.put(vertex, record)
            return True
        return False

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def remove_vertex(self, vertex):
        record = self._vertices.get(vertex)
        self._drop_vertex(record)
        self._vertices.remove(vertex)

    # Time Complexity: O(c+V) to consume
    # Auxiliary Space Complexity: O(1)
    def vertices(self):
        for vertex, _ in self._vertices.items():
            yield vertex

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def add_edge(self, source, target, value=None):
        start, end = self._vertices.get(source), self._vertices.get(target)
        self._put_arc(start, end, value)
        if not self._directed and start is not end:
            self._put_arc(end, start, value)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def get_edge(self, source, target):
        start, end = self._vertices.get(source), self._vertices.get(target)
        return self._get_arc(start, end)

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def remove_edge(self, source, target):
        start, end = self._vertices.get(source), self._vertices.get(target)
        value = self._remove_arc(start, end)
        if not self._directed and start is not end:
            self._remove_arc(end, start)
        return value

    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def neighbors(self, vertex):
        return self._neighbors(self._vertices.get(vertex))

class EdgeListGraph(_StoredGraph):
    # Time Complexity: O(1) at default registry capacity
    # Auxiliary Space Complexity: O(1)
    def __init__(self, directed: bool = False):
        super().__init__(directed)
        self._edges = DynamicArray(0)

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _add_vertex(self, vertex):
        return None

    # Time Complexity: O(E+1)
    # Auxiliary Space Complexity: O(1)
    def _drop_vertex(self, vertex):
        retained = 0
        for edge in self._edges:
            if edge[0] is not vertex and edge[1] is not vertex:
                self._edges[retained] = edge
                retained += 1
        while len(self._edges) > retained:
            self._edges.remove(len(self._edges) - 1)

    # Time Complexity: O(E+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _locate(self, start, end):
        for i, (source, target, _) in enumerate(self._edges):
            if source is start and target is end:
                return i
        return -1

    # Time Complexity: O(E+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(E+1) on array growth
    def _put_arc(self, start, end, value):
        index = self._locate(start, end)
        if index < 0:
            self._edges.append((start, end, value))
        else:
            self._edges[index] = (start, end, value)

    # Time Complexity: O(E+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _get_arc(self, start, end):
        index = self._locate(start, end)
        if index < 0:
            raise KeyError((start.key, end.key))
        return self._edges[index][2]

    # Time Complexity: O(E+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _remove_arc(self, start, end):
        index = self._locate(start, end)
        if index < 0:
            raise KeyError((start.key, end.key))
        last = self._edges.remove(len(self._edges) - 1)
        if index == len(self._edges):
            return last[2]
        value = self._edges[index][2]
        self._edges[index] = last
        return value

    # Time Complexity: O(E+1) to consume
    # Auxiliary Space Complexity: O(1)
    def _neighbors(self, vertex):
        for start, end, value in self._edges:
            if start is vertex:
                yield end.key, value


# Complexity Analysis — Implementation 1: Edge List Graph with a shared hash-based vertex
# registry
#
# 1. _Vertex generated constructor
# Time Complexity: O(1). Assigns key, index and outgoing fields.
# Auxiliary Space Complexity: O(1). Fixed retained record.
#
# 2. __init__
# Time Complexity: O(1) at default registry capacity. Initializes registry and empty
# dynamic edge array.
# Auxiliary Space Complexity: O(1). Fixed initial metadata.
#
# 3. _add_vertex
# Time Complexity: O(1). No backend edge structure needs modification for a new isolated
# vertex.
# Auxiliary Space Complexity: O(1). No allocation.
#
# 4. add_vertex (inherited)
# Time Complexity: O(1) expected amortized, O(V+c+1) worst case on registry growth. Checks
# key, creates record if absent, backend hook does nothing, inserts into registry.
# Auxiliary Space Complexity: O(1) normally, O(V+c+1) on growth. Registry growth can hold
# old/new arrays, plus historical capacity caveat.
#
# 5. _drop_vertex
# Time Complexity: O(E+1). Scans all arcs, copies each retained one forward, removes
# remaining tail slots. Each arc visited once, each tail removal constant.
# Auxiliary Space Complexity: O(1). One write index and loop references.
#
# 6. remove_vertex (inherited)
# Time Complexity: O(E+1) expected with registry lookup/removal; O(E+V+1) worst case.
# Looks up record, compacts edges touching it, removes key from registry.
# Auxiliary Space Complexity: O(1). Compaction in place, registry removal does not resize.
#
# 7. vertices (inherited)
# Time Complexity: O(c+V) to consume. Iterates all registry buckets and yields vertex
# keys.
# Auxiliary Space Complexity: O(1). Constant nested iterator state.
#
# 8. _locate
# Time Complexity: O(E+1) worst case. Scans edge triples until source and target
# references match.
# Auxiliary Space Complexity: O(1). One index and triple reference.
#
# 9. _put_arc
# Time Complexity: O(E+1) worst case. Searches arc, replaces payload or appends; growth
# may copy edge array.
# Auxiliary Space Complexity: O(1) normally, O(E+1) on array growth. Resize can allocate
# temporary backing block.
#
# 10. add_edge (inherited)
# Time Complexity: O(E+1) with expected registry lookup, O(E+V+1) worst case. Finds
# endpoints and calls put arc once or twice; each scan bounded by E.
# Auxiliary Space Complexity: O(1) normally, O(E+1) on growth. Only edge array growth
# requires extra scalable workspace.
#
# 11. _get_arc
# Time Complexity: O(E+1) worst case. Locates arc and reads payload, or raises KeyError.
# Auxiliary Space Complexity: O(1). Fixed scan state.
#
# 12. get_edge (inherited)
# Time Complexity: O(E+1) expected registry cost, O(E+V+1) worst case. Finds endpoints,
# then scans edge list.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 13. _remove_arc
# Time Complexity: O(E+1) worst case. Locates arc then pops last and fills gap if needed.
# Auxiliary Space Complexity: O(1). No shifting all edges or copying array.
#
# 14. remove_edge (inherited)
# Time Complexity: O(E+1) expected registry cost, O(E+V+1) worst case. Looks up endpoints
# and removes one/two arc records.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 15. _neighbors
# Time Complexity: O(E+1) to consume. Scans all arcs and yields only those whose source
# matches.
# Auxiliary Space Complexity: O(1). One triple at a time.
#
# 16. neighbors (inherited)
# Time Complexity: O(E+1) to consume with expected registry lookup, O(E+V+1) worst case.
# Locates vertex once and delegates to full edge scan.
# Auxiliary Space Complexity: O(1). No materialized result.
#
# Storage Space Complexity and Trade-offs
# O(V+E+c) active records/slots, plus registry bucket spare capacity and edge array A
# which may reflect historical E. Efficient full-edge scanning and simple storage;
# individual pair lookup or neighbor query scans all arcs.

_ABSENT = object()


# Implementation 2: Adjacency Matrix Graph with dynamic rows
#
# A matrix is a rectangular indexed table. Each vertex receives a compact integer index.
# The cell at row source.index and column target.index holds the arc payload; a private
# _ABSENT marker distinguishes a missing arc from an existing edge whose payload is None.
# The matrix uses DynamicArray of DynamicArray rows. Add vertex appends one empty cell to
# each existing row and creates a new row of the new size. Remove vertex moves the last
# vertex, its row and its column into the removed position and repairs index metadata.
# This avoids shifting every matrix cell by an index. Let V be vertex count, E arcs, c
# registry capacity. Each row can occasionally resize; if many are full simultaneously,
# one vertex insertion can copy O(V^2) cells. Over a sequence growing from empty, row
# doubling amortizes these copies. Registry expected lookup O(1), worst O(V+1).
class AdjacencyMatrixGraph(_StoredGraph):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, directed: bool = False):
        super().__init__(directed)
        self._order = DynamicArray(0)
        self._rows = DynamicArray(0)

    # Time Complexity: O(V+1) amortized over growth, O((V+1)^2) worst case
    # Auxiliary Space Complexity: O(V+1) transient beyond retained new row/matrix
    def _add_vertex(self, vertex):
        vertex.index = len(self._order)
        row = DynamicArray(vertex.index + 1)
        for existing in self._rows:
            existing.append(_ABSENT)
            row.append(_ABSENT)
        row.append(_ABSENT)
        self._order.append(vertex)
        self._rows.append(row)

    # Time Complexity: O(V+1)
    # Auxiliary Space Complexity: O(1)
    def _drop_vertex(self, vertex):
        index = vertex.index
        last = len(self._order) - 1
        replacement = self._order.remove(last)
        last_row = self._rows.remove(last)
        if index != last:
            replacement.index = index
            self._order[index] = replacement
            self._rows[index] = last_row
        for row in self._rows:
            value = row.remove(last)
            if index != last:
                row[index] = value

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _put_arc(self, start, end, value):
        self._rows[start.index][end.index] = value

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _get_arc(self, start, end):
        value = self._rows[start.index][end.index]
        if value is _ABSENT:
            raise KeyError((start.key, end.key))
        return value

    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _remove_arc(self, start, end):
        value = self._get_arc(start, end)
        self._rows[start.index][end.index] = _ABSENT
        return value

    # Time Complexity: O(V+1) to consume
    # Auxiliary Space Complexity: O(1)
    def _neighbors(self, vertex):
        for i, value in enumerate(self._rows[vertex.index]):
            if value is not _ABSENT:
                yield self._order[i].key, value


# Complexity Analysis — Implementation 2: Adjacency Matrix Graph with dynamic rows
#
# 1. __init__
# Time Complexity: O(1). Creates shared registry, empty vertex order and empty row array.
# Auxiliary Space Complexity: O(1). Fixed initial metadata.
#
# 2. _add_vertex
# Time Complexity: O(V+1) amortized over growth, O((V+1)^2) worst case. Assigns new index,
# appends one cell to every existing row and constructs a row of length V+1. Ordinary work
# linear in V; simultaneous row growth can copy V rows of length V. Each row's doubling
# copies geometrically over growth, charging amortized constant per append to that row.
# Auxiliary Space Complexity: O(V+1) transient beyond retained new row/matrix. One new row
# is retained; one row resize at a time holds O(V) temporary references.
#
# 3. add_vertex (inherited)
# Time Complexity: O(V+1) amortized over growth with expected registry cost, O((V+1)^2+c)
# worst case. Registry membership check and insertion plus matrix extension; matrix
# copying dominates worst case.
# Auxiliary Space Complexity: O(V+c+1) on registry/row resize, otherwise O(1) beyond
# retained new row. Registry or one row resize may allocate temporary arrays.
#
# 4. _drop_vertex
# Time Complexity: O(V+1). Removes final row/order entry, moves replacement row into gap,
# then for each surviving row removes last cell and writes into removed column when
# needed.
# Auxiliary Space Complexity: O(1). Reuses a few references; DynamicArray removals do not
# shrink. Removed row may temporarily remain referenced, not a new copy.
#
# 5. remove_vertex (inherited)
# Time Complexity: O(V+1) expected and worst case (including registry collision scan).
# Finds record, compacts row/column in one pass across rows and removes registry key.
# Auxiliary Space Complexity: O(1). No copied matrix.
#
# 6. vertices (inherited)
# Time Complexity: O(c+V) to consume. Iterates registry buckets, not matrix cells.
# Auxiliary Space Complexity: O(1). Fixed iterator state.
#
# 7. _put_arc
# Time Complexity: O(1). Directly indexes source row and target column and writes payload.
# Auxiliary Space Complexity: O(1). Fixed indices.
#
# 8. add_edge (inherited)
# Time Complexity: O(1) expected, O(V+1) worst case. Looks up endpoints then writes
# one/two known cells. Worst collision cost is registry lookup, not matrix write.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 9. _get_arc
# Time Complexity: O(1). Directly reads cell and checks absent marker.
# Auxiliary Space Complexity: O(1). Fixed state.
#
# 10. get_edge (inherited)
# Time Complexity: O(1) expected, O(V+1) worst case. Finds endpoints then reads one cell.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 11. _remove_arc
# Time Complexity: O(1). Reads existing payload then writes absent marker.
# Auxiliary Space Complexity: O(1). One returned reference.
#
# 12. remove_edge (inherited)
# Time Complexity: O(1) expected, O(V+1) worst case. Finds endpoints and clears one/two
# cells.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 13. _neighbors
# Time Complexity: O(V+1) to consume. Scans the vertex's row, yields non-absent cells and
# corresponding vertex keys.
# Auxiliary Space Complexity: O(1). One index and value.
#
# 14. neighbors (inherited)
# Time Complexity: O(V+1) to consume. Registry lookup followed by one full row scan.
# Auxiliary Space Complexity: O(1). No materialized output.
#
# Storage Space Complexity and Trade-offs
# O(V^2+V+c+1) active storage even for a graph with few edges, plus historical capacity
# retained by row/order arrays and registry. Actual storage may exceed current V^2 after
# deletions. Dense graphs and frequent edge checks favor matrix; adding vertices is
# relatively expensive.

# Review note for _drop_vertex: E in the definition counts logical edges.
# For an undirected graph, as many as 2*E stored arcs can be scanned.
# The supplied O(c+V+E) bound remains valid.
class _SparseGraph(_StoredGraph):
    # adjacency-list backend; map work is expected O(c + V), or O(c + V + E)
    # Time Complexity: Depends on the backing implementation
    # Auxiliary Space Complexity: Depends on the backing implementation
    def _drop_vertex(self, vertex):
        for _, other in self._vertices.items():
            if other is not vertex:
                try:
                    self._remove_arc(other, vertex)
                except KeyError:
                    continue


# Implementation 3: Adjacency List Graph using per-vertex Dynamic Arrays
#
# Each vertex has an outgoing DynamicArray of (target record, payload) pairs. Searching an
# arc scans only its source list. Let d be source out-degree, d2 reverse endpoint
# out-degree for an undirected operation, D=d+d2 for a non-loop undirected edit and D=d
# otherwise. Registry c buckets maps vertex keys to records. Removing a vertex uses
# _SparseGraph._drop_vertex: visit every other vertex and try to remove its arc to target,
# then drop target record and its outgoing container. Total outgoing entries scanned
# across all such lists are at most E. A loop is removed along with the target's outgoing
# storage. Existing hash registry expected constant lookup, worst O(V+1).
class AdjacencyListGraph(_SparseGraph):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _add_vertex(self, vertex):
        vertex.outgoing = DynamicArray(0)

    # Time Complexity: O(d+1) worst case
    # Auxiliary Space Complexity: O(1)
    @staticmethod
    def _locate(start, end):
        for i, (target, _) in enumerate(start.outgoing):
            if target is end:
                return i
        return -1

    # Time Complexity: O(d+1) worst case
    # Auxiliary Space Complexity: O(1) normally, O(d+1) on growth
    def _put_arc(self, start, end, value):
        i = self._locate(start, end)
        if i < 0:
            start.outgoing.append((end, value))
        else:
            start.outgoing[i] = (end, value)

    # Time Complexity: O(d+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _get_arc(self, start, end):
        i = self._locate(start, end)
        if i < 0:
            raise KeyError((start.key, end.key))
        return start.outgoing[i][1]

    # Time Complexity: O(d+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _remove_arc(self, start, end):
        i = self._locate(start, end)
        if i < 0:
            raise KeyError((start.key, end.key))
        return start.outgoing.remove(i)[1]

    # Time Complexity: O(d+1) to consume
    # Auxiliary Space Complexity: O(1)
    def _neighbors(self, vertex):
        for target, value in vertex.outgoing:
            yield target.key, value


# Complexity Analysis — Implementation 3: Adjacency List Graph using per-vertex Dynamic
# Arrays
#
# 1. __init__ (inherited)
# Time Complexity: O(1) at default capacity. Initializes empty registry and directed flag.
# Auxiliary Space Complexity: O(1). Fixed initial storage.
#
# 2. _add_vertex
# Time Complexity: O(1). Creates zero-capacity outgoing DynamicArray.
# Auxiliary Space Complexity: O(1). Retained container metadata.
#
# 3. add_vertex (inherited)
# Time Complexity: O(1) expected amortized, O(V+c+1) worst case on registry growth. Checks
# registry and creates vertex record with empty outgoing list.
# Auxiliary Space Complexity: O(1) normally, O(V+c+1) on registry growth. Registry resize
# may hold old/new arrays.
#
# 4. _drop_vertex (inherited from _SparseGraph)
# Time Complexity: O(c+V+E). Scans registry slots and all other vertices; searches/removes
# incoming arc in each outgoing list. Total scans and shifts across lists bounded by E.
# Auxiliary Space Complexity: O(1). Iterators and current references only; no list of all
# incoming arcs.
#
# 5. remove_vertex (inherited)
# Time Complexity: O(c+V+E). Finds record, invokes full incoming-arc scan, removes
# registry key and lets its outgoing container be released.
# Auxiliary Space Complexity: O(1). No new proportional buffer.
#
# 6. vertices (inherited)
# Time Complexity: O(c+V) to consume. Scans registry buckets and live vertices.
# Auxiliary Space Complexity: O(1). Constant iterator state.
#
# 7. _locate
# Time Complexity: O(d+1) worst case. Scans source's outgoing pairs for target reference.
# Auxiliary Space Complexity: O(1). One index.
#
# 8. _put_arc
# Time Complexity: O(d+1) worst case. Finds duplicate or appends; outgoing array growth
# may copy d pairs.
# Auxiliary Space Complexity: O(1) normally, O(d+1) on growth. Resize may require
# temporary array.
#
# 9. add_edge (inherited)
# Time Complexity: O(D+1) expected registry cost, O(V+D+1) worst case. Looks up endpoints
# and updates source list, and reverse list if undirected.
# Auxiliary Space Complexity: O(1) normally, O(max(d,d2)+1) on growth. At most one list
# grows at a time; no graph-wide copy.
#
# 10. _get_arc
# Time Complexity: O(d+1) worst case. Scans source list and reads payload.
# Auxiliary Space Complexity: O(1). Fixed references.
#
# 11. get_edge (inherited)
# Time Complexity: O(d+1) expected registry cost, O(V+d+1) worst case. Registry finds
# endpoints, source list lookup scans at most d pairs.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 12. _remove_arc
# Time Complexity: O(d+1) worst case. Locates target then shifts later outgoing pairs
# left.
# Auxiliary Space Complexity: O(1). One index and returned value.
#
# 13. remove_edge (inherited)
# Time Complexity: O(D+1) expected registry cost, O(V+D+1) worst case. Looks up endpoints,
# searches and removes one/two arc records.
# Auxiliary Space Complexity: O(1). No array growth or separate list.
#
# 14. _neighbors
# Time Complexity: O(d+1) to consume. Visits each outgoing pair exactly once.
# Auxiliary Space Complexity: O(1). One iterator.
#
# 15. neighbors (inherited)
# Time Complexity: O(d+1) expected to consume, O(V+d+1) worst case. Looks up source then
# traverses only its outgoing list.
# Auxiliary Space Complexity: O(1). No materialized result.
#
# Storage Space Complexity and Trade-offs
# O(V+E+c+1) active storage plus sum of historical spare outgoing array and registry
# bucket capacities. Neighbor traversal depends on out-degree rather than total E or V;
# useful for sparse graph traversals. Individual edge lookup scans one outgoing list.


# Implementation 4: Adjacency Map Graph using per-vertex Separate Chaining Hash Tables
#
# Each vertex has a SeparateChainingHashTable mapping target record to edge payload. A
# bucket is a container of entries sharing a hash index. Each outgoing table starts with
# capacity 1 and grows under its own load rule. Let d be source out-degree, d2 reverse
# endpoint degree, D=d+d2 for undirected non-loop edit and D=d otherwise; c_v is source
# outgoing table capacity, c registry capacity. Expected constant arc lookup assumes
# well-distributed hashes and bounded load. Worst collisions can scan all d outgoing arcs.
# _SparseGraph._drop_vertex visits every other vertex and removes any incoming arc to
# target. Because each outgoing table hashes independently, expected constant removal work
# per vertex avoids scanning every outgoing list. An outgoing table's iteration scans its
# bucket capacity even after deletions.
class AdjacencyMapGraph(_SparseGraph):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def _add_vertex(self, vertex):
        vertex.outgoing = SeparateChainingHashTable(1)

    # Time Complexity: O(1) expected amortized, O(d+c_v+1) worst case on growth
    # Auxiliary Space Complexity: O(1) normally, O(d+c_v+1) on growth plus historical bucket capacity caveat
    def _put_arc(self, start, end, value):
        start.outgoing.put(end, value)

    # Time Complexity: O(1) expected, O(d+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _get_arc(self, start, end):
        try:
            return start.outgoing.get(end)
        except KeyError:
            raise KeyError((start.key, end.key)) from None

    # Time Complexity: O(1) expected, O(d+1) worst case
    # Auxiliary Space Complexity: O(1)
    def _remove_arc(self, start, end):
        try:
            return start.outgoing.remove(end)
        except KeyError:
            raise KeyError((start.key, end.key)) from None

    # Time Complexity: O(c_v+d) to consume
    # Auxiliary Space Complexity: O(1)
    def _neighbors(self, vertex):
        for target, value in vertex.outgoing.items():
            yield target.key, value


# Complexity Analysis — Implementation 4: Adjacency Map Graph using per-vertex Separate
# Chaining Hash Tables
#
# 1. __init__ (inherited)
# Time Complexity: O(1) at default registry capacity. Creates empty shared registry.
# Auxiliary Space Complexity: O(1). Fixed metadata.
#
# 2. _add_vertex
# Time Complexity: O(1). Creates outgoing hash table with one bucket.
# Auxiliary Space Complexity: O(1). Constant retained container.
#
# 3. add_vertex (inherited)
# Time Complexity: O(1) expected amortized, O(V+c+1) worst case on registry growth. Checks
# registry and registers new record/outgoing map.
# Auxiliary Space Complexity: O(1) normally, O(V+c+1) on growth. Registry growth may hold
# old/new arrays.
#
# 4. _drop_vertex (inherited from _SparseGraph)
# Time Complexity: O(c+V) expected, O(c+V+E) worst case. Iterates registry and attempts
# one outgoing-table removal per other vertex; expected constant per lookup, worst sums
# all degrees.
# Auxiliary Space Complexity: O(1). Fixed iterator state; deletions do not allocate
# rebuild arrays.
#
# 5. remove_vertex (inherited)
# Time Complexity: O(c+V) expected, O(c+V+E) worst case. Finds vertex, removes incoming
# arcs by registry scan, removes vertex record.
# Auxiliary Space Complexity: O(1). No separate copy of graph.
#
# 6. vertices (inherited)
# Time Complexity: O(c+V) to consume. Visits all registry slots and vertices.
# Auxiliary Space Complexity: O(1). Constant iterator state.
#
# 7. _put_arc
# Time Complexity: O(1) expected amortized, O(d+c_v+1) worst case on growth. Hashes target
# and updates/appends pair; occasional table rebuild moves outgoing entries.
# Auxiliary Space Complexity: O(1) normally, O(d+c_v+1) on growth plus historical bucket
# capacity caveat. Old/new outgoing arrays may coexist.
#
# 8. add_edge (inherited)
# Time Complexity: O(1) expected amortized, O(V+D+1) worst case under growth trigger.
# Registry resolves endpoints then inserts one/two arc entries. Rebuild occurs when
# outgoing size reaches its capacity, so growth cost linear in relevant degree at that
# point.
# Auxiliary Space Complexity: O(1) normally, O(max(d,d2)+1) on growth plus
# retained-capacity caveat. Outgoing map rebuild may require temporary storage.
#
# 9. _get_arc
# Time Complexity: O(1) expected, O(d+1) worst case. Looks up target in its hashed bucket
# and returns payload.
# Auxiliary Space Complexity: O(1). Constant scan state.
#
# 10. get_edge (inherited)
# Time Complexity: O(1) expected, O(V+d+1) worst case. Looks up endpoints and hashes
# target in source map; collisions may affect either.
# Auxiliary Space Complexity: O(1). Fixed state.
#
# 11. _remove_arc
# Time Complexity: O(1) expected, O(d+1) worst case. Finds and deletes target pair in
# selected bucket, possibly shifts bucket entries.
# Auxiliary Space Complexity: O(1). No growth or extra collection.
#
# 12. remove_edge (inherited)
# Time Complexity: O(1) expected, O(V+D+1) worst case. Looks up endpoints, removes one/two
# arcs.
# Auxiliary Space Complexity: O(1). Fixed state.
#
# 13. _neighbors
# Time Complexity: O(c_v+d) to consume. Scans outgoing table buckets and yields live
# pairs.
# Auxiliary Space Complexity: O(1). Constant nested iterator state.
#
# 14. neighbors (inherited)
# Time Complexity: O(c_v+d+1) expected to consume, O(V+c_v+d+1) worst case. Finds vertex
# then traverses its outgoing table, including empty buckets.
# Auxiliary Space Complexity: O(1). No materialized output.
#
# Storage Space Complexity and Trade-offs
# O(V+E+c+sum of per-vertex capacities+1) active records/slots plus spare bucket arrays.
# With bounded historical capacities this is linear in V+E; after deletion, capacity may
# exceed live degree. Hash maps favor direct expected-constant edge access over
# adjacency-list scans but add bucket overhead and capacity-sensitive traversal.
