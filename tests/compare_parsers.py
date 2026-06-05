import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.parser import MenuAwareOrderParser
from src.ai_parser import AIStyleOrderParser


def summarize(parsed):
    return {
        "interaction_type": parsed.get("interaction_type"),
        "items": [
            {
                "item_id": item.get("item_id"),
                "quantity": item.get("quantity"),
                "size": item.get("size"),
                "combo": item.get("combo"),
                "side": item.get("side"),
                "drink": item.get("drink"),
                "modifiers": item.get("modifiers")
            }
            for item in parsed.get("items", [])
        ],
        "confidence_score": parsed.get("confidence_score"),
        "requires_clarification": parsed.get("requires_clarification"),
        "clarification_question": parsed.get("clarification_question"),
        "notes": parsed.get("notes", [])
    }


def compare():
    rule_parser = MenuAwareOrderParser(menu_path="data/menu.json")
    ai_parser = AIStyleOrderParser(menu_path="data/menu.json")
    sample_orders = json.loads(Path("data/sample_orders.json").read_text(encoding="utf-8"))

    comparisons = []

    for test in sample_orders:
        rule_output = rule_parser.parse(test["input"]).to_json()
        ai_output = ai_parser.parse(test["input"])

        comparisons.append({
            "id": test["id"],
            "scenario": test["scenario"],
            "input": test["input"],
            "rule_based_output": summarize(rule_output),
            "ai_style_output": summarize(ai_output)
        })

    output = {
        "project": "Drive-Thru Order Intelligence Engine",
        "version": "v4_reliability_patch",
        "purpose": "Compare rule-based parsing against an AI/NLP-style extraction layer after reliability fixes.",
        "total_orders_compared": len(comparisons),
        "comparisons": comparisons
    }

    Path("examples/rule_vs_ai_comparison.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    compare()
