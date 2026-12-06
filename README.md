# SWYNEX Embedded Systems Internship — Task 01: Define Interfaces

## Project Overview
This repository contains the interface specification, validation logic, and test evidence for **Task 01 (Define Interfaces)** of the simulated Sensor Monitor project. All inputs are synthetic practice records (`practice-data.csv`, `mock-input.json`) and labeled synthetic edge cases (`synthetic-test-cases.json`).

## Tools & Environment
- **Language:** Python 3.10+ (Standard Library: `csv`, `json`, `datetime` — zero external dependencies)
- **Environment:** Local sandbox (Ubuntu Linux / Windows dual-boot development environment)
- **Version Control:** Git / GitHub (`SWYNEX-Define-interfaces`)

## Input-to-Output Workflow
1. **Input Ingestion:** `src/interface_validator.py` reads the unmodified `input/practice-data.csv` (24 records, 6 fields: `sample_id`, `timestamp`, `sensor`, `value`, `threshold`, `status`) and `input/synthetic-test-cases.json` (3 edge-case records).
2. **Schema & Constraint Verification:** Each record is verified against `interface-spec.md` for non-null fields, `SAMPLE-XXXX` text formatting, ISO-8601 UTC timestamps, valid sensor enums, physical operating limits, and valid status enums.
3. **Output Generation:** Validated records are written to `output/validated-output.csv` with engineering units (`V`, `mA`, `°C`), threshold comparison flags (`threshold_exceeded`), and `validation_state` status codes.
4. **Test Recording:** Results for `T01` (Normal), `T02` (Missing/Empty), and `T03` (Constraint Violation) are documented in `output/validation-template.csv`.

## How to Reproduce
```bash
# Clone the repository and run the validator from the root directory
python3 src/interface_validator.py > output/validation-log.txt
cat output/validation-log.txt
