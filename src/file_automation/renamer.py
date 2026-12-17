"""Safe batch renaming.

Safety rules enforced here:

* Dry-run is the default; nothing moves unless ``dry_run=False``.
* Existing files are never overwritten. A planned name that collides with
  an existing file (or with another planned rename) gets a ``_1``, ``_2``,
  ... suffix instead.
* Renames stay in the file's own directory. Patterns containing path
  separators, ``..`` or NUL are rejected, so a pattern can never move a
  file somewhere else or escape the target directory.
* Names Windows refuses are rejected too: reserved device names
  (``CON.txt``, ``aux.pdf``, ``COM1`` ...), ``< > : " | ? *`` and trailing
  dots/spaces. A batch renamed on Linux or macOS should not fall apart
  when the files reach a client's Windows machine or shared drive.
* Symlinks are skipped, never followed or renamed through.
* Files whose name would not change are reported as ``skipped_unchanged``.
"""

from __future__ import annotations

import re
from pathlib import Path

_PLACEHOLDERS = ("{name}", "{n}", "{ext}")
_CASES = ("lower", "upper", "title")
# Windows reserves these device names with any extension (or none):
# CON.txt and aux.pdf are as unusable there as bare CON. COM10 is fine.
_WINDOWS_RESERVED = (
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)
_WINDOWS_ILLEGAL = set('<>:"|?*')


def _validate_directory(directory: str | Path) -> Path:
    source = Path(directory).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"Directory does not exist: {source}")
    if not source.is_dir():
        raise NotADirectoryError(f"Not a directory: {source}")
    return source


def _validate_fragment(value: str, label: str) -> None:
    if any(sep in value for sep in ("/", "\\", "\x00")):
        raise ValueError(f"{label} must not contain path separators: {value!r}")
    if value.strip() in {".", ".."}:
        raise ValueError(f"{label} must not be '.' or '..'")


def _render_name(
    file_path: Path,
    index: int,
    *,
    pattern: str | None,
    prefix: str,
    suffix: str,
    find: str,
    replace: str,
    use_regex: bool,
    case: str | None,
    start: int,
    padding: int,
) -> str:
    number = f"{start + index:0{padding}d}"
    if pattern:
        rendered = (
            pattern.replace("{name}", file_path.stem)
            .replace("{n}", number)
            .replace("{ext}", file_path.suffix.lstrip("."))
        )
        # Keep the original extension unless the pattern already produced
        # one (via {ext} or an explicit ".ext" in the pattern).
        if "{ext}" not in pattern and not Path(rendered).suffix:
            rendered += file_path.suffix
        stem = Path(rendered).stem
        extension = Path(rendered).suffix
    else:
        stem = file_path.stem
        extension = file_path.suffix
        if find:
            if use_regex:
                stem = re.sub(find, replace, stem)
            else:
                stem = stem.replace(find, replace)
        if "{n}" in prefix or "{n}" in suffix:
            prefix = prefix.replace("{n}", number)
            suffix = suffix.replace("{n}", number)

    if case == "lower":
        stem = stem.lower()
    elif case == "upper":
        stem = stem.upper()
    elif case == "title":
        stem = stem.title()

    name = f"{prefix}{stem}{suffix}{extension}"
    _validate_fragment(name, "Resulting file name")
    _validate_windows_name(name, file_path)
    if not Path(name).stem.strip(" ."):
        raise ValueError(f"Rename would produce an empty file name for {file_path.name!r}")
    return name


def _validate_windows_name(name: str, file_path: Path) -> None:
    """Reject a planned name Windows would refuse or silently rewrite.

    Trailing dots/spaces are stripped by Windows, so ``report.txt `` and
    ``report.txt`` collide there even though they differ here; rejecting
    beats planning a batch that cannot land as previewed.
    """
    illegal = sorted({c for c in name if c in _WINDOWS_ILLEGAL or ord(c) < 32})
    if illegal:
        raise ValueError(
            f"Rename of {file_path.name!r} would produce {name!r}, which "
            f"contains character(s) Windows forbids in file names: "
            f"{''.join(illegal)!r}"
        )
    if name != name.rstrip(" ."):
        raise ValueError(
            f"Rename of {file_path.name!r} would produce {name!r}, ending "
            "in a dot or space that Windows silently strips"
        )
    device = name.split(".", 1)[0].strip().upper()
    if device in _WINDOWS_RESERVED:
        raise ValueError(
            f"Rename of {file_path.name!r} would produce {name!r}: "
            f"{device} is a reserved Windows device name, with any extension"
        )


