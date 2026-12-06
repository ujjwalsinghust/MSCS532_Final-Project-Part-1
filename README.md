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

## Recorded findings
The included measurements were produced on the student's Mac using Python 3.9.6.
The runtime reported x86_64 and 14 logical CPUs. At 4,096 fixed-density points,
median time fell from 1,329.655 ms to 10.967 ms (121.24x). With all points in one
cell, time changed from 1,459.944 ms to 1,386.824 ms (1.05x), and both methods still
checked every pair. Traced peak extra allocations at fixed density were
263,324 bytes for the baseline and 819,088 bytes for the grid.
These are sample measurements, not guaranteed performance.

All 13 tests passed. Timings include input validation, snapshots, building the
index, and consuming all output. Generation is excluded. Each median pools 15
samples over three seeded inputs. Memory uses one separate seed-532 run per
method and excludes preallocated input. It is not whole-process RSS.
Expected grid cost is O(n + C), where C is the candidate count, under ordinary
hashing and bounded integer arithmetic. Clustering permits O(n^2) behavior.

## GitHub submission
Create a repository and upload this folder's contents. Copy the actual repository
URL into the source-code Word document before submitting it to Blackboard.
The repository URL has not been created or supplied in this package.

## Evidence provenance
The two mac_*.png images are actual terminal screenshots supplied by the student.
Older Linux logs and rendered log images are excluded from this package.
The environment.json run_label is an inherited hard-coded string in benchmark.py,
not a detected machine identity. Use its python, platform, machine and cpu_count
fields with the terminal screenshots. The original environment record and source
hashes are preserved without alteration.
