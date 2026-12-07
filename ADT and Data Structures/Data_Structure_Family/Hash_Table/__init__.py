# A hash table stores entries by key. A hash function converts a key into an integer;
# taking that integer modulo capacity selects a bucket or a starting slot. A collision
# occurs when different keys select the same location. Equal keys must have equal stable
# hashes. Separate chaining stores colliding entries in a collection inside their bucket.
# Open addressing keeps entries in one array and examines alternative positions (probes)
# on a collision. A load factor is the number of live entries divided by capacity. In open
# addressing, deleted markers also occupy probe paths, so the used fraction matters.
# With well-distributed hashes, bounded load, and constant-cost hashing and equality,
# lookup is expected constant time. Many collisions can make search linear. Chaining may
# grow individual buckets; open addressing trades extra empty slots for compact storage.
# Both may retain capacity after deletion. Maps, Sets, caches and symbol tables commonly
# use these structures.
