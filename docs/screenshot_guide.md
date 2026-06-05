# Screenshot Guide

Use this guide to capture clean screenshots for GitHub.

## Before Taking Screenshots

1. Open the Streamlit app.
2. Use Chrome or Edge.
3. Zoom out to 80% or 90% if the output is too wide.
4. Use `Win + Shift + S` to capture only the important part.
5. Save screenshots inside the `screenshots/` folder.

## Screenshot 1: Main Demo

Capture:

- Project title
- Short project description
- Sidebar controls
- Customer order box
- Parse Order button

Suggested filename:

```text
screenshots/main_demo.png
```

## Screenshot 2: Typo Handling

Input:

```text
2 cheesebutger with smll fries
```

Capture:

- Clarification question
- Screenshot Summary tab
- Main item = Cheeseburger
- Quantity = 2
- Size = small
- Side = FRIES

Suggested filename:

```text
screenshots/typo_handling.png
```

## Screenshot 3: French-English Mixed Order

Input:

```text
Bonjour, je veux un combo poulet épicé avec frites et un Coke.
```

Capture:

- Screenshot Summary tab
- Main item = Spicy Chicken Sandwich
- Combo = Yes
- Side = FRIES
- Drink = COKE
- Language = mixed-fr-en

Suggested filename:

```text
screenshots/french_english_order.png
```

## Screenshot 4: Double Cheeseburger Typo

Input:

```text
Can I get a dubble cheese burger combo with frys and cok?
```

Capture:

- Main item = Double Cheeseburger
- Combo = Yes
- Side = FRIES
- Drink = COKE

Suggested filename:

```text
screenshots/double_cheeseburger_typo.png
```

## Screenshot 5: Evaluation Metrics

Scroll to Baseline Evaluation and click:

```text
Run Evaluation
```

Capture the metrics:

- Total Test Orders
- Item Detection Accuracy
- Size Detection Accuracy
- Side Detection Accuracy
- Drink Detection Accuracy
- Clarification Decision Accuracy

Suggested filename:

```text
screenshots/evaluation_metrics.png
```

## Add Screenshots to README

After adding screenshots, paste this section into the README:

```markdown
## Screenshots

### Main Demo
![Main Demo](screenshots/main_demo.png)

### Typo Handling
![Typo Handling](screenshots/typo_handling.png)

### French-English Mixed Order
![French-English Mixed Order](screenshots/french_english_order.png)

### Evaluation Metrics
![Evaluation Metrics](screenshots/evaluation_metrics.png)
```
