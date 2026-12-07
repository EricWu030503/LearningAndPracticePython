# Section 1 — Definition and Fundamental Concepts
#
# A Trie (prefix tree) organizes strings by shared starting characters. A prefix is an
# initial substring: for example, ca is a prefix of cat and car. In a standard Trie, the
# root represents the empty string and each edge consumes one character. A path from root
# spells a prefix. A terminal flag tells whether that prefix is itself a stored word; the
# existence of a node alone does not imply a complete word. Example: storing car, cart and
# cat creates shared path c->a; r and t branch; the car node is terminal even though it
# has a child for cart. Exact membership follows all characters and checks terminal.
# Prefix membership checks only whether the path exists. Prefix enumeration visits
# descendant terminal nodes. In a Compressed Trie (Radix Tree), consecutive nonbranching
# edges with no terminal word in between can be represented by one string label, reducing
# the node count. It must split an edge when inserting a word that ends or differs inside
# that label. Tries support autocomplete, dictionaries and string indexes. Child lookups
# here use Python dictionaries keyed by one character; their costs assume expected
# constant-time hashing, not deterministic worst-case behavior. Alphabet size is the
# number of possible characters; an alternative is a fixed array per node, trading storage
# for direct indexing.


# Section 2 — Implementations

# Implementation 1: Standard one-character-per-edge Trie
#
# Each node has a dictionary of children and a terminal Boolean. The root initially has no
# children and is nonterminal. Add follows existing character links and creates missing
# nodes, then marks the final node. Remove verifies the entire word, clears its terminal
# flag and walks backward deleting now-unneeded nodes until encountering a terminal or
# branching node. This preserves shared prefixes. Prefix enumeration delegates to _words,
# an iterative depth-first generator: it stores child iterators and the path labels, joins
# the labels when a terminal is reached, and yields the resulting string. Let m be length
# of queried word/prefix, s visited descendant nodes, h maximum additional depth in that
# subtree, Q total emitted characters, and a maximum child-map capacity involved in an
# individual resize.
class _Node:
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self.children = {}
        self.terminal = False

class Trie:
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._root = _Node()

    # Time Complexity: O(m+1) expected
    # Auxiliary Space Complexity: O(1)
    def _walk(self, text: str):
        node = self._root
        for char in text:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    # and child maps, which can resize on insertion.
    # Time Complexity: O(m+1) expected amortized
    # Auxiliary Space Complexity: O(1) algorithm workspace, O(a) transient on dictionary resize
    def add(self, word: str):
        node = self._root
        for char in word:
            if char not in node.children:
                node.children[char] = _Node()
            node = node.children[char]
        node.terminal = True

    # Time Complexity: O(m+1) expected
    # Auxiliary Space Complexity: O(1)
    def __contains__(self, word: str):
        node = self._walk(word)
        return node is not None and node.terminal

    # Time Complexity: O(m+1) expected
    # Auxiliary Space Complexity: O(1)
    def has_prefix(self, prefix: str):
        return self._walk(prefix) is not None

    # Time Complexity: O(m+1) expected
    # Auxiliary Space Complexity: O(m+1)
    def remove(self, word: str):
        node = self._root
        path = []
        for char in word:
            if char not in node.children:
                raise KeyError(word)
            path.append((node, char))
            node = node.children[char]
        if not node.terminal:
            raise KeyError(word)
        node.terminal = False
        for parent, char in reversed(path):
            if node.terminal or node.children:
                break
            del parent.children[char]
            node = parent

    # Time Complexity: O(m+s+Q+1) expected to consume (plus any retained map-capacity scan overhead)
    # Auxiliary Space Complexity: O(h+1) excluding yielded strings
    def words_with_prefix(self, prefix: str):
        node = self._walk(prefix)
        if node is not None:
            yield from _words(node, [prefix], False)


