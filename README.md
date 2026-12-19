# Log Integrity Checker

A simple Python tool that detects tampering of log files using SHA-256 hashes.

## How it works
1. First run: computes a SHA-256 hash for every log file and saves them.
2. Later runs: recomputes the hashes and compares them with the saved ones.
3. Reports any MODIFIED, MISSING or NEW files as possible tampering.

## Usage
python integrity.py <file-or-folder>
python integrity.py <file-or-folder> --reinit

- Accepts a single file or a whole folder.
- `--reinit` resets the saved hashes (use after legitimate changes).
- Exit code 0 = all OK, 1 = tampering found.

## Requirements
Python 3.8+ (no extra packages needed)