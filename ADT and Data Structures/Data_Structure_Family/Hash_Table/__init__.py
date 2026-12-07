# A hash table maps a hashable key to a bucket or starting slot using its hash.
# Equal keys must have equal, stable hashes; distinct keys may collide.
# Tables support maps, sets, caches and indexes. Separate chaining stores
# multiple entries per bucket; open addressing probes alternative slots.
# Load factor is live entries divided by capacity. Open addressing also
# tracks the fraction of slots that have ever been occupied since rehashing.


# Both strategies expect constant-cost hashing and equality and benefit
# from even hash distribution and a bounded load. Chaining can put many
# items in one bucket. Open addressing fits entries in one slot array and
# uses a probe sequence to resolve collisions. The outer arrays can reflect
# past usage because they do not shrink.
