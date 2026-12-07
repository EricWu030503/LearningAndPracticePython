# Section 1 — ADT Definition
# A graph consists of vertices and edges. Directed edges have ordered
# endpoints; undirected edges are visible from both endpoints. These simple
# graphs allow loops and store at most one payload per pair. Applications
# include routing, dependency analysis and social networks. Edge lists,
# matrices, and per-vertex lists or maps trade off space and access cost.

from abc import ABC, abstractmethod
from dataclasses import dataclass

from Data_Structure_Family.Array.dynamic_array import DynamicArray
from Data_Structure_Family.Hash_Table.chaining_hash_table import SeparateChainingHashTable


# Section 2 — Abstract Interface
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
@dataclass(eq=False)
class _Vertex:
    # Generated constructor: time O(1), auxiliary O(1).
    key: object
    index: int = -1
    outgoing: object = None


class _StoredGraph(Graph):
    # Time O(1) at default capacity, auxiliary O(1).
    def __init__(self, directed: bool = False):
        self._directed = directed
        self._vertices = SeparateChainingHashTable()

    # Time expected amortized O(1) for the registry plus backend time;
    # auxiliary O(V) on a registry resize.
    def add_vertex(self, vertex):
        try:
            self._vertices.get(vertex)
        except KeyError:
            record = _Vertex(vertex)
            self._add_vertex(record)
            self._vertices.put(vertex, record)
            return True
        return False

    # Time expected O(1) for the registry plus backend time; auxiliary as for the backend.
    def remove_vertex(self, vertex):
        record = self._vertices.get(vertex)
        self._drop_vertex(record)
        self._vertices.remove(vertex)

    # Time O(c + V) to consume for registry capacity c; auxiliary O(1).
    def vertices(self):
        for vertex, _ in self._vertices.items():
            yield vertex

    # Time expected O(1) for endpoint lookup, plus at most two backend arc insertions.
    # Auxiliary space follows the backend.
    def add_edge(self, source, target, value=None):
        start, end = self._vertices.get(source), self._vertices.get(target)
        self._put_arc(start, end, value)
        if not self._directed and start is not end:
            self._put_arc(end, start, value)

    # Time expected O(1) for endpoint lookup plus backend lookup; auxiliary as for the backend.
    def get_edge(self, source, target):
        start, end = self._vertices.get(source), self._vertices.get(target)
        return self._get_arc(start, end)

    # Time expected O(1) for endpoint lookup plus at most two backend removals.
    # Auxiliary space follows the backend.
    def remove_edge(self, source, target):
        start, end = self._vertices.get(source), self._vertices.get(target)
        value = self._remove_arc(start, end)
        if not self._directed and start is not end:
            self._remove_arc(end, start)
        return value

    # Time expected O(1) for vertex lookup plus backend traversal; auxiliary as for the backend.
    def neighbors(self, vertex):
        return self._neighbors(self._vertices.get(vertex))


class EdgeListGraph(_StoredGraph):
    # Time O(1), auxiliary O(1).
    def __init__(self, directed: bool = False):
        super().__init__(directed)
        self._edges = DynamicArray(0)

    # Time O(1), auxiliary O(1).
    def _add_vertex(self, vertex):
        return None

    # Time O(E), auxiliary O(1). Compact retained arcs in one pass.
    def _drop_vertex(self, vertex):
        retained = 0
        for edge in self._edges:
            if edge[0] is not vertex and edge[1] is not vertex:
                self._edges[retained] = edge
                retained += 1
        while len(self._edges) > retained:
            self._edges.remove(len(self._edges) - 1)

    # Time O(E) worst, auxiliary O(1).
    def _locate(self, start, end):
        for i, (source, target, _) in enumerate(self._edges):
            if source is start and target is end:
                return i
        return -1

    # Time O(E) worst, auxiliary O(1) normally, O(E) on array growth.
    def _put_arc(self, start, end, value):
        index = self._locate(start, end)
        if index < 0:
            self._edges.append((start, end, value))
        else:
            self._edges[index] = (start, end, value)

    # Time O(E) worst, auxiliary O(1).
    def _get_arc(self, start, end):
        index = self._locate(start, end)
        if index < 0:
            raise KeyError((start.key, end.key))
        return self._edges[index][2]

    # Time O(E) worst, auxiliary O(1).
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

    # Time O(E) to consume, auxiliary O(1).
    def _neighbors(self, vertex):
        for start, end, value in self._edges:
            if start is vertex:
                yield end.key, value


_ABSENT = object()


