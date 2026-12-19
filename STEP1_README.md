# MediGuide — Step 1: Formal Evaluation Framework

## What was added

1. `eval_cases.json`
   - 10 labeled first-aid scenarios.
   - Each case has an expected severity and critical steps.
   - Expand this to 30–50 cases before presenting the final project results.

2. `prompt.py`
   - Centralizes the current first-aid prompt.
   - `PROMPT_VERSION` lets you track prompt iterations.

3. `evaluate.py`
   - Calls the same Groq model used by the project.
   - Scores:
     - overall pass rate
     - severity accuracy
     - critical-step coverage
   - Saves every run under `eval_results/`.

4. `app_original.py`
   - Backup of the uploaded application.

## Run

From this folder:

```bash
pip install groq
```

Set the API key in the environment for the evaluation process, then:

```bash
python evaluate.py
```

The console will produce a real result such as:

`Overall pass rate: 70.0%`
`Severity accuracy: 80.0%`
`Critical-step coverage: 85.0%`

Do NOT claim a percentage until you actually run the evaluator.

## Important

This is the first version of the evaluator. The scoring is deliberately transparent and simple:
- severity is checked from the response text
- each critical step gets a coverage score

For the final project, we should expand the dataset to 30–50 carefully reviewed cases and then improve the scoring if needed.

## Next implementation

After Step 1 is running and we have a baseline number, Step 4 will add an independent severity classifier so the application's risk decision no longer depends on the generated free-text response.
