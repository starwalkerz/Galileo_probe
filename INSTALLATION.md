# Core installation
python -m pip install -e .

# Development dependencies
python -m pip install -e ".[dev]"

# Optional MAVLink integration
python -m pip install -e ".[drone]"

# Run tests
pytest

# Static analysis
ruff check .
mypy galileo_probe

# Build wheel and source distribution
python -m build

# Inspect CLI
galileo-probe --help
galileo-probe --example
galileo-probe-has-bridge --help