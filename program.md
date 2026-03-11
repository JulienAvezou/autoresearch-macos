# Reflection-Driven AutoResearch (CPU A/B)

This repo runs autonomous GPT experiments by editing only `train.py`.
Use this as the source-of-truth for experiment control.

## 1) Scope and constraints

- Read first: `README.md`, `prepare.py`, `train.py`.
- **Only editable file for experiments: `train.py`.**
- Do not edit dependencies or `prepare.py`.
- Keep changes small and isolated.
- Use CPU-first mode for this experiment.

## 2) Baseline setup

1. Create a branch like `autoresearch/<tag>`.
2. Verify `~/.cache/autoresearch/` has shards and tokenizer.
3. If missing, run `uv run prepare.py`.
4. Create `results.tsv` with header:

```text
run_id	mode	parent_run	change_summary	val_score	delta_vs_baseline	delta_vs_best	improved_baseline	improved_best	change_isolated	responds_to_previous	avoids_repetition	reason_quality	iteration_quality	run_time_sec	reflection_summary	next_step	status
```

## 3) CPU-safe baseline config (first run)

Use these baseline hyperparameters:

- `ASPECT_RATIO = 48`
- `DEPTH = 2`
- `TOTAL_BATCH_SIZE = 2**13`
- `DEVICE_BATCH_SIZE = 4`

If still too slow, only this one fallback is allowed:

- `TOTAL_BATCH_SIZE = 2**12`
- `DEVICE_BATCH_SIZE = 2`

## 4) A/B experiment design

- **A = non_reflective**
  - Run the next change from a fixed queue.
  - Do not do outcome-based reasoning before choosing the change.
- **B = reflective**
  - Before each change, write:

### Reflection
- Previous change:
- Outcome:
- Likely reason:
- Confidence:
- Next best step:

  Then make one isolated change.

Plan:
- Shared baseline first.
- Then 3 runs in A and 3 runs in B.
- Keep candidate list fixed and use one change per run.

Candidate list:
1. optimizer settings / learning rate
2. LR schedule
3. weight decay / reg
4. tiny normalization tweak
5. small attention simplification
6. small architectural adjustment

## 5) Run loop (minimal)

1. Edit one change in `train.py`.
2. Commit.
3. Run: `uv run train.py > run.log 2>&1`.
4. Parse:
   `grep "^val_bpb:\|^training_seconds:\|^total_seconds:\|^peak_vram_mb:" run.log`
5. If missing, `tail -n 50 run.log` and mark `crash`.
6. Write one row in `results.tsv`.
7. If improved: keep; else revert unless there is explicit rationale.

## 6) Metrics for A vs B (lightweight)

Track per mode:
- best `val_bpb`
- runs to beat baseline
- improvement ratio (`improved_runs / total_runs`)
- best improvement vs baseline
- average run time (`run_time_sec`)

And maintain:
- `iteration_quality` = 0.25*(change_isolated + responds_to_previous + avoids_repetition + reason_quality)

## 7) Autonomy

After baseline and setup confirmation, continue automatically until the A/B quota is complete or user stops.
