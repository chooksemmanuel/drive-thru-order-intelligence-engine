import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.parser import MenuAwareOrderParser


def evaluate():
    parser = MenuAwareOrderParser(menu_path="data/menu.json")
    sample_orders = json.loads(Path("data/sample_orders.json").read_text(encoding="utf-8"))

    results = []
    correct_item_count = 0
    clarification_matches = 0
    side_matches = 0
    drink_matches = 0

    for test in sample_orders:
        parsed = parser.parse(test["input"])
        parsed_json = parsed.to_json()

        predicted_item_ids = [item["item_id"] for item in parsed_json["items"]]
        expected_item_ids = test["expected_items"]

        predicted_side = parsed_json["items"][0]["side"] if parsed_json["items"] else None
        predicted_drink = parsed_json["items"][0]["drink"] if parsed_json["items"] else None

        item_match = all(item in predicted_item_ids for item in expected_item_ids)
        if item_match:
            correct_item_count += 1

        clarification_match = parsed_json["requires_clarification"] == test["expected_requires_clarification"]
        if clarification_match:
            clarification_matches += 1

        side_match = predicted_side == test.get("expected_side")
        if side_match:
            side_matches += 1

        drink_match = predicted_drink == test.get("expected_drink")
        if drink_match:
            drink_matches += 1

        results.append({
            "id": test["id"],
            "scenario": test["scenario"],
            "input": test["input"],
            "predicted_items": predicted_item_ids,
            "expected_items": expected_item_ids,
            "item_match": item_match,
            "predicted_side": predicted_side,
            "expected_side": test.get("expected_side"),
            "side_match": side_match,
            "predicted_drink": predicted_drink,
            "expected_drink": test.get("expected_drink"),
            "drink_match": drink_match,
            "confidence_score": parsed_json["confidence_score"],
            "requires_clarification": parsed_json["requires_clarification"],
            "expected_requires_clarification": test["expected_requires_clarification"],
            "clarification_match": clarification_match,
            "clarification_question": parsed_json["clarification_question"]
        })

    total = len(sample_orders)
    metrics = {
        "total_test_orders": total,
        "item_detection_accuracy": round(correct_item_count / total, 2),
        "side_detection_accuracy": round(side_matches / total, 2),
        "drink_detection_accuracy": round(drink_matches / total, 2),
        "clarification_decision_accuracy": round(clarification_matches / total, 2),
        "clarification_rate": round(
            sum(1 for result in results if result["requires_clarification"]) / total,
            2
        )
    }

    output = {
        "metrics": metrics,
        "results": results
    }

    Path("examples/evaluation_results.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    evaluate()
