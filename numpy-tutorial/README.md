# Numpy Tutorial: First Steps in Data Science

This folder contains the sample code for the [NumPy Tutorial](https://realpython.com/numpy-tutorial/) by @rpalo.

## Installing

First, you will need to have the dependencies installed:

```shell
$ python -m pip install -r requirements.txt
```

## Usage

These examples all make use of the [Jupyter Notebook](https://jupyter-notebook.readthedocs.io/en/stable/). To run the examples, make sure the correct virtual environment is active (you may have to deactivate and reactivate after installing requirements), and run:

```shell
$ jupyter notebook
```

You should see listings for each of the example files.  You can open them up and run them cell by cell to see how they perform.  Feel free to make small changes to the code to see how those affect things.

## Complexity Notes (`np.sum`)

In `maclaurin.ipynb` (the `e_x` code cell using `np.sum((x**n) / fac(n))`), fixed-width integer summation over an array of `n` total elements performs $\Theta(n)$ worst-case algorithmic work because every element must contribute to the reduction. The companion benchmark isolates `np.sum` on `int64` arrays rather than benchmarking the complete Maclaurin approximation or its floating-point term calculation. Observed wall-clock timings are affected by SIMD vectorization, memory bandwidth, CPU caching, and Python/NumPy call overhead; theoretical $\Theta(n)$ complexity is distinct from empirical timings, and measuring three array sizes does not prove asymptotic complexity.

Focused integer-reduction contract (`np.int64` scalar output, input unchanged):

```python
>>> import numpy as np
>>> a0 = np.array([], dtype=np.int64)
>>> int(np.sum(a0)), isinstance(np.sum(a0), np.int64)
(0, True)
>>> a1 = np.array([5], dtype=np.int64)
>>> int(np.sum(a1)), isinstance(np.sum(a1), np.int64)
(5, True)
>>> a4 = np.array([2, 4, 6, 8], dtype=np.int64)
>>> int(np.sum(a4)), a4.tolist()
(20, [2, 4, 6, 8])
```