# Complexity Analysis — Implementation 1: Standard one-character-per-edge Trie
#
# 1. _Node.__init__
# Time Complexity: O(1). Creates empty child dictionary and terminal flag.
# Auxiliary Space Complexity: O(1). One retained node.
#
# 2. __init__
# Time Complexity: O(1). Creates root.
# Auxiliary Space Complexity: O(1). Fixed retained root.
#
# 3. _walk
# Time Complexity: O(m+1) expected. Performs one dictionary lookup per character, stopping
# at missing child.
# Auxiliary Space Complexity: O(1). Uses one node reference and iterator.
#
# 4. add
# Time Complexity: O(m+1) expected amortized. Checks each character and allocates a child
# only when absent; marks final node. Dictionary inserts are expected amortized constant,
# assuming well-distributed character hashes.
# Auxiliary Space Complexity: O(1) algorithm workspace, O(a) transient on dictionary
# resize. New nodes/maps are retained; an individual child map can temporarily reallocate
# storage.
#
# 5. __contains__
# Time Complexity: O(m+1) expected. Walks path and tests final terminal flag.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 6. has_prefix
# Time Complexity: O(m+1) expected. Walks path without requiring terminal; empty prefix
# matches root.
# Auxiliary Space Complexity: O(1). Constant state.
#
# 7. remove
# Time Complexity: O(m+1) expected. Walks m characters saving predecessor/character pairs,
# clears terminal and prunes at most m nodes.
# Auxiliary Space Complexity: O(m+1). Stores explicit path of length at most m.
#
# 8. words_with_prefix
# Time Complexity: O(m+s+Q+1) expected to consume (plus any retained map-capacity scan
# overhead). Finds prefix in m steps; visits descendants and joins paths for each
# terminal, costing total emitted length Q. Python dict iteration may scan empty
# historical slots as well.
# Auxiliary Space Complexity: O(h+1) excluding yielded strings. Holds child iterators and
# path labels; prefix string is referenced, not copied.
#
# 9. _words (shared helper)
# Time Complexity: O(s+Q+1) to consume (plus retained map-capacity scan overhead). Visits
# each child edge once and joins labels only at terminal nodes; joining costs the length
# of output.
# Auxiliary Space Complexity: O(h+1) beyond supplied path, excluding yielded strings. One
# iterator and one label per active depth.
#
# Storage Space Complexity and Trade-offs
# If P is the number of distinct nonempty stored prefixes, there are P+1 nodes and P child
# links. Active storage O(P+1), bounded by total characters of stored words plus one root;
# child maps can retain historical capacity. Terminal flags distinguish a word from a mere
# prefix. No assumption of sorted iteration: child dictionary insertion order determines
# traversal here.


# Implementation 2: Compressed Trie (Radix Tree) with string edge labels
#
# A child label may contain several characters; the dictionary key is its first character.
# _shared compares a word starting at offset with the label and returns the common prefix
# length. Add follows full matching edges; when a mismatch occurs inside an edge, create
# an intermediate node for the shared part and shorten the old child to its remaining
# suffix. Attach a new word suffix or mark the intermediate terminal. For example,
# inserting cart into an existing label carpool splits the edge at car, producing branches
# t and pool. Remove clears terminal, prunes empty nodes, and if a nonterminal node has
# exactly one child, joins their labels to remove an unnecessary intermediate node. Prefix
# search may finish inside a label, so exact membership must also verify full label
# consumption. Prefix enumeration includes the rest of that label. Let m be queried
# length, L total characters copied from existing labels during a split/join, s visited
# descendants, h additional edge depth and Q output characters.
class _RadixNode(_Node):
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self, label: str):
        super().__init__()
        self.label = label


# Time Complexity: O(k+1) for k matched characters
# Auxiliary Space Complexity: O(1)
def _shared(text: str, offset: int, label: str) -> int:
    match = 0
    while match < len(label) and offset + match < len(text):
        if text[offset + match] != label[match]:
            break
        match += 1
    return match

class CompressedTrie:
    # Time Complexity: O(1)
    # Auxiliary Space Complexity: O(1)
    def __init__(self):
        self._root = _RadixNode("")

    # of the final edge so prefix search can include the rest of its label.
    # Time Complexity: O(m+1) expected
    # Auxiliary Space Complexity: O(1)
    def _walk(self, text: str):
        node = self._root
        offset = start = 0
        while offset < len(text):
            child = node.children.get(text[offset])
            if child is None:
                return None, offset
            shared = _shared(text, offset, child.label)
            start = offset
            offset += shared
            if shared != len(child.label) and offset != len(text):
                return None, offset
            node = child
        return node, start

    # labels and node maps; L is the copied suffix of any split edge.
    # Time Complexity: O(m+L+1) expected amortized
    # Auxiliary Space Complexity: O(m+L+a+1) conservative peak during label copying/map resizing; O(1) control state
    def add(self, word: str):
        node = self._root
        offset = 0
        while offset < len(word):
            char = word[offset]
            child = node.children.get(char)
            if child is None:
                child = _RadixNode(word[offset:])
                child.terminal = True
                node.children[char] = child
                return
            shared = _shared(word, offset, child.label)
            if shared != len(child.label):
                split = _RadixNode(child.label[:shared])
                child.label = child.label[shared:]
                split.children[child.label[0]] = child
                node.children[char] = split
                node = split
            else:
                node = child
            offset += shared
        node.terminal = True

    # Time Complexity: O(m+1) expected
    # Auxiliary Space Complexity: O(1)
    def __contains__(self, word: str):
        node, start = self._walk(word)
        return node is not None and start + len(node.label) == len(word) and node.terminal

    # Time Complexity: O(m+1) expected
    # Auxiliary Space Complexity: O(1)
    def has_prefix(self, prefix: str):
        node, _ = self._walk(prefix)
        return node is not None

    # L is the total length of copied labels.
    # Time Complexity: O(m+L+1) expected
    # Auxiliary Space Complexity: O(m+L+1)
    def remove(self, word: str):
        node = self._root
        path = []
        offset = 0
        while offset < len(word):
            char = word[offset]
            child = node.children.get(char)
            if child is None or not word.startswith(child.label, offset):
                raise KeyError(word)
            path.append((node, char))
            node = child
            offset += len(node.label)
        if not node.terminal:
            raise KeyError(word)
        node.terminal = False
        for parent, char in reversed(path):
            if node.terminal or len(node.children) > 1:
                break
            if node.children:
                descendant = next(iter(node.children.values()))
                descendant.label = node.label + descendant.label
                parent.children[char] = descendant
                break
            del parent.children[char]
            node = parent

    # Time Complexity: O(m+s+Q+1) expected to consume (plus retained map-capacity scan overhead)
    # Auxiliary Space Complexity: O(m+h+1) excluding yielded strings
    def words_with_prefix(self, prefix: str):
        node, start = self._walk(prefix)
        if node is not None:
            yield from _words(node, [prefix[:start], node.label], True)


