#!/usr/bin/env python3
"""Calcula o mesmo hash curto (6 chars) exibido no codebook para verificar código digitado."""

from __future__ import annotations

import sys
from pathlib import Path

from build_tex import parse_file


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python scripts/hash.py <arquivo1> [arquivo2 ...]")
        sys.exit(1)

    for raw_path in sys.argv[1:]:
        path = Path(raw_path)
        if not path.is_file():
            print(f"{raw_path}: arquivo não encontrado")
            continue
        entry = parse_file(path)
        if entry is None:
            print(f"{raw_path}: arquivo vazio")
            continue
        print(f"#{entry.code_hash}  {path}")


if __name__ == "__main__":
    main()