def _unique_destination(destination: Path, reserved: set[Path], source: Path) -> Path:
    """First non-colliding variant of ``destination``; never overwrites."""
    candidate = destination
    counter = 1
    while candidate != source and (candidate.exists() or candidate in reserved):
        candidate = destination.parent / f"{destination.stem}_{counter}{destination.suffix}"
        counter += 1
    return candidate


def rename_files(
    directory: str | Path,
    pattern: str | None = None,
    *,
    prefix: str = "",
    suffix: str = "",
    find: str = "",
    replace: str = "",
    use_regex: bool = False,
    case: str | None = None,
    start: int = 1,
    padding: int = 3,
    recursive: bool = False,
    extensions: list[str] | None = None,
    dry_run: bool = True,
) -> list[dict]:
    """Plan (and optionally perform) a batch rename inside ``directory``.

    ``pattern`` supports ``{name}`` (original stem), ``{n}`` (sequence
    number, zero-padded to ``padding``) and ``{ext}`` (extension without
    the dot), e.g. ``"invoice-{n}"`` or ``"{name}_final"``. Without a
    pattern, ``find``/``replace`` (literal, or regex with ``use_regex``),
    ``case``, ``prefix`` and ``suffix`` transform the existing stem;
    ``{n}`` also works inside ``prefix``/``suffix``.

    Returns one dict per file: ``source``, ``destination``, ``action``
    (``would_rename`` / ``renamed`` / ``skipped_unchanged``) and
    ``collision_resolved``.
    """
    source_dir = _validate_directory(directory)

    if pattern is not None:
        _validate_fragment(pattern, "Pattern")
        if not pattern.strip():
            raise ValueError("Pattern must not be empty")
    _validate_fragment(prefix, "Prefix")
    _validate_fragment(suffix, "Suffix")
    if case is not None and case not in _CASES:
        raise ValueError(f"case must be one of {_CASES}, got {case!r}")
    if start < 0:
        raise ValueError("start must be >= 0")
    if not 1 <= padding <= 10:
        raise ValueError("padding must be between 1 and 10")
    if use_regex and find:
        re.compile(find)  # raise early on an invalid pattern
    if not (pattern or prefix or suffix or find or case):
        raise ValueError(
            "Nothing to do: pass a pattern, prefix, suffix, find/replace, or case."
        )

    wanted = None
    if extensions:
        wanted = {ext.lower() if ext.startswith(".") else f".{ext.lower()}" for ext in extensions}

    iterator = source_dir.rglob("*") if recursive else source_dir.iterdir()
    files = sorted(
        (
            path
            for path in iterator
            if path.is_file()
            and not path.is_symlink()
            and (wanted is None or path.suffix.lower() in wanted)
        ),
        key=lambda p: str(p.relative_to(source_dir)).lower(),
    )

    results: list[dict] = []
    reserved: set[Path] = set()
    for index, file_path in enumerate(files):
        new_name = _render_name(
            file_path,
            index,
            pattern=pattern,
            prefix=prefix,
            suffix=suffix,
            find=find,
            replace=replace,
            use_regex=use_regex,
            case=case,
            start=start,
            padding=padding,
        )
        planned = file_path.parent / new_name
        destination = _unique_destination(planned, reserved, file_path)
        reserved.add(destination)

        if destination == file_path:
            action = "skipped_unchanged"
        elif dry_run:
            action = "would_rename"
        else:
            # Re-check at move time: never overwrite, even if something
            # appeared on disk after planning.
            if destination.exists():
                destination = _unique_destination(destination, reserved, file_path)
                reserved.add(destination)
            file_path.rename(destination)
            action = "renamed"

        results.append(
            {
                "source": str(file_path),
                "destination": str(destination),
                "action": action,
                "collision_resolved": destination != planned,
            }
        )
    return results
