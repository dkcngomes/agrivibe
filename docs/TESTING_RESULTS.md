# Testing Results

The screenshots below are saved in `assets/images/`. Commands are shown with the working directory where they were run. For each command, first change to that directory, then run the command.

## Backend unit tests

Working directory: `agrivibe-backend-server`

```powershell
uv run pytest -v
```

**Recorded result:** 71 tests passed.

![Backend pytest verbose output: 71 tests passed](../assets/images/all_tests.png)

## Backend lint and test suite

Working directory: `agrivibe-backend-server`

```powershell
uvx ruff check src tests evals scripts
uv run pytest
```

**Recorded result:** Ruff checks passed and all 71 tests passed.

![Backend lint and pytest results](../assets/images/back_end_complete_test.png)

## Golden-set smoke evaluation

Working directory: `agrivibe-backend-server`

```powershell
uv run python -m evals.run_evals
```

The runner defaults to the `smoke` set and one run. The screenshot records five evaluation items with an overall score of 1.00.

![Golden-set smoke evaluation results](../assets/images/smoke_test.png)

### Offline smoke evaluation, two runs

Working directory: `agrivibe-backend-server`

```powershell
uv run python -m evals.run_evals --set smoke --runs 2 --no-langfuse --no-pinecone
```

**Recorded result:** Five items passed in both runs (overall score 1.00). Langfuse and Pinecone are disabled for this command.

![Offline smoke evaluation results](../assets/images/smoke_test_minimalist.png)

## Safety evaluation

Working directory: `agrivibe-backend-server`

```powershell
uv run python -m evals.run_evals --set safety --runs 3
```

**Recorded result:** Eight of nine items passed; `personal-nic-pattern-false-positive` failed in all three runs. The overall score was 0.89, so this screenshot records a failing safety evaluation that needs review.

![Safety evaluation results, including the failing item](../assets/images/safety_evals_test.png)

## Post-deployment evaluation

Working directory: `agrivibe-backend-server`

```powershell
uv run python -m evals.post_deploy --last 20
```

**Recorded result:** 20 of 20 production chat turns passed grading; 40 scores were written to Langfuse.

![Post-deployment evaluation results](../assets/images/post_deployment_test.png)

## Backend CI checks and evaluation gate

The GitHub Actions workflow runs these checks from `agrivibe-backend-server`. The real-model evaluation and gate steps run when backend source or evaluation files change.

```powershell
uvx ruff check src tests evals scripts
uv run pytest -q
uv run python -m evals.run_evals --set smoke --runs 2 --no-langfuse --no-pinecone
uv run python -m evals.gate
```

**Recorded result:** The GitHub Actions `checks` and `eval-gate` jobs succeeded.

![Successful backend CI checks and evaluation gate](../assets/images/cl_eval_gate.png)
