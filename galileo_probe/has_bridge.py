
"""Thin subprocess adapter for external Galileo HAS/PPP decoders.

No decoder is bundled. Configure an executable explicitly; its stdout must
contain one JSON object per line. Decoder-specific parsing belongs in an
adapter, not in the core schema module.
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
from collections.abc import Iterator, Sequence
from typing import Any


class BridgeError(RuntimeError):
    """Raised for decoder launch or output failures."""


def decoder_command_from_env() -> list[str]:
    raw = os.environ.get("GALILEO_PROBE_HAS_COMMAND", "").strip()
    if not raw:
        raise BridgeError(
            "Set GALILEO_PROBE_HAS_COMMAND to an installed HAS decoder command; "
            "no decoder is bundled."
        )
    return shlex.split(raw)


def stream_json_lines(
    command: Sequence[str],
    *,
    timeout_seconds: float | None = None,
) -> Iterator[dict[str, Any]]:
    """Yield JSON objects emitted by a decoder process, preserving line order."""
    if not command:
        raise BridgeError("decoder command cannot be empty")
    try:
        process = subprocess.Popen(
            list(command),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="strict",
        )
    except OSError as exc:
        raise BridgeError(f"could not start decoder: {exc}") from exc

    assert process.stdout is not None
    try:
        for line_number, line in enumerate(process.stdout, start=1):
            if not line.strip():
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError as exc:
                process.kill()
                raise BridgeError(f"invalid JSON on decoder stdout line {line_number}") from exc
            if not isinstance(payload, dict):
                process.kill()
                raise BridgeError(f"decoder stdout line {line_number} is not a JSON object")
            yield payload
        return_code = process.wait(timeout=timeout_seconds)
        if return_code != 0:
            stderr = process.stderr.read() if process.stderr is not None else ""
            raise BridgeError(f"decoder exited {return_code}: {stderr[-2000:]}")
    except subprocess.TimeoutExpired as exc:
        process.kill()
        process.wait()
        raise BridgeError("decoder timed out") from exc
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        process.stdout.close()
        if process.stderr is not None:
            process.stderr.close()


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="galileo-probe-has-bridge",
        description="Stream JSON-line output from an external HAS decoder.",
    )
    parser.add_argument("command", nargs="*", help="decoder command (otherwise use environment)")
    parser.add_argument("--timeout", type=float, default=None)
    args = parser.parse_args()
    try:
        command = args.command or decoder_command_from_env()
        for record in stream_json_lines(command, timeout_seconds=args.timeout):
            print(json.dumps(record, allow_nan=False, separators=(",", ":")))
    except (BridgeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
