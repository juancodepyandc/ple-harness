# Writeup tools

Scripts used for the Writeup figures and for local runs. None of them is part of the harness.

- `flatten.py`: local-only rebuild of the 12 large task images with the runtime stage starting `FROM builder`, so they fit a ~70 GB build disk. Graders and task files are unchanged.
- `fig_arch.py`, `figures.py`, `fig_fail.py` (+ `failures.json`): Figures 1 to 4, read from the local `eval/run.py` output folders (paths at the top of each script).
