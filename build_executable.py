#!/usr/bin/env python3
"""Build a single-file executable: dist/file-automation-tool.pyz

Uses only the standard library (zipapp). The .pyz runs anywhere Python
3.10+ is available:

    python3 build_executable.py
    ./dist/file-automation-tool.pyz demo
    python3 dist/file-automation-tool.pyz organize ./my_files
"""

from __future__ import annotations

import shutil
import tempfile
import zipapp
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "dist" / "file-automation-tool.pyz"

_MAIN = '''\
"""Entry point for the single-file .pyz build."""
from file_automation.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
'''


def build(output: Path = OUTPUT) -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="file-automation-build-") as tmp:
        stage = Path(tmp)
        shutil.copytree(
            ROOT / "src" / "file_automation",
            stage / "file_automation",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        (stage / "__main__.py").write_text(_MAIN, encoding="utf-8")
        zipapp.create_archive(
            stage, target=output, interpreter="/usr/bin/env python3", compressed=True
        )
    output.chmod(0o755)
    return output


if __name__ == "__main__":
    built = build()
    print(f"Built {built} ({built.stat().st_size:,} bytes)")
    print(f"Run it: ./{built.relative_to(ROOT)} demo")
