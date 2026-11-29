
"""Galileo HAS ground-truth geotagging primitives."""

__version__ = "0.1.0"

from .core import (
    CORRECTION_SOURCES,
    SCHEMA_NAME,
    SCHEMA_VERSION,
    build_ground_truth_manifest,
    serialize_manifest,
)

__all__ = [
    "__version__",
    "CORRECTION_SOURCES",
    "SCHEMA_NAME",
    "SCHEMA_VERSION",
    "build_ground_truth_manifest",
    "serialize_manifest",
]
