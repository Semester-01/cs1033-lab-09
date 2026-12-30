# Exercise L9.E2 - Categorize chemicals by molecular contaminant criteria using regex
import re
import sys
from pathlib import Path

CRITERIA = [
    ("Level_1", {"S": 1, "O": 4, "Na": 1}),
    ("Level_2", {"S": 1, "O": 3, "Mg": 1}),
    ("Level_3", {"O": 2, "Cl": 3}),
]


def parse_formula(formula):
    """Parse a hyphenated molecular formula like C6-S-O8-Na-H2-Cl3 into element counts."""
    counts = {}
    for element, qty in re.findall(r"([A-Z][a-z]*)(\d*)", formula):
        counts[element] = counts.get(element, 0) + (int(qty) if qty else 1)
    return counts


def categorize_chemical(formula):
    """Categorize a contaminant using priority-ordered consumption of element counts."""
    remaining = parse_formula(formula)
    matched = []

    for level_name, required in CRITERIA:
        if all(remaining.get(elem, 0) >= need for elem, need in required.items()):
            for elem, need in required.items():
                remaining[elem] -= need
            matched.append(level_name)

    if len(matched) == 0:
        return "Level_0"
    if len(matched) == 1:
        return matched[0]
    return "Level_4"


def analyze_contaminants(input_path, output_dir):
    buckets = {f"Level_{i}": [] for i in range(5)}

    with open(input_path, "r", encoding="utf-8") as infile:
        for line in infile:
            line = line.strip()
            if not line:
                continue
            chem_name, formula = line.split()
            category = categorize_chemical(formula)
            buckets[category].append(chem_name)

    output_dir.mkdir(parents=True, exist_ok=True)
    for level_name, names in buckets.items():
        out_file = output_dir / f"{level_name}.txt"
        content = "\n".join(names) + ("\n" if names else "")
        out_file.write_text(content, encoding="utf-8")

    return buckets


def main():
    repo_root = Path(__file__).resolve().parent.parent
    input_path = Path(sys.argv[1]) if len(sys.argv) >= 2 else repo_root / "data" / "contamination_analysis.txt"
    output_dir = Path(sys.argv[2]) if len(sys.argv) >= 3 else repo_root / "data" / "levels"

    buckets = analyze_contaminants(input_path, output_dir)
    for level_name, names in buckets.items():
        print(f"{level_name}.txt: {', '.join(names) if names else '(empty)'}")


if __name__ == "__main__":
    main()
