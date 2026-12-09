# R32-T004 — FIFO & Instance Isolation Invariant Testing for `queue/src/graph.py` (`City` & `Queue`)

> **Note:** `work/` contains coursework artifacts and must **not** be included in any later upstream PR.

## Assignment Interpretation & `City` / `Queue` Distinction

In `queue/src/graph.py`, `City` is a `NamedTuple` (`name`, `country`, `year`, `latitude`, `longitude`) with `from_dict()`. `City` does **not** implement queue operations. Instead, `graph.py` imports `Queue` from `queues.py` and uses it in graph traversal algorithms (`breadth_first_traverse`, `shortest_path`). Accordingly, this task tests the FIFO, size, empty-state, and instance-isolation invariants of `graph.Queue` using `graph.City` instances as queue elements, without modifying `City` or `Queue` public interfaces.

## Source-Line References & Public Contract

- `queue/src/graph.py` lines 11–26 (after docstring, lines 17–32): `City(NamedTuple)` with immutable fields `name: str`, `country: str`, `year: int | None`, `latitude: float`, `longitude: float`, and `from_dict(cls, attrs)` converting `xlabel`, `country`, `int(year) or None`, `float(latitude)`, `float(longitude)`.
- `queue/src/graph.py` line 8: `from queues import MutableMinHeap, Queue, Stack`.
- `queue/src/graph.py` lines 41–53 & 59–75 (post-docstring lines 47–59 & 65–81): `breadth_first_traverse` and `shortest_path` construct `Queue(source)`, test truthiness (`while queue:`), `queue.dequeue()`, and `queue.enqueue(neighbor)`.
- `queue/src/queues.py` lines 10–16: `IterableMixin.__len__` returns `len(self._elements)`; `__iter__` yields `self.dequeue()` while `len(self) > 0` (destructive iteration).
- `queue/src/queues.py` lines 19–27: `Queue.__init__(self, *elements)` stores `self._elements = deque(elements)` (instance-local); `enqueue` appends to right (returns `None`); `dequeue` calls `popleft()` (raises `IndexError` when empty, inferred from `collections.deque.popleft()`).

## Mandatory A/B/C/D Fixture & Independent List Model

- `queue/src/test_graph.py` tests the 9-step A/B/C/D sequence (`[A, B, C, D]` removal order, `len`, `bool`, `IndexError` on empty dequeue, and post-drain reuse).
- 128 generated property cases (`test_prop_001`..`test_prop_128`, `random.Random(32004 + case_id)`, 10–40 operations each) compare `Queue` against an independent Python `list` model (`append` / `pop(0)`), alternating single-queue FIFO/drain checks and two-queue interleaved isolation checks.

## Baseline, Final, and Mutation Outcomes

- **Baseline (unchanged `graph.py`):** 131 tests passed in 0.004s (3 deterministic + 128 generated).
- **Final (with `City` docstring in `graph.py`):** 131 tests passed in 0.003s (`deterministic=3/3, generated: available=128, attempted=128, completed=128, passed=128, failed=0, skipped=0`).
- **Mutation experiments (all 9 exited with code `1`):** LIFO dequeue, broken `__len__`, shared storage, empty-dequeue returning `None`, missing test file, zero tests, all skipped, generated property tests skipped only, and `< 100` generated cases.

## Environment & Reproducible Commands

```sh
python3 -m venv $HOME/.venvs/r32_t004
source $HOME/.venvs/r32_t004/bin/activate
python -m pip install ruff==0.14.1 networkx
python3 work/R32-T004/check.py
python3 -m unittest discover -s queue/src -p "test_graph.py" -v
ruff check queue/src/graph.py queue/src/test_graph.py work/R32-T004/check.py
ruff format --check queue/src/graph.py queue/src/test_graph.py work/R32-T004/check.py
python3 .github/workflows/dircheck.py
```

## Known Limitations & Inherited CI

- `.github/workflows/dircheck.py` flags `work/` because `work/` is a coursework directory outside upstream PR scope.
- `load_graph` (`pygraphviz`) and message-broker modules are not exercised in these unit/property tests.
