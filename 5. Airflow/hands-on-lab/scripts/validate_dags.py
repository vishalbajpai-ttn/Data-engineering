#!/usr/bin/env python3
"""Validate lab DAG imports only (fast). Full tests: validate_lab.py."""

from __future__ import annotations

import sys
from pathlib import Path

# Run validate_lab in imports-only mode
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.argv = [sys.argv[0], "--imports-only"]

from validate_lab import main

if __name__ == "__main__":
    raise SystemExit(main())