# Technical Brief: Drive-Thru Order Intelligence Engine v4

## What v4 Fixes

Version 4 patches reliability issues found in v3:

- French-English mixed order detection for `poulet épicé`.
- Size detection priority, especially `large` vs `small`.
- More specific ranking for Double Cheeseburger.
- Clarification for typo-based fuzzy matches.
- Reduced unnecessary ambiguity for clear mixed-language examples.

## Why This Matters

This shows a realistic engineering cycle: build a baseline, test messy cases, identify failures, patch the parser, rerun evaluation, and prepare a demo layer.

## Next Step

Add a Streamlit demo interface so the project is easier to show on GitHub, in a meeting, or during an interview.
