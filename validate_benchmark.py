import json
from collections import Counter
from pathlib import Path

DATASET_PATH = Path("dataset_cot_prm_benchmark.jsonl")
REQUIRED_KEYS = {
    "id",
    "language",
    "category",
    "difficulty",
    "prompt",
    "model_cot_steps",
    "first_error_step",
    "failure_taxonomy",
    "golden_cot_response",
}

def validate_and_summarize():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at {DATASET_PATH}")

    records = []
    languages = Counter()
    taxonomies = Counter()
    step_statuses = Counter()

    with DATASET_PATH.open("r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue

            record = json.loads(line)
            missing = REQUIRED_KEYS - set(record.keys())
            if missing:
                raise ValueError(f"Line {line_num} ({record.get('id')}): missing keys {missing}")

            flawed_steps = [
                s["step"] for s in record["model_cot_steps"] if s["status"] == "FLAWED"
            ]
            expected_first_error = flawed_steps[0] if flawed_steps else None
            if record["first_error_step"] != expected_first_error:
                raise ValueError(
                    f"Record {record['id']}: first_error_step={record['first_error_step']} "
                    f"does not match first FLAWED step={expected_first_error}"
                )

            records.append(record)
            languages[record["language"]] += 1
            for tax in record["failure_taxonomy"].split("/"):
                taxonomies[tax.strip()] += 1
            for step in record["model_cot_steps"]:
                step_statuses[step["status"]] += 1

    print("=" * 60)
    print("LLM REASONING & PROCESS SUPERVISION (PRM) BENCHMARK REPORT")
    print("=" * 60)
    print(f"Total Validated Benchmark Cases : {len(records)}")
    print(f"Total Audited Reasoning Steps   : {sum(step_statuses.values())}")
    print("\n--- Language Distribution ---")
    for lang, count in languages.items():
        print(f"  • {lang}: {count} cases")

    print("\n--- Step-Level Supervision Breakdown ---")
    for status, count in step_statuses.items():
        print(f"  • {status}: {count} steps")

    print("\n--- Failure Taxonomy Frequency ---")
    for tax, count in taxonomies.items():
        print(f"  • {tax}: {count}")
    print("=" * 60)
    print("STATUS: ALL SCHEMA & PRM INTEGRITY CHECKS PASSED.")

if __name__ == "__main__":
    validate_and_summarize()
