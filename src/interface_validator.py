import csv
import json
from datetime import datetime

UNIT_MAP = {
    "voltage": ("V", 0.0, 100.0),
    "current": ("mA", 0.0, 100.0),
    "temperature": ("°C", -40.0, 125.0),
}
VALID_STATUSES = {"open", "pending", "closed"}
REQUIRED_FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]


def validate_record(record: dict) -> dict:
    # 1. Check missing or empty fields (never silently replace)
    for field in REQUIRED_FIELDS:
        if field not in record or record[field] is None or str(record[field]).strip() == "":
            return {**record, "unit": "N/A", "threshold_exceeded": "N/A", "validation_state": f"INVALID:ERR_MISSING_FIELD({field})"}

    # 2. Validate sample_id format
    sample_id = str(record["sample_id"]).strip()
    if not sample_id.startswith("SAMPLE-"):
        return {**record, "unit": "N/A", "threshold_exceeded": "N/A", "validation_state": "INVALID:ERR_INVALID_ID"}

    # 3. Validate ISO-8601 UTC timestamp
    try:
        datetime.strptime(str(record["timestamp"]).strip(), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return {**record, "unit": "N/A", "threshold_exceeded": "N/A", "validation_state": "INVALID:ERR_INVALID_TIMESTAMP"}

    # 4. Validate sensor channel
    sensor = str(record["sensor"]).strip()
    if sensor not in UNIT_MAP:
        return {**record, "unit": "N/A", "threshold_exceeded": "N/A", "validation_state": f"INVALID:ERR_UNKNOWN_SENSOR({sensor})"}

    unit, min_val, max_val = UNIT_MAP[sensor]

    # 5. Validate numeric value and threshold within physical bounds
    try:
        val = float(record["value"])
        thresh = float(record["threshold"])
    except (ValueError, TypeError):
        return {**record, "unit": unit, "threshold_exceeded": "N/A", "validation_state": "INVALID:ERR_NON_NUMERIC"}

    if not (min_val <= val <= max_val) or not (min_val <= thresh <= max_val):
        return {**record, "unit": unit, "threshold_exceeded": "N/A", "validation_state": f"INVALID:ERR_OUT_OF_RANGE({val}{unit})"}

    # 6. Validate status enum
    status = str(record["status"]).strip()
    if status not in VALID_STATUSES:
        return {**record, "unit": unit, "threshold_exceeded": "N/A", "validation_state": f"INVALID:ERR_INVALID_STATUS({status})"}

    return {
        "sample_id": sample_id,
        "timestamp": record["timestamp"],
        "sensor": sensor,
        "value": record["value"],
        "threshold": record["threshold"],
        "status": status,
        "unit": unit,
        "threshold_exceeded": val > thresh,
        "validation_state": "VALID",
    }


def main():
    # T01: Normal input (practice-data.csv)
    with open("input/practice-data.csv", mode="r", encoding="utf-8") as infile:
        reader = csv.DictReader(infile)
        results = [validate_record(row) for row in reader]

    out_fields = REQUIRED_FIELDS + ["unit", "threshold_exceeded", "validation_state"]
    with open("output/validated-output.csv", mode="w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(results)

    valid_count = sum(1 for r in results if r["validation_state"] == "VALID")
    exceeded_count = sum(1 for r in results if r["threshold_exceeded"] is True)
    print(f"[T01] Processed {len(results)} practice records | VALID: {valid_count} | Threshold Exceeded: {exceeded_count}")

    # T02 & T03: Synthetic edge cases
    with open("input/synthetic-test-cases.json", mode="r", encoding="utf-8") as synfile:
        edge_cases = json.load(synfile)

    for case in edge_cases:
        res = validate_record(case)
        print(f"[{res['sample_id']}] sensor={res['sensor']} value={res['value']} -> {res['validation_state']}")


if __name__ == "__main__":
    main()
