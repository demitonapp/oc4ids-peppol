"""Shared test support: put src/ on the path and locate fixtures."""

import pathlib
import sys

PROOF = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROOF / "src"))

EXAMPLES = PROOF / "examples"
INVALID = EXAMPLES / "invalid"
