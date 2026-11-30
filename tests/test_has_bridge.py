
from __future__ import annotations

import sys

import pytest

from galileo_probe.has_bridge import (
    BridgeError,
    stream_json_lines,
)


def test_json_line_stream():
    records = list(
        stream_json_lines(
            [
                sys.executable,
                "-c",
                "print('{\"latitude\": 60.0}')",
            ]
        )
    )

    assert records == [{"latitude": 60.0}]


def test_multiple_json_lines():
    records = list(
        stream_json_lines(
            [
                sys.executable,
                "-c",
                "print('{\"a\": 1}\\n{\"b\": 2}')",
            ]
        )
    )

    assert records == [{"a": 1}, {"b": 2}]


def test_invalid_json_rejected():
    with pytest.raises(BridgeError):
        list(
            stream_json_lines(
                [
                    sys.executable,
                    "-c",
                    "print('not-json')",
                ]
            )
        )


def test_non_object_rejected():
    with pytest.raises(BridgeError):
        list(
            stream_json_lines(
                [
                    sys.executable,
                    "-c",
                    "print('[1, 2, 3]')",
                ]
            )
        )


def test_nonzero_exit_rejected():
    with pytest.raises(BridgeError):
        list(
            stream_json_lines(
                [
                    sys.executable,
                    "-c",
                    "import sys; sys.exit(3)",
                ]
            )
        )


def test_timeout():
    with pytest.raises(BridgeError):
        list(
            stream_json_lines(
                [
                    sys.executable,
                    "-c",
                    "import time; time.sleep(2)",
                ],
                timeout_seconds=0.1,
            )
        )


def test_empty_command_rejected():
    with pytest.raises(BridgeError):
        list(stream_json_lines([]))
