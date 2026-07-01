import json
from pathlib import Path


def load_cases(cases_path: Path) -> list[dict]:
    with cases_path.open(encoding="utf-8") as file:
        return json.load(file)


def summarize_case(case: dict) -> str:
    symptoms = ", ".join(case.get("symptoms", []))
    return (
        f"{case['id']} | {case['athlete']} ({case['sport']}) | "
        f"symptoms: {symptoms} | load: {case.get('training_load', 'unknown')}"
    )


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    cases_path = project_root / "cases" / "sample_cases.json"
    cases = load_cases(cases_path)

    print("Loaded sample recovery cases:\n")
    for case in cases:
        print(f"- {summarize_case(case)}")


if __name__ == "__main__":
    main()
