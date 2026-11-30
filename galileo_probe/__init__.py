
"""Galileo Probe public package interface."""

from .core import (
    CORRECTION_SOURCES,
    SCHEMA_NAME,
    SCHEMA_VERSION,
    ValidationError,
    build_ground_truth_manifest,
    serialize_manifest,
)

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "SCHEMA_NAME",
    "SCHEMA_VERSION",
    "CORRECTION_SOURCES",
    "ValidationError",
    "build_ground_truth_manifest",
    "serialize_manifest",
]
