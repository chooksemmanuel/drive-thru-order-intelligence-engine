import json
from src.parser import MenuAwareOrderParser
from src.ai_parser import AIStyleOrderParser


def main():
    print("Drive-Thru Order Intelligence Engine v4")
    print("Choose mode: rule, ai, or compare")
    print("Type a messy drive-thru order. Type 'exit' to quit.")
    print("-" * 60)

    rule_parser = MenuAwareOrderParser(menu_path="data/menu.json")
    ai_parser = AIStyleOrderParser(menu_path="data/menu.json")

    mode = input("Mode [rule/ai/compare]: ").strip().lower()
    if mode not in {"rule", "ai", "compare"}:
        print("Invalid mode selected. Defaulting to compare.")
        mode = "compare"

    while True:
        user_input = input("\nCustomer order: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Session ended.")
            break

        if mode == "rule":
            parsed = rule_parser.parse(user_input).to_json()
            print("\nRule-based structured order JSON:")
            print(json.dumps(parsed, indent=2))

        elif mode == "ai":
            parsed = ai_parser.parse(user_input)
            print("\nAI/NLP-style structured order JSON:")
            print(json.dumps(parsed, indent=2))

        else:
            rule_output = rule_parser.parse(user_input).to_json()
            ai_output = ai_parser.parse(user_input)

            print("\nRule-based output:")
            print(json.dumps(rule_output, indent=2))

            print("\nAI/NLP-style output:")
            print(json.dumps(ai_output, indent=2))


if __name__ == "__main__":
    main()
