# MediGuide Step 4 — Independent Severity Classification

Files:
- severity_classifier.py — deterministic severity rule engine
- severity_rules.json — auditable symptom rules
- test_severity_classifier.py — unit tests
- evaluate_v2.py — evaluates severity against eval_cases.json

Architecture:
User symptoms -> independent severity classifier -> MILD/MODERATE/SEVERE -> risk badge
                         |
                         +-> LLM generates first-aid guidance

The LLM response is NOT used as the source of truth for severity.

Algorithm:
SEVERE indicators have highest priority, then MODERATE, then MILD.
A severe indicator overrides lower-risk indicators.
This is a prototype engineering safety layer, not a medical diagnosis.

Run tests:
python -m unittest test_severity_classifier.py -v

Run evaluation:
python evaluate_v2.py

Expected layout:
first_aid_ai/
  eval_cases.json
  evaluate/
    severity_classifier.py
    severity_rules.json
    test_severity_classifier.py
    evaluate_v2.py
    README_STEP4.md
