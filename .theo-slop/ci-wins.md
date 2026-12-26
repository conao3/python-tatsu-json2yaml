# CI execution time

One opportunity in .github/workflows/ci.yml lines 25-29. Enable `cache: pip` and `cache-dependency-path: pyproject.toml` in the setup-python step. Median paired installation saving on this VM is **2.739 s** before cache restore and save overhead. Hosted runner savings are unknown. Measure those costs on Python 3.14 before adopting the change.

| Pair | Empty cache (s) | Reused cache (s) | Saved (s) |
| ---: | ---: | ---: | ---: |
| 1 | 10.102006072 | 6.818729887 | 3.283276185 |
| 2 | 7.917554804 | 5.178849389 | 2.738705415 |
| 3 | 7.316760057 | 5.880667657 | 1.436092400 |

Codex Cloud VM, Python 3.12.14, pip 26.2.2. Measure subprocess wall time with perf_counter_ns for six installs, i = 0 through 5. Use a fresh target per invocation and one initially empty cache per pair. These times exclude runner queues and include dependency resolution and project builds under concurrent test load.

```sh
python -m pip install --disable-pip-version-check --cache-dir "/tmp/t26990/cache$((i/2))" --target "/tmp/t26990/install$i" '.[dev]'
```

The only job runs one install and one pytest invocation. PR concurrency cancels superseded runs and the job timeout is 15 minutes. Full checkout history supports setuptools_scm version discovery. No Cargo, Nix, forced serial builds or separate source-built CI tools appear. Both action references use release tags matching actions.lock. No workflow or lock edits required.
