"""Bounded JSON stdin/stdout interface; diagnostics are JSON on stderr."""
import json
import sys

from .solver import MAX_REQUEST_BYTES, canonical, run


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field: " + key)
        result[key] = value
    return result


def _constant(value):
    raise ValueError("nonfinite JSON number: " + value)


def main():
    try:
        raw = sys.stdin.buffer.read(MAX_REQUEST_BYTES + 1)
        if len(raw) > MAX_REQUEST_BYTES:
            raise ValueError("request exceeds 128 KiB budget")
        request = json.loads(raw.decode("utf-8"), object_pairs_hook=_object, parse_constant=_constant)
        result = run(request)
        sys.stdout.buffer.write(canonical(result) + b"\n")
        return 0
    except (ValueError, TypeError, UnicodeError, RecursionError, OverflowError) as exc:
        sys.stderr.write(json.dumps({"schema": "isgt.refusal.v1", "error": str(exc)}, ensure_ascii=True) + "\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
