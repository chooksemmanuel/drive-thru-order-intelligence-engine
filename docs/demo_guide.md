# Demo Guide: Drive-Thru Order Intelligence Engine v5

## What v5 Adds

Version 5 adds a Streamlit web demo so the project can be shown visually instead of only through the terminal.

## How to Run the Demo

From the project folder, install the requirements:

```bash
pip install -r requirements.txt
```

Then run:

```bash
streamlit run streamlit_app.py
```

The app should open in your browser.

## Recommended Demo Inputs

Try these examples:

```text
2 cheesebutger with smll fries
```

```text
Bonjour, je veux un combo poulet épicé avec frites et un Coke.
```

```text
Can I get a dubble cheese burger combo with frys and cok?
```

```text
Lemme get two burgers, one with no onions and one regular.
```

```text
DoorDash pickup for Sarah.
```

## What to Point Out in a Demo

1. The system converts messy customer input into structured JSON.
2. It compares rule-based parsing and AI/NLP-style parsing.
3. It detects when clarification is needed.
4. It handles typos such as `cheesebutger`, `smll`, `frys`, and `cok`.
5. It supports basic French-English mixed ordering.
6. It separates delivery pickup from normal ordering.
7. It has baseline evaluation metrics instead of relying only on demos.

## Resume-Ready Bullet

Built a Streamlit demo for a drive-thru order intelligence prototype that converts messy customer speech-style text into structured POS-ready JSON, comparing rule-based and AI/NLP-style parsing across typo-heavy, bilingual, modifier, correction, and delivery pickup scenarios.
