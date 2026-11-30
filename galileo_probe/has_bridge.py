
"""Subprocess bridge for external Galileo HAS/PPP decoders.

No decoder is bundled.

The external executable must emit one JSON object per stdout line.
The bridge does not interpret or authenticate decoder claims.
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
    """Raised for decoder launch, timeout, or output failures."""


def decoder_command_from_env() -> list[str]:
    raw = os.environ.get(
        "GALILEO_PROBE_HAS_COMMAND",
        "",
    ).strip()

    if not raw:
        raise BridgeError(
            "Set GALILEO_PROBE_HAS_COMMAND to an installed "
            "HAS decoder command; no decoder is bundled."
        )

    command = shlex.split(raw)

    if not command:
        raise BridgeError("decoder command cannot be empty")

    return command


def stream_json_lines(
    command: Sequence[str],
    *,
    timeout_seconds: float | None = None,
) -> Iterator[dict[str, Any]]:
    """Yield JSON objects emitted by an external decoder.

    The decoder process is completed before its records are yielded.
    This guarantees timeout handling and prevents stderr pipe deadlocks.
    """

    if not command:
        raise BridgeError("decoder command cannot be empty")

    if timeout_seconds is not None and timeout_seconds <= 0:
        raise BridgeError("timeout_seconds must be greater than zero")

    try:
        completed = subprocess.run(
            list(command),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="strict",
            timeout=timeout_seconds,
            check=False,
        )

    except subprocess.TimeoutExpired as exc:
        raise BridgeError("decoder timed out") from exc

    except (OSError, UnicodeError) as exc:
        raise BridgeError(f"could not execute decoder: {exc}") from exc

    if completed.returncode != 0:
        stderr = completed.stderr[-2000:]

        raise BridgeError(
            f"decoder exited {completed.returncode}: {stderr}"
        )

    for line_number, line in enumerate(
        completed.stdout.splitlines(),
        start=1,
    ):
        if not line.strip():
            continue

        try:
            payload = json.loads(line)

        except json.JSONDecodeError as exc:
            raise BridgeError(
                f"invalid JSON on decoder stdout line {line_number}"
            ) from exc

        if not isinstance(payload, dict):
            raise BridgeError(
                f"decoder stdout line {line_number} "
                "is not a JSON object"
            )

        try:
            json.dumps(payload, allow_nan=False)

        except (TypeError, ValueError) as exc:
            raise BridgeError(
                f"decoder stdout line {line_number} "
                "contains non-standard JSON values"
            ) from exc

        yield payload


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="galileo-probe-has-bridge",
        description=(
            "Read JSON-line output from an external HAS decoder."
        ),
    )

    parser.add_argument(
        "command",
        nargs="*",
        help="Decoder command; otherwise use environment configuration.",
    )

    parser.add_argument(
        "--timeout",
        type=float,
        default=None,
    )

    args = parser.parse_args()

    try:
        command = args.command or decoder_command_from_env()

        for record in stream_json_lines(
            command,
            timeout_seconds=args.timeout,
        ):
            print(
                json.dumps(
                    record,
                    allow_nan=False,
                    separators=(",", ":"),
                )
            )

    except (BridgeError, ValueError) as exc:
        print(
            f"error: {exc}",
            file=sys.stderr,
        )
        return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