class AdjacencyMatrixGraph(_StoredGraph):
    # Time O(1), auxiliary O(1).
    def __init__(self, directed: bool = False):
        super().__init__(directed)
        self._order = DynamicArray(0)
        self._rows = DynamicArray(0)

    # Time O(V) amortized over growth, O(V**2) worst when rows grow;
    # auxiliary O(V) during any one row resize beyond retained matrix storage.
    def _add_vertex(self, vertex):
        vertex.index = len(self._order)
        row = DynamicArray(vertex.index + 1)
        for existing in self._rows:
            existing.append(_ABSENT)
            row.append(_ABSENT)
        row.append(_ABSENT)
        self._order.append(vertex)
        self._rows.append(row)

    # Time O(V), auxiliary O(1). Move the last row and column into the gap.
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

    # Time O(1), auxiliary O(1).
    def _put_arc(self, start, end, value):
        self._rows[start.index][end.index] = value

    # Time O(1), auxiliary O(1).
    def _get_arc(self, start, end):
        value = self._rows[start.index][end.index]
        if value is _ABSENT:
            raise KeyError((start.key, end.key))
        return value

    # Time O(1), auxiliary O(1).
    def _remove_arc(self, start, end):
        value = self._get_arc(start, end)
        self._rows[start.index][end.index] = _ABSENT
        return value

    # Time O(V) to consume, auxiliary O(1).
    def _neighbors(self, vertex):
        for i, value in enumerate(self._rows[vertex.index]):
            if value is not _ABSENT:
                yield self._order[i].key, value


class _SparseGraph(_StoredGraph):
    # Time O(c + V + E) to scan buckets and find incoming arcs in the
    # adjacency-list backend; map work is expected O(c + V), or O(c + V + E)
    # with collisions. Auxiliary O(1) beyond the live registry.
    def _drop_vertex(self, vertex):
        for _, other in self._vertices.items():
            if other is not vertex:
                try:
                    self._remove_arc(other, vertex)
                except KeyError:
                    continue


class AdjacencyListGraph(_SparseGraph):
    # Time O(1), auxiliary O(1).
    def _add_vertex(self, vertex):
        vertex.outgoing = DynamicArray(0)

    # Time O(d) worst for source out-degree d, auxiliary O(1).
    @staticmethod
    def _locate(start, end):
        for i, (target, _) in enumerate(start.outgoing):
            if target is end:
                return i
        return -1

    # Time O(d) worst, auxiliary O(1) or O(d) on growth.
    def _put_arc(self, start, end, value):
        i = self._locate(start, end)
        if i < 0:
            start.outgoing.append((end, value))
        else:
            start.outgoing[i] = (end, value)

    # Time O(d) worst, auxiliary O(1).
    def _get_arc(self, start, end):
        i = self._locate(start, end)
        if i < 0:
            raise KeyError((start.key, end.key))
        return start.outgoing[i][1]

    # Time O(d) worst, auxiliary O(1).
    def _remove_arc(self, start, end):
        i = self._locate(start, end)
        if i < 0:
            raise KeyError((start.key, end.key))
        return start.outgoing.remove(i)[1]

    # Time O(d) to consume, auxiliary O(1).
    def _neighbors(self, vertex):
        for target, value in vertex.outgoing:
            yield target.key, value


class AdjacencyMapGraph(_SparseGraph):
    # Time O(1), auxiliary O(1).
    def _add_vertex(self, vertex):
        vertex.outgoing = SeparateChainingHashTable(1)

    # Time O(1) expected amortized, O(d) worst; auxiliary O(d) on growth.
    def _put_arc(self, start, end, value):
        start.outgoing.put(end, value)

    # Time O(1) expected, O(d) worst; auxiliary O(1).
    def _get_arc(self, start, end):
        try:
            return start.outgoing.get(end)
        except KeyError:
            raise KeyError((start.key, end.key)) from None

    # Time O(1) expected, O(d) worst; auxiliary O(1).
    def _remove_arc(self, start, end):
        try:
            return start.outgoing.remove(end)
        except KeyError:
            raise KeyError((start.key, end.key)) from None

    # Time O(c_v + d) to consume for per-vertex capacity c_v; auxiliary O(1).
    def _neighbors(self, vertex):
        for target, value in vertex.outgoing.items():
            yield target.key, value


# Section 4 — Complexity Analysis
# Let V count vertices, E count edges, c be vertex registry capacity, and
# d the source out-degree. Every implementation shares expected O(1)
# endpoint lookup, with O(V) worst-case collisions. An undirected edge
# uses two arcs except for a loop. Edits and queries use O(1) work space
# unless an underlying array or table grows.
# Edge lists scan O(E) arcs for lookup or neighbors and suit batch scans.
# Adjacency lists scan O(d) contiguous entries and suit sparse traversals.
# With adjacency maps, one hash per endpoint gives expected constant arc
# lookup at the cost of per-vertex buckets and capacity-dependent scans.
# Sparse representations use O(V + E) active storage, plus retained
# capacity in the vertex registry, edge array or per-vertex containers.
# A matrix directly indexes an ordered pair in O(1) and scans one
# O(V)-length row to enumerate neighbors. Its O(V**2) live slots suit dense
# graphs, though arrays may retain capacity from a formerly larger graph.
# Adding vertices can copy existing rows, while removing one moves the
# final row and column and adjusts one vertex index in O(V) time.
