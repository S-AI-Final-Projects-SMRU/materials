# R32-T009 — Complexity Experiment for `numpy-tutorial/README.md` (`np.sum`)

> **Note:** `work/` contains coursework artifacts and must **not** be included in any later upstream PR.

## Notebook Linkage & Contract

- **Linked tutorial notebook:** `numpy-tutorial/maclaurin.ipynb`, code cell defining `e_x`, expression `np.sum((x**n) / fac(n))`.
- **Operation:** `np.sum(arr)` on `np.int64` arrays of `n` elements, returning `np.int64` scalar without mutating `arr`.
- **Complexity reasoning:** Fixed-width integer summation performs $\Theta(n)$ algorithmic work because every element contributes to the reduction. Empirical timings are affected by SIMD, memory bandwidth, caching, and call overhead; three measured sizes do not prove asymptotic complexity.

## Independent Fixtures & Benchmark Methodology

- Explicit `int64` fixtures: `[] -> 0`, `[5] -> 5`, `[2, 4, 6, 8] -> 20`, `[-3, 0, 7] -> 4`.
- Generated reference: Python built-in `sum(py_values)` over bounded `[-100, 100]` integers (`seed=32009`), preventing `int64` overflow.
- Timing: `time.perf_counter_ns()` around `np.sum(arr)` only, after warmup, with 5 fresh repetitions for `n` in `{10_000, 100_000, 1_000_000}`.

## Environment & Commands

```sh
python3 -m venv $HOME/.venvs/r32_t009
source $HOME/.venvs/r32_t009/bin/activate
python3 -m pip install -r work/R32-T009/requirements.txt
# Optional lint/format tooling:
python -m pip install ruff==0.14.1
python3 work/R32-T009/check.py
python3 -m unittest discover -s numpy-tutorial -p "test_complexity.py" -v
```

## Limitations

- `numpy-tutorial/requirements.txt` also lists `matplotlib==3.11.2` and `notebook==7.6.3` for interactive notebooks; only `numpy==2.5.4` is needed for `test_complexity.py` and `check.py`.
- `.github/workflows/dircheck.py` flags `work/` because `work/` is a coursework directory outside upstream PR scope.
