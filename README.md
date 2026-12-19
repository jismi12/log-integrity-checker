# Log Integrity Checker


Project URL : https://roadmap.sh/projects/file-integrity-checker


A simple Python tool that detects tampering of log files using SHA-256 hashes.

If anyone edits, deletes or adds a log file after the baseline was created, the tool reports it.

## How it works

1. **First run:** computes a SHA-256 hash (a unique fingerprint) for every log file and saves them as a baseline.
2. **Later runs:** recomputes the hashes and compares them with the saved baseline.
3. **Report:** any `MODIFIED`, `MISSING` or `NEW` file is shown as possible tampering.
4. **Re-initialize:** after legitimate changes (for example log rotation), reset the baseline with `--reinit`.

## Features

- Accepts a single log file or a whole directory (including sub-folders)
- Uses the SHA-256 cryptographic hash
- Stores the baseline in a hidden folder in your home directory (`~/.log_integrity`), readable only by the owner
- Keeps a separate baseline for each file or folder you protect
- Clear report of every discrepancy
- Manual re-initialization with `--reinit`
- Exit code `0` when everything is OK, `1` when tampering is found (useful for scripts)

## Requirements

- Python 3.8 or newer
- No extra packages needed

## Usage

```
python integrity.py <file-or-folder>
python integrity.py <file-or-folder> --reinit
```

## Demo

Sample setup: a folder `logs` containing `auth.log` and `sys.log`.

### 1. First run (creates the baseline)

```
> python integrity.py logs
Baseline saved for 2 file(s).
```

### 2. Run again, nothing changed

```
> python integrity.py logs
All files OK - no tampering found.
```

### 3. A log file was modified

```
> echo hacked >> logs\auth.log
> python integrity.py logs
MODIFIED: C:\project\logs\auth.log (content changed!)
WARNING: 1 problem(s) found - possible tampering!
```

### 4. A log file was deleted

```
> python integrity.py logs
MISSING : C:\project\logs\sys.log (deleted?)
WARNING: 1 problem(s) found - possible tampering!
```

### 5. A new, unknown file appeared

```
> python integrity.py logs
NEW     : C:\project\logs\new.log (not in saved list)
WARNING: 1 problem(s) found - possible tampering!
```

### 6. Accept the current state as the new baseline

```
> python integrity.py logs --reinit
Baseline saved for 2 file(s).

> python integrity.py logs
All files OK - no tampering found.
```

## How the code is organized

| Function | What it does |
|---|---|
| `hash_file()` | Computes the SHA-256 hash of one file, reading it in small chunks |
| `get_files()` | Returns the single file, or every file inside a folder |
| `compute_hashes()` | Builds the `{file: hash}` list |
| `save_baseline()` / `load_baseline()` | Writes and reads the baseline (JSON) with restricted permissions |
| `compare()` | Compares old and new hashes and prints the report |
| `main()` | Handles first use, comparison and `--reinit` |

## Limitations

- An attacker with full administrator access could also change the stored baseline. For stronger protection, keep a copy of the baseline on read-only or remote storage.
- Log files that are legitimately appended to will show as `MODIFIED`. Run `--reinit` after log rotation.