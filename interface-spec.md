# Virtual Sensor Monitor — Interface Specification (v1.0)

## 1. System Overview
This specification defines the data and virtual hardware abstraction interface for a simulated multi-channel embedded sensor monitor. The interface ingests time-series telemetry packets (CSV or JSON) from three virtual sensor channels (`voltage`, `current`, `temperature`), enforces type and physical range constraints, evaluates threshold crossings, and outputs standardized telemetry frames.

## 2. Input Data Interface (Telemetry Frame Schema)
All incoming sensor records must conform to the following 6-field schema:

| Field Name | Data Type | Format / Pattern | Required | Description |
| :--- | :--- | :--- | :--- | :--- |
| `sample_id` | `string` | `^SAMPLE-\d{4}$` (e.g., `SAMPLE-0001`) | Yes | Unique synthetic record identifier. Must be preserved strictly as text. |
| `timestamp` | `string` | ISO-8601 UTC (`YYYY-MM-DDTHH:MM:SSZ`) | Yes | UTC acquisition timestamp of the sensor reading. |
| `sensor` | `string` | Enum: `voltage`, `current`, `temperature` | Yes | Virtual sensor channel identifier (lowercase). |
| `value` | `float` / `int` | Numeric (`>= 0`) | Yes | Measured physical quantity in channel-assigned engineering units. |
| `threshold` | `float` / `int` | Numeric (`> 0`) | Yes | Configured alert trip point in the same unit as `value`. |
| `status` | `string` | Enum: `open`, `pending`, `closed` | Yes | Workflow/acknowledgment state of the sample event. |

## 3. Virtual Sensor Channel & Engineering Unit Mapping
Because the raw practice dataset uses dimensionless numeric values, this interface binds each virtual sensor channel to standard engineering units, simulated ADC resolution, and operating bounds:

| Virtual Sensor | Engineering Unit | Symbol | Valid Operating Range | Nominal Threshold Range | Simulated Interface Bus |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `voltage` | Volts | `V` | `0.0 V` to `100.0 V` | `48.0 V` to `60.0 V` | Virtual I2C ADC (12-bit, `0x48`) |
| `current` | Milliamperes | `mA` | `0.0 mA` to `100.0 mA` | `40.0 mA` to `57.0 mA` | Virtual SPI Shunt Monitor (`CS0`) |
| `temperature` | Degrees Celsius | `°C` | `-40.0 °C` to `125.0 °C` | `40.0 °C` to `59.0 °C` | Virtual 1-Wire / Internal Temp Sensor |

## 4. Interface Constraints & Validation Rules
1. **Null / Missing Value Policy:** No field may be `null`, empty (`""`), or omitted. Missing values must **never** be silently imputed or replaced with `0`; the record must be rejected with error code `ERR_MISSING_FIELD`.
2. **Identifier Preservation:** `sample_id` must remain an exact string (e.g., `SAMPLE-0001`) without stripping prefixes or leading zeros.
3. **Timestamp Integrity:** `timestamp` must strictly follow ISO-8601 UTC format ending in `Z`.
4. **Channel & Range Bounds:**
   - `sensor` must match `{voltage, current, temperature}`.
   - `value` and `threshold` must be valid finite numbers within the channel's valid operating range (`0–100 V`, `0–100 mA`, `-40–125 °C`). Values outside these physical bounds raise `ERR_OUT_OF_RANGE`.
5. **Status Enumeration:** `status` must match `{open, pending, closed}`. Any other string raises `ERR_INVALID_STATUS`.

## 5. Output Data Interface (Processed Telemetry Record)
Upon passing validation, the interface emits an enriched record appending three deterministic fields without altering the original 6 input fields:

| Output Field | Data Type | Derivation Rule | Example |
| :--- | :--- | :--- | :--- |
| `unit` | `string` | Mapped from `sensor` (`V`, `mA`, `°C`) | `V` |
| `threshold_exceeded` | `boolean` | `True` if `value > threshold`, else `False` | `False` |
| `validation_state` | `string` | `VALID` if all constraints pass, else `INVALID:<ERR_CODE>` | `VALID` |
