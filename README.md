# HPC Part 1: Spatial grouping for exact neighbor search

This independent Python prototype demonstrates elimination of unnecessary
pair comparisons, inspired by Azad et al. (2023), Listing 3:
https://doi.org/10.1109/MSR59073.2023.00037
It is not a reproduction of OpenFOAM's physical collision model.

## Run
Python 3.9 or newer is required. The algorithm, tests and benchmark use only
the standard library. From this project folder:

```sh
python3 neighbors.py
python3 -m unittest -v test_neighbors.py
python3 benchmark.py
python3 -m pip install -r requirements.txt
python3 plot_results.py
```

Benchmarking may take several minutes, particularly the separately traced
memory runs. Do not interrupt it merely because the console is quiet.
For a smaller trial, use `python3 benchmark.py --sizes 64 128 --out trial_results`.
Default reruns replace the CSV results. Keep a copy of the included results
before rerunning if you need to compare machines.

## Files and contract
- neighbors.py: baseline and optimized generators, count API and diagnostics.
- test_neighbors.py: 13 tests, randomized exact pair-set comparisons and a
  100,000-point sparse stress test.
- benchmark.py: three scenarios, three seeds, five timed repetitions per seed,
  alternating implementation order, warmups, separate memory measurements.
- plot_results.py: figures based on the summary CSV.
- results/: raw timings, medians, allocation measurements, environment and actual Mac terminal screenshots.

Points must be two-dimensional integer coordinates and radius a positive
integer. Duplicate coordinates are separate particles. Outputs are unique
index pairs, with the smaller index first. The two generators return the same
set, but not necessarily the same order. Inputs are not mutated.
No periodic boundaries, floating-point geometry, physical forces, GPU or
parallel execution are implemented.


