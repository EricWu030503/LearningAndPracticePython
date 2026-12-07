# Section 1 — Trie Definition
# A trie represents strings by paths whose labels form prefixes. Nodes mark
# complete keys independently of whether further descendants exist.
# Insertion follows or extends a path, exact search checks its terminal
# flag, and prefix search locates a matching subtree. Tries support
# autocomplete, dictionaries and ordered string indexes. Children here
# use character-keyed mappings; fixed-alphabet arrays are another option.


# Section 2 — Standard Trie
# Every edge consumes one character. The root represents the empty key.
# Deletion prunes an unmarked suffix with no remaining children.
class _Node:
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self.children = {}
        self.terminal = False


class Trie:
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._root = _Node()

    # Time O(m) expected, auxiliary O(1), for a string of length m.
    def _walk(self, text: str):
        node = self._root
        for char in text:
            node = node.children.get(char)
            if node is None:
                return None
        return node

    # Time O(m) expected amortized, auxiliary O(1) excluding new nodes
    # and child maps, which can resize on insertion.
    def add(self, word: str):
        node = self._root
        for char in word:
            if char not in node.children:
                node.children[char] = _Node()
            node = node.children[char]
        node.terminal = True

    # Time O(m) expected, auxiliary O(1).
    def __contains__(self, word: str):
        node = self._walk(word)
        return node is not None and node.terminal

    # Time O(m) expected, auxiliary O(1). The empty prefix names the root.
    def has_prefix(self, prefix: str):
        return self._walk(prefix) is not None

    # Time O(m) expected, auxiliary O(m).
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

    # Time O(m + s + output) expected, auxiliary O(h) excluding yielded strings.
    def words_with_prefix(self, prefix: str):
        node = self._walk(prefix)
        if node is not None:
            yield from _words(node, [prefix], False)


# Section 3 — Compressed Trie (Radix Tree)
# A nonterminal unary path can share one string edge. A branching
# insertion splits an edge at the first mismatch. Deletion joins edges
# if their intermediate node becomes nonterminal with one child.
class _RadixNode(_Node):
    # Time O(1), auxiliary O(1).
    def __init__(self, label: str):
        super().__init__()
        self.label = label


# Time O(k + 1) for k matching characters, auxiliary O(1).
def _shared(text: str, offset: int, label: str) -> int:
    match = 0
    while match < len(label) and offset + match < len(text):
        if text[offset + match] != label[match]:
            break
        match += 1
    return match


class CompressedTrie:
    # Time O(1), auxiliary O(1).
    def __init__(self):
        self._root = _RadixNode("")

    # Time O(m) expected, auxiliary O(1). Return the offset at the start
    # of the final edge so prefix search can include the rest of its label.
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

    # Time O(m + L) expected amortized, auxiliary O(1) excluding retained
    # labels and node maps; L is the copied suffix of any split edge.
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

    # Time O(m) expected, auxiliary O(1).
    def __contains__(self, word: str):
        node, start = self._walk(word)
        return node is not None and start + len(node.label) == len(word) and node.terminal

    # Time O(m) expected, auxiliary O(1). The empty prefix names the root.
    def has_prefix(self, prefix: str):
        node, _ = self._walk(prefix)
        return node is not None

    # Time O(m + L) expected, auxiliary O(m + L) during label copying;
    # L is the total length of copied labels.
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

    # Time O(m + s + output) expected, auxiliary O(m + h) excluding output.
    def words_with_prefix(self, prefix: str):
        node, start = self._walk(prefix)
        if node is not None:
            yield from _words(node, [prefix[:start], node.label], True)


# Time O(s + output) to consume s visited nodes, auxiliary O(h).
# The stack holds child iterators, and the shared path holds the edge labels.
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


# Section 4 — Complexity Analysis
# Lookup inspects each matched character once, assuming expected constant
# work per character-map access. A standard trie has one node per stored
# distinct prefix, so storage is bounded by the total inserted characters.
# Compression reduces branching/terminal node count to O(number of keys)
# and keeps labels on edges. Their total length is still bounded by the
# number of distinct prefixes. Comparing labels walks the same characters;
# splitting and concatenation allocate string copies where edges change.
# Prefix enumeration descends to the matching subtree, then visits each
# descendant once and pays additionally for every character it emits.
