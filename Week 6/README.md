# Week 6 — RISC-V and gem5

This folder contains the Week 6 computer architecture lab files.

- `benchmarks/` contains the encryption, matrix multiplication and sorting benchmarks.
- `build/` contains the compiled benchmark binaries.
- `gem5/` contains the RISC-V simulation configurations.
- `lab01/` contains the pipeline example and its assembly and object files.
- `results/` contains simulation statistics, configurations and the summary CSV.
- `extract_metrics.py` collects metrics into `results/metrics_summary.csv`.
- `Makefile` builds the benchmarks with the RISC-V cross-compiler.

Run `make` from this directory to build the benchmarks. Run
`python3 extract_metrics.py` to regenerate the metrics summary.
