import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.parser import MenuAwareOrderParser
from src.ai_parser import AIStyleOrderParser


st.set_page_config(
    page_title="Drive-Thru Order Intelligence Engine",
    page_icon="🍔",
    layout="wide"
)


@st.cache_resource
def load_parsers():
    rule_parser = MenuAwareOrderParser(menu_path="data/menu.json")
    ai_parser = AIStyleOrderParser(menu_path="data/menu.json")
    return rule_parser, ai_parser


def get_first_item(parsed_output):
    items = parsed_output.get("items", [])
    return items[0] if items else {}


def make_order_summary(parsed_output):
    item = get_first_item(parsed_output)

    return pd.DataFrame(
        [
            {"Field": "Interaction Type", "Value": parsed_output.get("interaction_type")},
            {"Field": "Detected Language", "Value": parsed_output.get("detected_language")},
            {"Field": "Main Item", "Value": item.get("name", "No item detected")},
            {"Field": "Item ID", "Value": item.get("item_id", "-")},
            {"Field": "Quantity", "Value": item.get("quantity", "-")},
            {"Field": "Size", "Value": item.get("size") or "-"},
            {"Field": "Combo", "Value": "Yes" if item.get("combo") else "No"},
            {"Field": "Side", "Value": item.get("side") or "-"},
            {"Field": "Drink", "Value": item.get("drink") or "-"},
            {"Field": "Modifiers", "Value": ", ".join(item.get("modifiers", [])) if item.get("modifiers") else "-"},
            {"Field": "Match Type", "Value": item.get("match_type") or "-"},
            {"Field": "Match Confidence", "Value": item.get("match_confidence", "-")},
            {"Field": "Overall Confidence", "Value": parsed_output.get("confidence_score")},
            {"Field": "Clarification Needed", "Value": "Yes" if parsed_output.get("requires_clarification") else "No"},
            {"Field": "Clarification Question", "Value": parsed_output.get("clarification_question") or "-"},
        ]
    )


def make_parsed_items_table(parsed_output):
    items = parsed_output.get("items", [])
    if not items:
        return pd.DataFrame(
            columns=[
                "Item ID", "Name", "Qty", "Size", "Combo",
                "Side", "Drink", "Modifiers", "Match Type", "Match Confidence"
            ]
        )

    rows = []
    for item in items:
        rows.append({
            "Item ID": item.get("item_id"),
            "Name": item.get("name"),
            "Qty": item.get("quantity"),
            "Size": item.get("size"),
            "Combo": item.get("combo"),
            "Side": item.get("side"),
            "Drink": item.get("drink"),
            "Modifiers": ", ".join(item.get("modifiers", [])),
            "Match Type": item.get("match_type"),
            "Match Confidence": item.get("match_confidence")
        })
    return pd.DataFrame(rows)


def show_compact_metrics(parsed_output):
    cols = st.columns(4)
    cols[0].metric("Interaction", parsed_output.get("interaction_type"))
    cols[1].metric("Confidence", parsed_output.get("confidence_score"))
    cols[2].metric("Clarification?", "Yes" if parsed_output.get("requires_clarification") else "No")
    cols[3].metric("Language", parsed_output.get("detected_language"))


def show_parser_output(title, parsed_output):
    st.subheader(title)

    show_compact_metrics(parsed_output)

    if parsed_output.get("clarification_question"):
        st.warning(parsed_output.get("clarification_question"))

    summary_tab, table_tab, json_tab, notes_tab = st.tabs(
        ["Screenshot Summary", "Parsed Table", "Full JSON", "Notes"]
    )

    with summary_tab:
        st.caption("Compact view designed for screenshots and portfolio presentation.")
        st.dataframe(
            make_order_summary(parsed_output),
            use_container_width=True,
            hide_index=True
        )

    with table_tab:
        st.dataframe(
            make_parsed_items_table(parsed_output),
            use_container_width=True,
            hide_index=True
        )

    with json_tab:
        st.json(parsed_output)

    with notes_tab:
        notes = parsed_output.get("notes", [])
        if notes:
            for note in notes:
                st.write(f"- {note}")
        else:
            st.write("No notes for this output.")


def load_sample_orders():
    sample_path = Path("data/sample_orders.json")
    if not sample_path.exists():
        return []
    return json.loads(sample_path.read_text(encoding="utf-8"))


