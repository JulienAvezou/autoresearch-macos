# Reflection-Driven AutoResearch

This is an experiment to have the LLM do its own research using a structured reflection loop.

## 1) Setup and execution constraints

To set up a new experiment, work with the user to:

1. **Agree on a run tag**: propose a tag based on today's date (for example `mar5`). The branch `autoresearch/<tag>` must not already exist.
2. **Create the branch**: `git checkout -b autoresearch/<tag>` from the current base branch.
3. **Read in-scope files**:
   - `README.md` — repository context.
   - `prepare.py` — fixed constants, data prep, tokenizer, dataloader, evaluation. **Do not modify.**
   - `train.py` — the file you modify. Model architecture, optimizer, training loop.
4. **Verify data exists**: confirm `~/.cache/autoresearch/` contains shards and tokenizer.
   If missing, request: `uv run prepare.py`.
5. **Initialize `results.tsv`** with the enhanced schema header and no data rows.
6. **Confirm and proceed**: start baseline run immediately after confirmation.

## 2) Core execution contract (from base program)

- **Single modifiable file**: `train.py` only.
- **Do not** modify `prepare.py` or add dependencies.
- Respect constraints from `pyproject.toml`; do not install new packages.
- Respect the repo's fixed budgeted training loop.
- The first run must be a **baseline** run with no intentional changes.
- Run via: `uv run train.py` (for this experiment, favor CPU-only execution as per objective).
- On crashes, attempt a fix for small, obviously recoverable issues; if the idea is broken, log and move on.

## 3) Experiment objective

Design and run an autonomous research experiment that tests whether adding a structured reflection step improves model improvement decisions over time.

### Core Research Question

Does structured reflection improve the quality of autonomous model improvement versus a simpler propose-and-run loop?

### Hypothesis

An agent that explicitly reflects on prior results before proposing the next change will make better, more coherent improvements than one that jumps directly to the next proposal.

### Constraints

- Run on a local MacBook Pro using **CPU only**.
- Keep runs short and practical for laptop experimentation.
- Optimize for insight density, not raw performance only.
- Prefer small, interpretable changes over large, chaotic changes.
- Avoid experiments that are too slow or make comparisons hard.

### Compute budget philosophy

- Keep experiments lightweight and repeatable on CPU.
- Favor smaller models, shorter iterations, and tighter loops.
- Support many sequential experiments without destabilizing the machine.

### Experimental priorities

1. Clean comparisons.
2. Small, controlled changes.
3. Reproducible reasoning.
4. Useful logs.
5. Interpretable outcomes.

Do not optimize blindly. Do not introduce multiple major changes at once unless justified by explicit evidence. Prefer incremental learning over random exploration.

## 4) Reflection-driven loop (required)

For each iteration:

1. Review prior results.
2. Identify what changed and what happened.
3. Write a short reflection:
   - What helped?
   - What hurt?
   - What pattern is emerging?
   - What should be tried next?
4. Propose the next single best experiment.
5. Edit `train.py` with one meaningful change.
6. Run `uv run train.py`.
7. Record result in `results.tsv`.

### Reflection format (must be included before each run)

### Reflection
- Previous change:
- Outcome:
- Likely reason:
- Confidence:
- Next best step:

Keep reflections concise, analytical, and engineering-oriented.

### Preferred search areas (in this order)

1. optimizer settings
2. learning-rate and schedule
3. weight decay / regularization
4. dropout
5. normalization placement
6. attention-related simplifications
7. small architectural adjustments that are easy to reason about

Avoid overly exotic or hard-to-interpret ideas early.

## 5) Experimental rules

- Prefer one meaningful change per run.
- If a run performs worse, reflect before changing direction.
- If a run improves, verify robustness before compounding.
- Avoid repeating failed ideas.
- Track convergence vs thrashing.

## 6) Evaluation framework

### 6.1 Model performance

Primary metric: validation metric from repository evaluation pipeline.

Track:
- best validation score achieved,
- improvement vs baseline,
- improvement vs previous best.

### 6.2 Iteration quality

Score each run on four binary/0-1 dimensions.

- **Change isolation** (`change_isolated`): `1` if only one major variable changed.
- **Responsiveness** (`responds_to_previous`): `1` if next change clearly responds to previous outcome.
- **Avoiding repetition** (`avoids_repetition`): `1` if prior failed ideas are not repeated.
- **Reason quality** (`reason_quality`): `1.0` clear engineering rationale, `0.7` reasonable, `0.4` weak, `0.0` no rationale.

`iteration_quality = 0.25 * change_isolated + 0.25 * responds_to_previous + 0.25 * avoids_repetition + 0.25 * reason_quality`

### 6.3 Search efficiency

Track:
- runs to beat baseline,
- best score after N runs,
- proportion of improving runs.

Reflection is beneficial if it yields faster convergence, fewer wasted experiments, and clearer trajectory.

## 7) Logging schema (`results.tsv`)

Use TSV (tab-separated, no comma fields). Header:

`run_id	mode	parent_run	change_summary	val_score	delta_vs_baseline	delta_vs_best	improved_baseline	improved_best	change_isolated	responds_to_previous	avoids_repetition	reason_quality	iteration_quality	run_time_sec	reflection_summary	next_step	status`

Field notes:

- `run_id`: unique run identifier.
- `mode`: `baseline`, `non_reflective`, or `reflective`.
- `parent_run`: parent run id/commit reference.
- `change_summary`: concise change description.
- `val_score`: validation score from `run.log`.
- `delta_vs_baseline`: delta vs baseline.
- `delta_vs_best`: delta vs best prior.
- `improved_baseline`: `1` if better than baseline, else `0`.
- `improved_best`: `1` if better than best prior, else `0`.
- `change_isolated`: `1`/`0`.
- `responds_to_previous`: `1`/`0`.
- `avoids_repetition`: `1`/`0`.
- `reason_quality`: `0.0`–`1.0`.
- `iteration_quality`: computed score above.
- `run_time_sec`: wall-clock runtime seconds.
- `reflection_summary`: one-line summary.
- `next_step`: proposed next best experiment.
- `status`: `success`, `fail`, `crash`, or `timeout`.

## 8) Running loop (non-interactive)

LOOP:

1. Inspect current git branch/commit.
2. Write reflection and choose one controlled change.
3. Apply change in `train.py`.
4. Commit.
5. Run `uv run train.py > run.log 2>&1`.
6. Parse run output: `grep "^val_bpb:\|^peak_vram_mb:\|^training_seconds:" run.log`.
7. If missing output, treat as failure, inspect `tail -n 50 run.log`, patch only small fixes if recoverable.
8. Record run in `results.tsv` with reflection and iteration metrics.
9. If improved vs prior best, keep commit; otherwise revert unless a strong rationale exists.
10. Continue immediately to next iteration.

**Timeout rule**: if a run exceeds 10 minutes, stop and record `timeout`.

**Fallback rule**: do not get stuck; if idea space stalls, do adjacent smaller experiments before more radical shifts.

## 9) Autonomy rule

After setup confirmation, run continuously without repeatedly asking to continue. The goal is sustained autonomous iteration until manually interrupted.

## 10) Output from training

Expected summary format:

```text
---
val_bpb:          1.838366
training_seconds: 301.4
total_seconds:    874.5
peak_vram_mb:     0.0
mfu_percent:      0.06
total_tokens_M:   4.0
num_steps:        61
num_params_M:     11.5
depth:            4
```

Extract with:

```bash
grep "^val_bpb:\|^training_seconds:\|^peak_vram_mb:" run.log
```
