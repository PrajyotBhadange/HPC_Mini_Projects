# Parallel Matrix Multiplication Benchmark (C++ / OpenMP)

Benchmarks single-threaded vs. multi-threaded (OpenMP) matrix multiplication
and reports execution time, speedup, and a correctness check between the two results.

## Build
```bash
g++ -O2 -fopenmp matrix_mult.cpp -o matrix_mult
```

## Run
```bash
./matrix_mult [matrix_size] [num_threads]
# example: 800x800 matrix using 8 threads
./matrix_mult 800 8
```

## What it demonstrates
- Parallelizing nested loops with `#pragma omp parallel for` and `schedule(dynamic)`
- Measuring wall-clock time with `std::chrono`
- Validating parallel output correctness against a serial baseline
- Computing speedup (serial_time / parallel_time)

## Notes
Speedup scales with the number of physical cores available on the machine
it's run on -- on a single-core environment, speedup will be ~1x, but on
a multi-core workstation or HPC node it demonstrates real parallel gains.
