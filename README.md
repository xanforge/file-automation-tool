# File Automation Tool

**Tame a messy folder in minutes — safely.** Organize files by type, find true
duplicates by content, and batch-rename with patterns, all behind a dry-run
preview. Nothing moves until you say so, and existing files are **never
overwritten**.

Built by **XanForge** (Blxkhearted Xvn). Pure Python 3.10+ standard library —
no dependencies to install, nothing phoning home, your files stay on your
machine.

```bash
./run.sh demo                      # see it work on fictional files first
./run.sh organize ./my_files       # dry-run preview: nothing moves
./run.sh organize ./my_files --execute
```

## Why this exists

Downloads folders, shared drives, scanned-document inboxes and client upload
folders all decay the same way: thousands of files, cryptic names, silent
duplicates. Doing it by hand is slow and error-prone; letting a script loose
without a preview is scary. This tool is built around that fear:

- **Dry-run by default.** Every mutating command previews first. `--execute`
  is the only way anything changes.
- **Never overwrites.** Name collisions become `report_1.txt`, `report_2.txt`,
  … — including collisions *within* a planned batch, which are resolved in
  the preview, not discovered mid-run.
- **Renames can't escape.** Patterns with path separators or `..` are
  rejected, so a rename can never move a file out of its folder.
- **Duplicates are proven, not guessed.** SHA-256 content hashing (with a
  size pre-filter for speed), not just matching names. The tool reports
  groups; *you* decide what to delete. It never deletes anything.
- **Symlinks are skipped**, never followed or renamed through.

## Features

| Command | What it does |
|---|---|
| `organize <dir> [--execute]` | Recursively sort files into `Images/`, `Documents/`, `Spreadsheets/`, `Data/`, `Audio/`, `Videos/`, `Archives/`, `Other/` by extension. Already-organized category folders are left alone. |
| `duplicates <dir>` | List groups of byte-identical files (SHA-256), across subfolders. Read-only. |
| `rename <dir> [options] [--execute]` | Batch-rename with patterns (`invoice-{n}`, `{name}_final`), prefix/suffix, find-and-replace (literal or regex), case changes, extension filters, recursion. Dry-run by default. |
| `report <dir> [--output file]` | Human-readable summary of what organizing would do + duplicate groups. Saving never overwrites an existing report. |
| `demo [--keep]` | Self-contained demo on **fictional** files in a temp folder. Touches nothing real. |

## Quick start

No install needed from a clone:

```bash
git clone https://github.com/xanforge/file-automation-tool.git
cd file-automation-tool

./run.sh demo                                   # Linux/macOS
run.bat demo                                    # Windows

./run.sh organize ./my_files                    # preview
./run.sh organize ./my_files --execute          # apply
./run.sh duplicates ./my_files
./run.sh report ./my_files --output report.txt
```

Or install it as a proper command:

```bash
python -m pip install -e .
file-automation demo
file-automation organize ./my_files
```

Or build a **single-file executable** (standard-library zipapp, runs anywhere
Python 3.10+ does):

```bash
python3 build_executable.py
./dist/file-automation-tool.pyz demo
./dist/file-automation-tool.pyz organize ./my_files
```

## Rename examples

```bash
# Sequential numbering, PDFs only — preview first, then add --execute
file-automation rename ./scans --pattern "invoice-{n}" --extensions .pdf
#   scan001.pdf -> invoice-001.pdf (would_rename)

# Tidy camera/scanner names
file-automation rename ./photos --find "IMG_" --replace "holiday-" --case lower

# Regex: collapse whitespace to underscores, in subfolders too
file-automation rename ./docs --find "\s+" --replace "_" --regex --recursive

# Prefix/suffix with numbering
file-automation rename ./notes --prefix "{n}-" --suffix "-v2" --start 1 --padding 3
```

Pattern placeholders: `{name}` original name, `{n}` sequence number
(zero-padded, `--start`/`--padding` to taste), `{ext}` extension without the
dot. The original extension is kept unless your pattern specifies one.

## Safety model

1. Preview is the default; `--execute` is explicit.
2. Existing files are never overwritten — collisions get `_1`, `_2`, …
   suffixes, resolved across the whole planned batch before anything moves.
3. Rename patterns cannot contain `/`, `\` or `..`; renames stay in-folder.
   Names Windows refuses (`CON.txt`, `aux.pdf`, `invoice:001.pdf`, trailing
   dots/spaces) are rejected too, so a batch renamed here still lands on a
   client's Windows machine.
4. Nothing is ever deleted. Duplicate detection only reports.
5. Symlinks are skipped. Report saving also refuses to overwrite.

Still: run the preview, read it, and keep a backup of anything irreplaceable.
No tool can undo a move you approved — this one just makes sure you see it
first.

## Honest limitations

- Organizing is **extension-based**, not content-aware: a `.pdf` that is
  really a photo lands in `Documents/`.
- Duplicate detection is exact-content only; near-duplicates (resized images,
  re-saved documents) are not flagged.
- There is **no undo/rollback log** yet — the dry-run preview is your safety
  net.
- Very large trees are handled file-by-file in Python; fine for typical
  office/personal folders, not a distributed indexer.
- The demo uses fictional files. This is a working, tested tool, not a claim
  of client deployments — see the pilot offer below if you want it adapted
  to your workflow.

## Testing

38 unit tests (stdlib `unittest`, no install needed) cover the organizer,
renamer safety rules, duplicate detection, reporter and CLI:

```bash
python -m unittest discover -s tests -v
# or, if pytest is installed:
pytest -q
```

CI runs the suite, the demo, and a `.pyz` build + smoke test on Python
3.10–3.12 (`.github/workflows/ci.yml`); tagging `v*` publishes a release
with the executable attached (`.github/workflows/release.yml`).

## Project structure

```
file-automation-tool/
├── file-automation-tool        # executable launcher (no install)
├── run.sh / run.bat            # platform launchers
├── build_executable.py         # builds dist/file-automation-tool.pyz
├── src/file_automation/
│   ├── organizer.py            # category sorting, collision-safe moves
│   ├── renamer.py              # safe batch renaming
│   ├── duplicates.py           # SHA-256 duplicate detection
│   ├── reporter.py             # human-readable reports
│   ├── demo.py                 # fictional-files demo
│   └── cli.py                  # argparse CLI (dry-run by default)
├── tests/                      # unittest suite (organizer/renamer/duplicates/reporter/cli)
├── examples/                   # sample folders to try commands on
├── .github/workflows/          # ci.yml, demo.yml, release.yml
├── pyproject.toml
└── LICENSE                     # MIT
```

Try it on the bundled samples (copy them first if you use `--execute`):

```bash
./run.sh organize ./examples/test_files
./run.sh duplicates ./examples/test_files
```

## Want this adapted to your business? — XanForge pilot

I build small, sharp automation tools like this one for businesses drowning
in manual file, lead and spreadsheet work. If your team loses hours to messy
shared folders, scanned-document naming, or duplicate cleanup, I can adapt
this tool to your exact rules — your categories, your naming scheme, your
folder layout — or build the equivalent for your workflow.

**Pilot offer: $150–$250** for a scoped first automation (fixed scope agreed
up front, working tool + walkthrough, honest limits stated before you pay —
no inflated promises, no fake case studies; the demo above shows exactly the
kind of thing you get).

- Email: **xandamaestro@gmail.com**
- Phone/WhatsApp: **+234 703 795 0212**
- GitHub: [github.com/xanforge](https://github.com/xanforge)

Tell me what your messiest folder looks like and I'll tell you plainly
whether this can fix it.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 Blxkhearted Xvn.
