    # Jagadish-mdm-graph-multihop-lab

    **Graph Multi-Hop Traversal** — By Aventure Cloud.

    Relationships are master data too. This lab builds a typed entity graph for NorthHarvest and answers multi-hop questions: k-hop neighbours, shortest relationship path with edge kinds, hierarchy revenue rollups that count a shared (diamond) descendant once, disconnected components, and hierarchy cycle detection. Restricted (legal-hold) nodes are invisible to traversal by default.

    Fictional company throughout: **NorthHarvest** (invented food-distribution
    business). All data is synthetic and offline. Standard library only,
    no network, no keys, no vendor product is used or named.

    ## Run it

    ```bash
    python3 scripts/demo.py        # worked example, exits 0
    python3 scripts/eval_gate.py   # weakest-link eval gate, exit 0 = PASS
    python3 -m pytest -q           # test suite (or: uv run --with pytest python -m pytest -q)
    ```

    ## How it works

    1. `mdmgraph/core.py` — `Graph` with `neighbours()`, `shortest_path()`, `rollup()`, `components()`, `has_cycle()`.
2. Breadth-first traversal with a visited set: cycles terminate, diamonds do not double-count.
3. Restricted nodes are neither returned nor traversed through unless explicitly included.

    ## Eval gate — weakest link

    `scripts/eval_gate.py` scores several dimensions and takes the
    **minimum** as the overall score. An average would let one broken
    dimension hide behind four good ones; master-data quality does not
    work that way in production either, so the gate does not allow it here.

    ## Honest limits

    - `rollup()` is a steward function and includes restricted descendants in totals; consumer-facing rollups must filter first — the split is deliberate and documented, not hidden.
- In-memory adjacency lists; production graph stores add indexing, persistence and access control per edge.

    - Nothing here is deployed, connected to a real source system, or
      measured on real data. Numbers prove this lab's own behaviour only.
    - Rules and thresholds are hand-set teaching values, not tuned
      production parameters. A real programme would calibrate them on
      labelled data with data stewards in the loop.