def run_evaluation(rule_parser):
    sample_orders = load_sample_orders()
    if not sample_orders:
        return {}, []

    results = []
    counts = {
        "item": 0,
        "side": 0,
        "drink": 0,
        "size": 0,
        "clarification": 0
    }

    for test in sample_orders:
        parsed = rule_parser.parse(test["input"]).to_json()
        predicted_items = [item["item_id"] for item in parsed["items"]]
        first = parsed["items"][0] if parsed["items"] else {}

        item_match = all(item in predicted_items for item in test["expected_items"])
        side_match = first.get("side") == test.get("expected_side")
        drink_match = first.get("drink") == test.get("expected_drink")
        size_match = first.get("size") == test.get("expected_size")
        clarification_match = parsed["requires_clarification"] == test["expected_requires_clarification"]

        counts["item"] += int(item_match)
        counts["side"] += int(side_match)
        counts["drink"] += int(drink_match)
        counts["size"] += int(size_match)
        counts["clarification"] += int(clarification_match)

        results.append({
            "ID": test["id"],
            "Scenario": test["scenario"],
            "Input": test["input"],
            "Predicted Items": ", ".join(predicted_items),
            "Expected Items": ", ".join(test["expected_items"]),
            "Item Match": item_match,
            "Predicted Size": first.get("size"),
            "Expected Size": test.get("expected_size"),
            "Size Match": size_match,
            "Predicted Side": first.get("side"),
            "Expected Side": test.get("expected_side"),
            "Side Match": side_match,
            "Predicted Drink": first.get("drink"),
            "Expected Drink": test.get("expected_drink"),
            "Drink Match": drink_match,
            "Clarification Match": clarification_match,
            "Confidence": parsed["confidence_score"]
        })

    total = len(sample_orders)
    metrics = {
        "Total Test Orders": total,
        "Item Detection Accuracy": round(counts["item"] / total, 2),
        "Size Detection Accuracy": round(counts["size"] / total, 2),
        "Side Detection Accuracy": round(counts["side"] / total, 2),
        "Drink Detection Accuracy": round(counts["drink"] / total, 2),
        "Clarification Decision Accuracy": round(counts["clarification"] / total, 2),
    }

    return metrics, results


rule_parser, ai_parser = load_parsers()

st.title("Drive-Thru Order Intelligence Engine")
st.caption("Menu-aware order parsing for messy drive-thru customer requests")

st.markdown(
    """
This demo converts messy customer speech-style text into structured, POS-ready JSON.

It compares two approaches:

1. **Rule-based parser:** deterministic logic, menu aliases, fuzzy matching, confidence scoring, and clarification rules.
2. **AI/NLP-style parser:** API-ready semantic layer designed for future LLM integration.
"""
)

with st.sidebar:
    st.header("Demo Controls")
    mode = st.radio(
        "Choose parser mode",
        ["Compare both", "Rule-based only", "AI/NLP-style only"],
        index=0
    )

    st.header("Try a sample order")
    sample_options = [
        "Can I get a medium spicy chicken combo with fries and a Coke, no mayo?",
        "2 cheesebutger with smll fries",
        "Bonjour, je veux un combo poulet épicé avec frites et un Coke.",
        "Can I get a dubble cheese burger combo with frys and cok?",
        "Lemme get two burgers, one with no onions and one regular.",
        "DoorDash pickup for Sarah.",
        "Actually change that Coke to Sprite and make it no mayo."
    ]

    chosen_sample = st.selectbox("Sample inputs", sample_options)

    st.header("Project Focus")
    st.write("Accent tolerance")
    st.write("Messy order parsing")
    st.write("French-English support")
    st.write("Clarification logic")
    st.write("Delivery pickup flow")
    st.write("AI vs non-AI comparison")

customer_text = st.text_area(
    "Customer order",
    value=chosen_sample,
    height=120,
    help="Type a messy drive-thru order, then click Parse Order."
)

parse_button = st.button("Parse Order", type="primary")

if parse_button:
    if not customer_text.strip():
        st.error("Please enter a customer order.")
    else:
        if mode == "Rule-based only":
            rule_output = rule_parser.parse(customer_text).to_json()
            show_parser_output("Rule-Based Parser Output", rule_output)

        elif mode == "AI/NLP-style only":
            ai_output = ai_parser.parse(customer_text)
            show_parser_output("AI/NLP-Style Parser Output", ai_output)

        else:
            rule_output = rule_parser.parse(customer_text).to_json()
            ai_output = ai_parser.parse(customer_text)

            left, right = st.columns(2)
            with left:
                show_parser_output("Rule-Based Parser Output", rule_output)
            with right:
                show_parser_output("AI/NLP-Style Parser Output", ai_output)

st.divider()

st.header("Baseline Evaluation")
st.write(
    "This section runs the rule-based parser against the project test cases so the system can be measured instead of only demonstrated."
)

if st.button("Run Evaluation"):
    metrics, results = run_evaluation(rule_parser)

    metric_cols = st.columns(len(metrics))
    for col, (name, value) in zip(metric_cols, metrics.items()):
        col.metric(name, value)

    st.dataframe(pd.DataFrame(results), use_container_width=True)

    evaluation_output = {
        "metrics": metrics,
        "results": results
    }

    st.download_button(
        label="Download evaluation JSON",
        data=json.dumps(evaluation_output, indent=2),
        file_name="evaluation_results.json",
        mime="application/json"
    )

st.divider()

st.header("Why this matters")
st.markdown(
    """
A real drive-thru AI system must handle more than clean English input. It needs to deal with typos from speech-to-text,
accents, mixed-language orders, menu nicknames, corrections, modifiers, pickup flows, and uncertainty.

This project shows the engineering loop:

- Build a non-AI baseline.
- Test messy customer orders.
- Patch failure cases.
- Add an AI/NLP-style comparison layer.
- Measure the result.
- Prepare the system for a production-style demo.
"""
)
