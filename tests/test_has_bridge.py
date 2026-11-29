
import sys

from galileo_probe.has_bridge import stream_json_lines


def test_streams_json_objects():
    records = list(stream_json_lines([
        sys.executable,
        "-c",
        "print('{\\\"solution\\\": 1}')",
    ]))
    assert records == [{"solution": 1}]
