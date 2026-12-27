# Epoch Converter

Convert Unix epoch seconds or milliseconds to UTC ISO 8601, and convert timezone-aware ISO timestamps back to epoch values. The tool uses only Python's standard library and does not depend on the machine's local timezone.

## Requirements

- Python 3.11 or later
- No dependencies or network access

## Usage

```powershell
py epoch_converter.py to-iso 1710000000
py epoch_converter.py to-iso 1710000000000 --unit milliseconds
py epoch_converter.py to-epoch 2024-03-09T16:00:00+09:00 --unit seconds
```

ISO input must include `Z` or an explicit timezone offset. Fractional epoch values are supported to microsecond precision. Whole epoch values are emitted as JSON integers; fractional epoch values are decimal strings so their precision is preserved. Out-of-range dates, invalid numbers, and timezone-free datetimes return exit code `2`.

## Tests

```powershell
py -3.12 -m unittest discover -s tests -v
py -3.11 -m unittest discover -s tests -v
```
