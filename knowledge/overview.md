# Entity graphs — notes

By Aventure Cloud.

- Multi-hop questions ("which sites does this supplier reach through
  shared customers?") are graph questions; joins answer them badly.
- Diamond hierarchies double-count rollups unless descendants are a
  set, not a list. Count members once, always.
- Restricted entities must not leak through traversal: hiding the
  node but routing paths through it still reveals it exists.
- Cycles in a hierarchy are data errors; detect them, and make every
  traversal terminate even when they exist.
