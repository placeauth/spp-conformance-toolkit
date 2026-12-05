# SPP mutation-discrimination evidence

Read [`REPORT.md`](REPORT.md) for the formal Foundation reproduction report and [`CHECKLIST.md`](CHECKLIST.md) for completed and follow-on work.

This package keeps the external GitHub Actions evidence separate from a fresh independent run. It retains both executions' raw outputs and records the exact normalization used for per-case comparison. It does not change fixtures, schemas, or SPP 0.1 semantics.

## Reproduce locally

Use Python 3.11 and install the exact workflow pins:

```sh
python -m pip install PyYAML==6.0.2 jsonschema==4.23.0 referencing==0.35.1 attrs==24.2.0 jsonschema-specifications==2024.10.1 rpds-py==0.20.1
```

Clone the toolkit and protocol repositories into separate clean directories, check out the revisions in [`provenance.json`](provenance.json), then run the pinned runner from SpatialRuntime:

```sh
python source/run_mutations.py /path/to/clean-toolkit /path/to/clean-spp-reference /path/to/new-results
```

The results directory must not already exist. The runner verifies the toolkit and protocol commit IDs and requires both checkouts to be clean. It writes fresh output files and mutates only a temporary copy of the reference evaluator. Keep new run output separate from the archived `independent/raw/` and `external/` directories.

Compare an external artifact extraction with a new run using:

```sh
python compare_artifacts.py /path/to/extracted-external-artifact /path/to/new-results /path/to/comparison.json
```

The archived `comparison.json` is the actual comparison from the recorded independent run; rerunning the commands above does not overwrite it unless that exact destination is supplied.