# Time Complexity: O(s+Q+1) to consume (plus retained map-capacity scan overhead)
# Auxiliary Space Complexity: O(h+1) beyond supplied path, excluding yielded strings
def _words(node, path, compressed):
    if node.terminal:
        yield "".join(path)
    stack = [iter(node.children.items())]
    while stack:
        entry = next(stack[-1], None)
        if entry is None:
            stack.pop()
            if stack:
                path.pop()
        else:
            char, child = entry
            path.append(child.label if compressed else char)
            if child.terminal:
                yield "".join(path)
            stack.append(iter(child.children.items()))


# Complexity Analysis — Implementation 2: Compressed Trie (Radix Tree) with string edge
# labels
#
# 1. _RadixNode.__init__
# Time Complexity: O(1). Initializes empty child map, terminal flag and stores provided
# label reference.
# Auxiliary Space Complexity: O(1). Does not itself copy label text.
#
# 2. _shared
# Time Complexity: O(k+1) for k matched characters. Compares corresponding characters
# until mismatch or one string ends.
# Auxiliary Space Complexity: O(1). Offset and match counter only.
#
# 3. __init__
# Time Complexity: O(1). Creates root with empty label.
# Auxiliary Space Complexity: O(1). Fixed retained node.
#
# 4. _walk
# Time Complexity: O(m+1) expected. Looks up first character of each next edge, compares
# label characters, advances offset without copying substrings. Returns last edge's start
# offset.
# Auxiliary Space Complexity: O(1). Stores indices and current node.
#
# 5. add
# Time Complexity: O(m+L+1) expected amortized. Searches along edges, creates suffix or
# splits an edge; Python string slicing copies characters, including an old suffix that
# can be longer than the inserted word.
# Auxiliary Space Complexity: O(m+L+a+1) conservative peak during label copying/map
# resizing; O(1) control state. New labels become retained, but old and new strings may
# coexist and dictionary reallocation may be temporary; account for their size rather than
# hiding copies.
#
# 6. __contains__
# Time Complexity: O(m+1) expected. Walks edges then verifies full final label length and
# terminal flag.
# Auxiliary Space Complexity: O(1). Fixed indices and references.
#
# 7. has_prefix
# Time Complexity: O(m+1) expected. Walks until entire prefix consumed, even if inside
# edge.
# Auxiliary Space Complexity: O(1). Fixed state.
#
# 8. remove
# Time Complexity: O(m+L+1) expected. Saves path, verifies terminal, prunes and possibly
# concatenates edge labels; comparison consumes at most m characters, copying costs L.
# Auxiliary Space Complexity: O(m+L+1). Path length at most m, and label concatenation
# allocates a new string while old labels still exist.
#
# 9. words_with_prefix
# Time Complexity: O(m+s+Q+1) expected to consume (plus retained map-capacity scan
# overhead). Finds matching edge; copies prefix before that edge, passes full edge label
# and enumerates descendants.
# Auxiliary Space Complexity: O(m+h+1) excluding yielded strings. Prefix slice uses O(m)
# characters and traversal maintains O(h+1) iterators/labels.
#
# 10. _words (shared helper)
# Time Complexity: O(s+Q+1) to consume (plus retained map-capacity scan overhead). Follows
# descendant edges, appends label references, joins when emitting a word.
# Auxiliary Space Complexity: O(h+1) beyond supplied path, excluding yielded strings.
# Active path/stack grow with edge depth, not number of all descendants.
#
# Storage Space Complexity and Trade-offs
# For K stored words, the compressed tree has O(K+1) active nodes because nonterminal
# non-root intermediate nodes branch, and terminal nodes correspond to words. Total label
# characters are bounded by the number of distinct prefixes represented before
# compression. Thus storage includes both node/link count and label length, plus retained
# dictionary capacity. Compression saves node metadata but splitting and joining strings
# incurs copies. In the analysis above, a denotes maximum child-map capacity involved in
# one resize.
