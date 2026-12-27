"""Convert Unix epoch values and timezone-aware ISO 8601 timestamps in UTC."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_SCALE = {"seconds": Decimal(1_000_000), "milliseconds": Decimal(1_000)}


def epoch_to_iso(value: str, unit: str) -> str:
    if unit not in _SCALE:
        raise ValueError("unit must be seconds or milliseconds")
    try:
        amount = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("epoch value must be a finite decimal number") from exc
    if not amount.is_finite():
        raise ValueError("epoch value must be finite")
    microseconds = amount * _SCALE[unit]
    if microseconds != microseconds.to_integral_value():
        raise ValueError("epoch value has precision finer than one microsecond")
    try:
        result = _EPOCH + timedelta(microseconds=int(microseconds))
    except OverflowError as exc:
        raise ValueError("epoch value is outside the supported datetime range") from exc
    return result.isoformat(timespec="auto").replace("+00:00", "Z")


def iso_to_epoch(value: str, unit: str) -> int | Decimal:
    if unit not in _SCALE:
        raise ValueError("unit must be seconds or milliseconds")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"invalid ISO 8601 datetime: {value!r}") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("ISO datetime must include a timezone offset")
    delta = parsed.astimezone(timezone.utc) - _EPOCH
    micros = delta.days * 86_400_000_000 + delta.seconds * 1_000_000 + delta.microseconds
    divisor = _SCALE[unit]
    result = Decimal(micros) / divisor
    return int(result) if result == result.to_integral_value() else result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Convert Unix epoch seconds/milliseconds and ISO 8601 timestamps.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    to_iso = subparsers.add_parser("to-iso", help="convert epoch value to UTC ISO 8601")
    to_iso.add_argument("value")
    to_iso.add_argument("--unit", choices=tuple(_SCALE), default="seconds")
    to_epoch = subparsers.add_parser("to-epoch", help="convert timezone-aware ISO 8601 to epoch")
    to_epoch.add_argument("value")
    to_epoch.add_argument("--unit", choices=tuple(_SCALE), default="seconds")
    args = parser.parse_args(argv)
    try:
        if args.command == "to-iso":
            result = {"iso": epoch_to_iso(args.value, args.unit), "unit": args.unit}
        else:
            epoch = iso_to_epoch(args.value, args.unit)
            # JSON has no Decimal type; use a decimal string instead of losing
            # fractional precision by converting it to a binary float.
            result = {"epoch": format(epoch, "f") if isinstance(epoch, Decimal) else epoch, "unit": args.unit}
    except ValueError as exc:
        print(f"epoch-converter: {exc}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
