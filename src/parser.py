import json
import re
from dataclasses import dataclass, asdict
from difflib import SequenceMatcher, get_close_matches
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class MatchEvidence:
    canonical_value: str
    matched_text: str
    confidence: float
    match_type: str


@dataclass
class ParsedItem:
    item_id: str
    name: str
    quantity: int = 1
    size: Optional[str] = None
    combo: bool = False
    side: Optional[str] = None
    drink: Optional[str] = None
    modifiers: List[str] = None
    match_confidence: float = 0.0
    matched_alias: Optional[str] = None
    match_type: Optional[str] = None

    def __post_init__(self):
        if self.modifiers is None:
            self.modifiers = []


@dataclass
class ParsedOrder:
    interaction_type: str
    original_text: str
    normalized_text: str
    items: List[ParsedItem]
    confidence_score: float
    requires_clarification: bool
    clarification_question: Optional[str]
    detected_language: str
    notes: List[str]
    evidence: Dict[str, Any]

    def to_json(self) -> Dict[str, Any]:
        result = asdict(self)
        result["items"] = [asdict(item) for item in self.items]
        return result


class MenuAwareOrderParser:
    """
    Rule-based baseline parser for drive-thru order understanding.

    This parser intentionally avoids external AI services.
    It is the "without AI" comparison point for the project.
    """

    def __init__(self, menu_path: str = "data/menu.json"):
        self.menu_path = self._resolve_path(menu_path)
        self.menu = json.loads(self.menu_path.read_text(encoding="utf-8"))
        self.items = self.menu["items"]
        self.sizes = self.menu["sizes"]
        self.modifiers = self.menu["modifiers"]

        self.main_categories = {"burger", "sandwich", "chicken"}
        self.stopwords = {
            "can", "i", "get", "a", "an", "the", "with", "and", "to", "for",
            "please", "lemme", "let", "me", "want", "need", "make", "that",
            "actually", "change", "it", "one", "two", "three", "four", "five"
        }

    def _resolve_path(self, path: str) -> Path:
        candidate = Path(path)
        if candidate.exists():
            return candidate

        project_root_candidate = Path(__file__).resolve().parents[1] / path
        if project_root_candidate.exists():
            return project_root_candidate

        return candidate

    def normalize(self, text: str) -> str:
        normalized = text.lower().strip()
        normalized = normalized.replace("’", "'")
        normalized = re.sub(r"[^a-zA-Z0-9#'\séèêàç-]", " ", normalized)

        for french, english in self.menu.get("language_aliases", {}).get("fr", {}).items():
            pattern = r"\b" + re.escape(french) + r"\b"
            normalized = re.sub(pattern, english, normalized)

        quantity_words = {
            "one": "1",
            "two": "2",
            "three": "3",
            "four": "4",
            "five": "5"
        }
        for word, number in quantity_words.items():
            normalized = re.sub(rf"\b{word}\b", number, normalized)

        normalized = re.sub(r"\s+", " ", normalized).strip()

        # Phrase cleanup after French term replacement, e.g. "poulet épicé" -> "chicken spicy" -> "spicy chicken".
        normalized = normalized.replace("chicken spicy", "spicy chicken")
        normalized = normalized.replace("poulet spicy", "spicy chicken")
        normalized = normalized.replace("combo spicy chicken", "spicy chicken combo")

        return normalized

    def detect_language(self, original_text: str, normalized_text: str) -> str:
        french_markers = ["bonjour", "veux", "avec", "sans", "poulet", "frites", "épicé", "je"]
        if any(marker in original_text.lower() for marker in french_markers):
            if any(word in normalized_text for word in ["coke", "sprite", "combo", "burger", "fries"]):
                return "mixed-fr-en"
            return "fr"
        return "en"

    def similarity(self, a: str, b: str) -> float:
        return SequenceMatcher(None, a, b).ratio()

    def token_windows(self, words: List[str], min_size: int = 1, max_size: int = 5) -> List[str]:
        windows = []
        for size in range(min_size, max_size + 1):
            for i in range(0, max(0, len(words) - size + 1)):
                windows.append(" ".join(words[i:i + size]))
        return windows

    def best_phrase_match(self, normalized_text: str, aliases: List[str], threshold: float = 0.78, priority: int = 1) -> Optional[MatchEvidence]:
        if not normalized_text:
            return None

        words = normalized_text.split()
        windows = self.token_windows(words)
        candidates = []

        for alias in aliases:
            alias_len = len(alias.split())

            # Exact phrase or plural phrase match.
            if re.search(rf"\b{re.escape(alias)}s?\b", normalized_text):
                candidates.append(MatchEvidence(alias, alias, 1.0, "exact_alias"))

            for window in windows:
                if window in self.stopwords:
                    continue

                score = self.similarity(window, alias)
                adjusted_threshold = 0.74 if alias_len == 1 and len(window.split()) == 1 else threshold

                if score >= adjusted_threshold:
                    candidates.append(
                        MatchEvidence(
                            canonical_value=alias,
                            matched_text=window,
                            confidence=round(score, 2),
                            match_type="fuzzy_alias"
                        )
                    )

        if not candidates:
            return None

        # Prefer high confidence, then more specific/longer aliases.
        candidates.sort(key=lambda c: (c.confidence, len(c.canonical_value.split()), len(c.canonical_value)), reverse=True)
        return candidates[0]

    def detect_interaction_type(self, normalized_text: str) -> str:
        delivery_terms = ["doordash", "uber eats", "ubereats", "skip", "skip the dishes", "pickup", "pick up"]
        if any(term in normalized_text for term in delivery_terms):
            return "delivery_pickup"
        if any(term in normalized_text for term in ["change that", "change it", "actually change"]):
            return "order_correction"
        return "new_order"

    def extract_quantity_near_match(self, normalized_text: str, matched_text: Optional[str]) -> int:
        if not matched_text:
            return 1

        escaped = re.escape(matched_text)
        before_pattern = rf"(\d+)\s+{escaped}"
        before_match = re.search(before_pattern, normalized_text)
        if before_match:
            return int(before_match.group(1))

        any_number = re.search(r"\b(\d+)\b", normalized_text)
        if any_number:
            return int(any_number.group(1))

        return 1

    def detect_items(self, normalized_text: str) -> Tuple[List[ParsedItem], List[Dict[str, Any]]]:
        parsed_items = []
        evidence = []

        for item in self.items:
            if item["category"] not in self.main_categories:
                continue

            match = self.best_phrase_match(normalized_text, item["aliases"], priority=item.get("priority", 1))
            if match:
                quantity = self.extract_quantity_near_match(normalized_text, match.matched_text)
                parsed_item = ParsedItem(
                    item_id=item["id"],
                    name=item["name"],
                    quantity=quantity,
                    combo=self.detect_combo(normalized_text),
                    size=self.detect_size(normalized_text),
                    side=self.detect_side(normalized_text),
                    drink=self.detect_drink(normalized_text),
                    modifiers=self.detect_modifiers(normalized_text),
                    match_confidence=match.confidence,
                    matched_alias=match.canonical_value,
                    match_type=match.match_type
                )
                parsed_items.append(parsed_item)

                evidence.append({
                    "item_id": item["id"],
                    "name": item["name"],
                    "matched_alias": match.canonical_value,
                    "matched_text": match.matched_text,
                    "match_confidence": match.confidence,
                    "match_type": match.match_type,
                    "priority": item.get("priority", 1)
                })

        if len(parsed_items) > 1:
            priority_by_id = {ev["item_id"]: ev.get("priority", 1) for ev in evidence}
            parsed_items = sorted(
                parsed_items,
                key=lambda item: (item.match_confidence, priority_by_id.get(item.item_id, 1), len(item.matched_alias or "")),
                reverse=True
            )
            top = parsed_items[0]
            second = parsed_items[1]
            top_priority = priority_by_id.get(top.item_id, 1)
            second_priority = priority_by_id.get(second.item_id, 1)

            parsed_items = [top]
            evidence = [ev for ev in evidence if ev["item_id"] == top.item_id]

            if top.match_confidence - second.match_confidence < 0.03 and top_priority == second_priority:
                evidence.append({
                    "ambiguity": "Multiple similar item matches were found.",
                    "top_item": top.item_id,
                    "second_item": second.item_id,
                    "confidence_gap": round(top.match_confidence - second.match_confidence, 2)
                })

        return parsed_items, evidence

    def detect_combo(self, normalized_text: str) -> bool:
        combo_terms = ["combo", "meal", "make it a combo", "make that a combo"]
        return any(term in normalized_text for term in combo_terms)

    def detect_size(self, normalized_text: str) -> Optional[str]:
        words = normalized_text.split()

        # Exact/known size aliases first. This prevents "large" from being misread as "small".
        for canonical_size, aliases in self.sizes.items():
            for alias in aliases:
                if re.search(rf"\b{re.escape(alias)}\b", normalized_text):
                    return canonical_size

        # Fuzzy match only against single tokens, not arbitrary long windows.
        best_size = None
        best_score = 0.0
        for word in words:
            for canonical_size, aliases in self.sizes.items():
                for alias in aliases:
                    score = self.similarity(word, alias)
                    if score >= 0.78 and score > best_score:
                        best_score = score
                        best_size = canonical_size

        return best_size

    def detect_side(self, normalized_text: str) -> Optional[str]:
        best_side = None
        best_score = 0.0

        for item in self.items:
            if item["category"] == "side":
                match = self.best_phrase_match(normalized_text, item["aliases"], threshold=0.74)
                if match and match.confidence > best_score:
                    best_side = item["id"]
                    best_score = match.confidence

        return best_side

    def detect_drink(self, normalized_text: str) -> Optional[str]:
        best_drink = None
        best_score = 0.0

        for item in self.items:
            if item["category"] == "drink":
                match = self.best_phrase_match(normalized_text, item["aliases"], threshold=0.74)
                if match and match.confidence > best_score:
                    best_drink = item["id"]
                    best_score = match.confidence

        return best_drink

    def detect_modifiers(self, normalized_text: str) -> List[str]:
        found = []
        for modifier_type in ["remove", "add"]:
            for modifier in self.modifiers.get(modifier_type, []):
                if modifier in normalized_text:
                    cleaned = modifier.replace("sans", "no")
                    if cleaned not in found:
                        found.append(cleaned)
        # Remove singular/plural duplicates such as no onion/no onions.
        cleaned_found = []
        for modifier in found:
            if modifier.endswith("s") and modifier[:-1] in cleaned_found:
                cleaned_found.remove(modifier[:-1])
            if modifier not in cleaned_found:
                cleaned_found.append(modifier)
        return cleaned_found

    def needs_clarification(self, normalized_text, parsed_items, interaction_type, evidence):
        notes = []

        if interaction_type == "delivery_pickup":
            return False, None, ["Detected delivery pickup flow. No menu parsing needed."]

        if interaction_type == "order_correction":
            if not parsed_items:
                notes.append("Detected correction flow without full order context.")
                return True, "I can update that. Could you confirm the full item this change applies to?", notes

        if not parsed_items:
            notes.append("No primary menu item detected.")
            return True, "I did not catch the main item. Could you repeat the item name?", notes

        top_item = parsed_items[0]

        if top_item.match_type == "fuzzy_alias":
            notes.append("Main item was detected through fuzzy matching and may need confirmation.")
            return True, f"Just to confirm, did you mean {top_item.quantity} {top_item.name}{'s' if top_item.quantity > 1 else ''}?", notes

        quantity_total = sum(item.quantity for item in parsed_items)
        if quantity_total > 1 and any(item.modifiers for item in parsed_items):
            if any(pattern in normalized_text for pattern in ["one with", "1 with", "make 1", "make one", "one no", "1 no"]):
                notes.append("Modifier may apply to only one item.")
                return True, "Just to confirm, should that modifier apply to only one item or all of them?", notes

        for item in parsed_items:
            if item.combo and (item.drink is None or item.side is None):
                missing = []
                if item.side is None:
                    missing.append("side")
                if item.drink is None:
                    missing.append("drink")
                notes.append(f"Combo order is missing: {', '.join(missing)}.")
                return True, "For the combo, what drink and side would you like?", notes

        for ev in evidence:
            if isinstance(ev, dict) and ev.get("ambiguity"):
                notes.append(ev["ambiguity"])
                return True, "I found more than one possible menu item. Could you confirm the exact item?", notes

        return False, None, notes

    def calculate_confidence(self, normalized_text, parsed_items, requires_clarification, interaction_type):
        if interaction_type == "delivery_pickup":
            return 0.95

        if interaction_type == "order_correction":
            base = 0.45
        else:
            base = 0.25

        if parsed_items:
            item_conf = max(item.match_confidence for item in parsed_items)
            base += 0.40 * item_conf

        if any(item.size for item in parsed_items):
            base += 0.07

        if any(item.side for item in parsed_items):
            base += 0.08

        if any(item.drink for item in parsed_items):
            base += 0.08

        if any(item.modifiers for item in parsed_items):
            base += 0.05

        if any(item.combo for item in parsed_items):
            base += 0.05

        if requires_clarification:
            base -= 0.15

        return round(max(0.05, min(base, 0.99)), 2)

    def parse(self, text: str) -> ParsedOrder:
        normalized_text = self.normalize(text)
        detected_language = self.detect_language(text, normalized_text)
        interaction_type = self.detect_interaction_type(normalized_text)
        parsed_items, item_evidence = self.detect_items(normalized_text)

        requires_clarification, clarification_question, notes = self.needs_clarification(
            normalized_text,
            parsed_items,
            interaction_type,
            item_evidence
        )

        confidence = self.calculate_confidence(
            normalized_text,
            parsed_items,
            requires_clarification,
            interaction_type
        )

        evidence = {
            "item_matches": item_evidence,
            "parser_version": "v4_rule_based_reliability_patch"
        }

        return ParsedOrder(
            interaction_type=interaction_type,
            original_text=text,
            normalized_text=normalized_text,
            items=parsed_items,
            confidence_score=confidence,
            requires_clarification=requires_clarification,
            clarification_question=clarification_question,
            detected_language=detected_language,
            notes=notes,
            evidence=evidence
        )
