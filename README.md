# File Automation Tool

A Python command-line utility for organizing files, detecting duplicate files, and generating automation reports.

## Features

- Organize files automatically by type
- Recursively process nested directories
- Detect duplicate files using SHA-256
- Safely resolve filename collisions
- Dry-run mode before making changes
- Generate human-readable reports
- Command-line interface
- Automated test coverage

## Supported Categories

- Images
- Documents
- Spreadsheets
- Data
- Audio
- Videos
- Archives
- Other

## Installation

Clone the repository:

```bash
git clone https://github.com/xanforge/file-automation-tool.git
cd file-automation-tool
python -m pip install -e .
```

## Usage
Organize Files
Preview changes without moving files:
file-automation organize ./my_files
Actually organize the files:
file-automation organize ./my_files --execute
Find Duplicate Files
file-automation duplicates ./my_files
Generate a Report
file-automation report ./my_files
Safety
The tool uses dry-run mode by default and never overwrites existing files.
Filename collisions are automatically resolved:
report.txt
report_1.txt
report_2.txt
Testing
pytest -q
Technologies
Python
pathlib
hashlib
shutil
argparse
pytest
Project Structure
file-automation-tool/
├── src/
│   └── file_automation/
│       ├── __init__.py
│       ├── organizer.py
│       ├── renamer.py
│       ├── duplicates.py
│       ├── reporter.py
│       └── cli.py
├── tests/
│   ├── __init__.py
│   └── test_organizer.py
├── examples/
├── README.md
├── pyproject.toml
├── requirements.txt
└── .gitignore
Author
Xan
GitHub: xanforge 