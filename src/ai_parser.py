import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.parser import MenuAwareOrderParser


class AIStyleOrderParser:
    """
    AI/NLP parser layer.

    This class is designed as the "with AI" side of the project.
    The current implementation is API-ready but does not require an API key.
    It uses a structured reasoning-style extraction pipeline and can later be
    replaced with a real LLM call while keeping the same output schema.

    Why this design matters:
    - The rule parser proves the non-AI baseline.
    - This parser represents the AI/NLP extraction layer.
    - Both parsers can be compared on the same test orders.
    """

    def __init__(self, menu_path: str = "data/menu.json"):
        self.rule_parser = MenuAwareOrderParser(menu_path=menu_path)
        self.menu = self.rule_parser.menu

    def build_llm_prompt(self, customer_text: str) -> str:
        """
        Builds a prompt that can be sent to an LLM in a future version.
        This keeps prompt engineering work visible and reusable.
        """
        menu_summary = [
            {
                "id": item["id"],
                "name": item["name"],
                "aliases": item["aliases"],
                "category": item["category"]
            }
            for item in self.menu["items"]
        ]

        return f"""
You are a drive-thru restaurant order extraction system.

Task:
Convert the customer's messy order into structured JSON.

Rules:
- Use only menu items from the provided menu.
- Preserve quantities, sizes, sides, drinks, and modifiers.
- If the order is ambiguous, set requires_clarification to true.
- If the customer is picking up a delivery order, set interaction_type to delivery_pickup.
- If the customer is correcting a previous order but the full context is missing, ask for clarification.
- Return valid JSON only.

Menu:
{json.dumps(menu_summary, indent=2)}

Customer order:
{customer_text}

Required JSON schema:
{{
  "interaction_type": "new_order | order_correction | delivery_pickup",
  "items": [
    {{
      "item_id": "string",
      "name": "string",
      "quantity": 1,
      "size": "small | medium | large | null",
      "combo": true,
      "side": "string | null",
      "drink": "string | null",
      "modifiers": []
    }}
  ],
  "confidence_score": 0.0,
  "requires_clarification": false,
  "clarification_question": null,
  "detected_language": "en | fr | mixed-fr-en",
  "notes": []
}}
""".strip()

    def parse(self, text: str) -> Dict[str, Any]:
        """
        Current AI-style parser.

        For now, it enhances the rule-based output with more semantic handling:
        - correction intent
        - split-modifier detection
        - mixed-language awareness
        - AI-ready prompt visibility

        A future implementation can replace this method with an actual LLM call.
        """
        baseline = self.rule_parser.parse(text).to_json()
        normalized = baseline["normalized_text"]

        notes = list(baseline.get("notes", []))
        items = baseline.get("items", [])

        # Semantic clue: "both with coke" applies drink to quantity-based order.
        if items and "both with coke" in normalized:
            for item in items:
                item["drink"] = "COKE"
            if "AI-style semantic rule applied: detected shared drink across multiple items." not in notes:
                notes.append("AI-style semantic rule applied: detected shared drink across multiple items.")

        # Semantic clue: split modifier across two items should trigger clarification.
        split_modifier_patterns = [
            "make 1 no mayo",
            "make one no mayo",
            "one no mayo",
            "one with no mayo",
            "one with no onions",
            "one no onions"
        ]
        if items and any(pattern in normalized for pattern in split_modifier_patterns):
            baseline["requires_clarification"] = True
            baseline["clarification_question"] = "Just to confirm, should the modifier apply to only one item or all matching items?"
            if "AI-style semantic rule applied: split modifier detected." not in notes:
                notes.append("AI-style semantic rule applied: split modifier detected.")

        # Correction flow: keep detected drink if present even when the main item is missing.
        if baseline["interaction_type"] == "order_correction":
            drink = self.rule_parser.detect_drink(normalized)
            modifiers = self.rule_parser.detect_modifiers(normalized)
            baseline["correction_details"] = {
                "new_drink": drink,
                "modifiers": modifiers
            }
            baseline["requires_clarification"] = True
            baseline["clarification_question"] = "I can update that. Which item should this change apply to?"
            if "AI-style semantic rule applied: correction details extracted." not in notes:
                notes.append("AI-style semantic rule applied: correction details extracted.")

        # Delivery pickup: extract platform/name in a basic way.
        if baseline["interaction_type"] == "delivery_pickup":
            pickup = self.extract_pickup_details(text)
            baseline["pickup_details"] = pickup
            if "AI-style semantic rule applied: delivery pickup details extracted." not in notes:
                notes.append("AI-style semantic rule applied: delivery pickup details extracted.")

        baseline["notes"] = notes
        baseline["evidence"]["parser_version"] = "v4_ai_style_parser_api_ready"
        baseline["evidence"]["llm_prompt_preview"] = self.build_llm_prompt(text)[:900] + "..."
        baseline["parser_type"] = "ai_style_api_ready"

        # Confidence adjustment for semantic enrichment.
        if notes and baseline["confidence_score"] < 0.9:
            baseline["confidence_score"] = min(0.95, round(baseline["confidence_score"] + 0.08, 2))

        return baseline

    def extract_pickup_details(self, text: str) -> Dict[str, Optional[str]]:
        lowered = text.lower()
        platform = None
        if "doordash" in lowered:
            platform = "DoorDash"
        elif "uber" in lowered:
            platform = "Uber Eats"
        elif "skip" in lowered:
            platform = "SkipTheDishes"

        name = None
        match = re.search(r"for\s+([a-zA-Z]+)", text)
        if match:
            name = match.group(1)

        return {
            "platform": platform,
            "customer_name": name
        }
