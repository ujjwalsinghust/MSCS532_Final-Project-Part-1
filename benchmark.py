"""Reproducible end-to-end benchmark. No third-party packages required.

Three seeds, one warm-up per implementation and five alternating timed
pairs per fixture. Every call rebuilds the index, validates/snapshots input,
and consumes the complete output. Generation/verification are untimed.
Memory is measured separately with the input already allocated.
"""
import argparse
import csv
import gc
import hashlib
import json
import math
import os
import platform
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path
from neighbors import count_neighbors, candidate_counts


def fixture(n, scenario, seed):
    rng=random.Random(seed)
    side = math.isqrt(n)*8 if scenario=='fixed_density' else 256
    if scenario=='clustered': side=8
    return [(rng.randrange(side),rng.randrange(side)) for _ in range(n)]


def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--sizes',type=int,nargs='+',default=[256,1024,4096])
    p.add_argument('--out',type=Path,default=Path('results'))
    args=p.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    raw=[]; summaries=[]; memory=[]
    print('Three seeds, five timed pairs per seed; full index build included.',flush=True)
    for scenario in ('fixed_density','fixed_area','clustered'):
        for n in args.sizes:
            timings={'brute':[],'grid':[]}; cs=[]; counts=[]
            for seed in (532,533,534):
                pts=fixture(n,scenario,seed)
                expected=count_neighbors(pts,8,'brute')
                assert count_neighbors(pts,8,'grid')==expected
                counts.append(expected); cs.append(candidate_counts(pts,8)[1])
                for rep in range(5):
                    order=('brute','grid') if (rep+seed)%2==0 else ('grid','brute')
                    for method in order:
                        start=time.perf_counter_ns()
                        got=count_neighbors(pts,8,method)
                        elapsed=(time.perf_counter_ns()-start)/1e6
                        assert got==expected
                        timings[method].append(elapsed)
                        raw.append(dict(scenario=scenario,n=n,seed=seed,repeat=rep,method=method,ms=elapsed,count=got))
            b=statistics.median(timings['brute']); g=statistics.median(timings['grid'])
            row=dict(scenario=scenario,n=n,brute_median_ms=b,grid_median_ms=g,speedup=b/g,
                     brute_min_ms=min(timings['brute']),brute_max_ms=max(timings['brute']),
                     grid_min_ms=min(timings['grid']),grid_max_ms=max(timings['grid']),
                     brute_candidates=n*(n-1)//2,grid_candidates_mean=statistics.mean(cs),
                     neighbors_mean=statistics.mean(counts))
            summaries.append(row)
            # One separate memory measurement per method, using seed 532.
            pts=fixture(n,scenario,532)
            for method in ('brute','grid'):
                gc.collect(); tracemalloc.start()
                got=count_neighbors(pts,8,method)
                current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
                memory.append(dict(scenario=scenario,n=n,seed=532,method=method,peak_bytes=peak,retained_bytes=current))
            print(f'{scenario:14} n={n:5} brute={b:9.3f} ms grid={g:9.3f} ms speedup={b/g:7.2f}x verified',flush=True)
    write_csv(args.out/'raw_timings.csv',raw)
    write_csv(args.out/'summary.csv',summaries)
    write_csv(args.out/'memory.csv',memory)
    env=dict(python=sys.version,platform=platform.platform(),machine=platform.machine(),cpu_count=os.cpu_count(),
             run_label='Execution environment benchmark; not the student Mac',seeds=[532,533,534],repeats=5,warmups=1,
             radius=8,sizes=args.sizes,clock='perf_counter_ns',gc_enabled=gc.isenabled(),
             hashes={f:hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in ('neighbors.py','benchmark.py','test_neighbors.py')})
    (args.out/'environment.json').write_text(json.dumps(env,indent=2))
    print('Results saved in',args.out.resolve())


if __name__=='__main__':main()
