"""Allow ``python -m file_automation`` (also used by the .pyz build)."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
