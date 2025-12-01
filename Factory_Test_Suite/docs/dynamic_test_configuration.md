# Dynamic Test Configuration Guide

This guide explains how to configure tests using the dynamic test system in the Factory Test Framework.

## Basic Concepts

The Factory Test Framework supports two types of tests:

1. **Static Tests**: Pre-defined test functions registered in the test registry.
2. **Dynamic Tests**: Configurable tests that can be customized via JSON parameters.

## Test Sequence Configuration

Test sequences are defined in JSON files in the `sequences` directory. A sequence is an array of test items, where each item can be:

- A simple string with the test name
- A JSON object with the test name and additional parameters

### Example Sequence

```json
[
  "initialize_hardware",
  {
    "name": "battery_percentage",
    "description": "Battery Level Test",
    "limits": {
      "LSL": 30,
      "USL": 100
    },
    "operator": ">="
  },
  "cleanup"
]
```

## Dynamic Command Tests

The `dynamic_command` test allows you to execute arbitrary device commands and verify their results. This is extremely powerful as it lets you extend test functionality without writing new Python code.

### Basic Dynamic Command

```json
{
  "name": "dynamic_command",
  "command": "get_version",
  "description": "Firmware Version Check"
}
```

### Dynamic Command with Regex Pattern

You can use a regex pattern to extract specific values from command output:

```json
{
  "name": "dynamic_command",
  "command": "get_version",
  "regex_pattern": "(\\d+\\.\\d+\\.\\d+)",
  "description": "Firmware Version Check"
}
```

### Dynamic Command with Expected Value

Check if a command returns an expected value:

```json
{
  "name": "dynamic_command",
  "command": "get_status",
  "description": "System Status Check",
  "expected_value": "OK"
}
```

### Dynamic Command with Numeric Limits

For numeric values, you can set LSL (Lower Specification Limit) and USL (Upper Specification Limit):

```json
{
  "name": "dynamic_command",
  "command": "get_temperature",
  "regex_pattern": "(\\d+\\.\\d+)",
  "limits": {
    "LSL": 10.0,
    "USL": 50.0
  },
  "operator": "between",
  "description": "Temperature Reading"
}
```

## Manual Verification Tests

Some tests require human interaction to verify results (e.g., checking LED colors, audio quality). The framework supports manual verification for both static and dynamic tests.

### Manual Verification Parameters

- `manual_verification`: Set to `true` to enable manual verification
- `verification_instructions`: Instructions for the operator to verify the test
- `verification_question`: The question to ask the operator

### Manual Verification Example

```json
{
  "name": "dynamic_command",
  "command": "setled 1 255 0 0",
  "description": "Red LED Test",
  "manual_verification": true,
  "verification_instructions": "Check if the LED turned red.\n\n1. The LED should be brightly glowing red.\n2. There should be no flickering.\n3. Only the LED at position 1 should be illuminated.",
  "verification_question": "Is the LED glowing red with proper brightness?"
}
```

## Limit Operators

For numeric tests, the following operators are supported:

- `==`: Equal to expected value
- `>=`: Greater than or equal to LSL
- `<=`: Less than or equal to USL
- `between`: Between LSL and USL (inclusive)

## Test Result Format

All tests return results in a standardized format:

```python
{
  "value": <extracted value>,
  "status": <"PASS", "FAIL", "MANUAL_VERIFY">,
  "message": <optional message, especially for failures>
}
```

Manual verification tests initially return `"status": "MANUAL_VERIFY"` and additional verification fields:

```python
{
  "value": <extracted value>,
  "status": "MANUAL_VERIFY",
  "verification_instructions": <instructions>,
  "verification_question": <question>
}
```

After manual verification, the status is updated to `"PASS"` or `"FAIL"` based on the operator's response.

## Common Test Categories

1. **Hardware Tests**: Battery level, voltage, temperature, etc.
2. **Firmware Tests**: Version check, system status, etc.
3. **I2C Device Tests**: Device detection, sensor readings, etc.
4. **LED Tests**: Color verification, sequence testing, etc.
5. **Audio Tests**: Playback quality, volume control, etc.
6. **Button Tests**: Function verification, response testing, etc.

## Best Practices

1. Always include `initialize_hardware` at the beginning of a sequence
2. Always include `cleanup` at the end of a sequence
3. Use descriptive names in the `description` field
4. Group related tests together in the sequence
5. Provide clear instructions for manual verification tests
6. Use specific questions for manual verification to get clear yes/no answers
7. Include reasonable limits for pass/fail criteria

## I2C Device Address Reference

Common I2C devices on the hardware:

- 0x08: PLD (Programmable Logic Device)
- 0x1A: DA7219 (Audio Codec)
- 0x33: LP5562 (LED Driver)
- 0x3C: Camera Module
- 0x43: FXL6408 (GPIO Expander)
- 0x47: tUSB320 (USB Type-C Port Controller)
- 0x55: Fuel Gauge (Battery Management)

## Adding New Test Types

To add a new test type:

1. Add a new function to `src/tests/basic_tests.py`
2. Decorate it with `@test(name="your_test_name", description="Your test description")`
3. Implement the test logic
4. Return a dictionary with at least `value` and `status` keys