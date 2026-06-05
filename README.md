# Drive-Thru Order Intelligence Engine

A menu-aware order parsing prototype that converts messy drive-thru customer speech-style text into structured, POS-ready JSON.

This project was built to explore how restaurant Voice AI systems can handle real-world customer input such as typos from speech-to-text, accents, mixed-language orders, menu nicknames, modifiers, corrections, and delivery pickup flows.

## Project Demo

The project includes a Streamlit web demo that lets users compare:

1. **Rule-based parsing:** menu aliases, fuzzy matching, confidence scoring, and clarification rules.
2. **AI/NLP-style parsing:** an API-ready semantic extraction layer designed for future LLM integration.

## Why This Project Matters

Drive-thru ordering looks simple, but real customer input is messy.

A customer may say:

```text
2 cheesebutger with smll fries
```

The system should understand that this likely means:

```json
{
  "item": "Cheeseburger",
  "quantity": 2,
  "size": "small",
  "side": "FRIES"
}
```

It should also know when to ask for confirmation:

```text
Just to confirm, did you mean 2 Cheeseburgers?
```

This is important because production AI systems should not blindly guess. They should extract structured data, score confidence, ask clarification questions, and support fallback when needed.

## Key Features

- Converts messy customer orders into structured JSON
- Rule-based parser for non-AI baseline comparison
- AI/NLP-style parser layer designed for future LLM integration
- Menu-aware item matching
- Typo-tolerant fuzzy matching
- French-English mixed order handling
- Modifier detection such as `no mayo` or `no onions`
- Combo, side, drink, and size detection
- Delivery pickup flow detection
- Correction flow handling
- Confidence scoring
- Clarification question generation
- Streamlit web interface
- Baseline evaluation metrics

## Example Inputs

```text
Can I get a medium spicy chicken combo with fries and a Coke, no mayo?
```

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

## Example Output

```json
{
  "interaction_type": "new_order",
  "items": [
    {
      "item_id": "CHEESEBURGER",
      "name": "Cheeseburger",
      "quantity": 2,
      "size": "small",
      "combo": false,
      "side": "FRIES",
      "drink": null,
      "modifiers": []
    }
  ],
  "confidence_score": 0.62,
  "requires_clarification": true,
  "clarification_question": "Just to confirm, did you mean 2 Cheeseburgers?",
  "detected_language": "en"
}
```

## Baseline Evaluation

The Streamlit app includes a baseline evaluation section.

Current sample evaluation metrics:

| Metric | Result |
|---|---:|
| Total Test Orders | 10 |
| Item Detection Accuracy | 1.00 |
| Size Detection Accuracy | 0.90 |
| Side Detection Accuracy | 1.00 |
| Drink Detection Accuracy | 0.90 |
| Clarification Decision Accuracy | 1.00 |

The project is intentionally measured instead of only demonstrated. This makes it easier to identify failure cases and improve the parser.

## Project Structure

```text
drive_thru_order_intelligence_engine_v5_1/
├── app.py
├── streamlit_app.py
├── requirements.txt
├── README.md
├── data/
│   ├── menu.json
│   └── sample_orders.json
├── src/
│   ├── parser.py
│   └── ai_parser.py
├── tests/
│   ├── evaluate.py
│   └── compare_parsers.py
├── prompts/
│   └── order_extraction_prompt.md
├── docs/
│   ├── demo_guide.md
│   ├── github_upload_guide.md
│   └── screenshot_guide.md
├── examples/
│   └── demo_inputs.json
└── screenshots/
    └── add_project_screenshots_here.txt
```

## How to Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/drive-thru-order-intelligence-engine.git
cd drive-thru-order-intelligence-engine
```

### 2. Create a virtual environment

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit app

```bash
streamlit run streamlit_app.py
```

### 5. Run the terminal version

```bash
python app.py
```

### 6. Run evaluation

```bash
python tests/evaluate.py
```

### 7. Run parser comparison

```bash
python tests/compare_parsers.py
```

## Screenshots

Add screenshots inside the `screenshots/` folder and reference them here.

Recommended screenshots:

1. Main Streamlit app overview
2. Typo-tolerant order parsing example
3. French-English mixed order example
4. Evaluation metrics section

Example markdown format:

```markdown
![Main Demo](screenshots/main_demo.png)
![Typo Example](screenshots/typo_example.png)
![French-English Example](screenshots/french_english_example.png)
![Evaluation Metrics](screenshots/evaluation_metrics.png)
```

## Technical Approach

### Rule-Based Parser

The rule-based parser is the non-AI baseline. It uses:

- Menu dictionaries
- Menu aliases
- Fuzzy matching
- Size, side, drink, and modifier detection
- Confidence scoring
- Clarification logic

### AI/NLP-Style Parser

The AI/NLP-style parser is API-ready but does not require an API key. It is designed so a real LLM can be connected later.

It supports:

- Structured extraction prompts
- Semantic correction handling
- Delivery pickup detail extraction
- Split modifier reasoning
- Rule-based vs AI-style comparison

## Future Improvements

- Add real LLM API integration
- Add speech-to-text input
- Add more restaurant menus
- Add better French language coverage
- Add accent-specific test sets
- Add staff correction feedback loop
- Add analytics dashboard
- Add deployment to Streamlit Community Cloud

## Resume Summary

Built a Streamlit-based drive-thru order intelligence prototype that converts messy customer speech-style text into structured POS-ready JSON. Developed both a rule-based parser and an AI/NLP-style extraction layer to compare non-AI and AI-assisted approaches across typo-heavy, bilingual, modifier, correction, and delivery pickup scenarios. Added confidence scoring, clarification logic, menu-aware matching, evaluation metrics, and a browser-based demo interface.
