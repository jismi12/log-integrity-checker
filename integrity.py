"""
integrity.py - Log File Integrity Checker (beginner version)

Detects tampering of log files using SHA-256 hashes.

Usage:
    python integrity.py <file-or-folder>            first run: saves hashes; later runs: compares
    python integrity.py <file-or-folder> --reinit   reset the saved hashes (accept current files)
"""

import hashlib   # SHA-256 hashing
import json      # save/load the hash list
import os        # files and folders
import sys       # command-line arguments

# Secure location: a hidden folder in the user's home folder
BASELINE_DIR = os.path.join(os.path.expanduser("~"), ".log_integrity")


def baseline_path_for(target):
    """Each protected file/folder gets its own baseline file (named from its path)."""
    tag = hashlib.sha256(os.path.abspath(target).encode()).hexdigest()[:16]
    return os.path.join(BASELINE_DIR, "baseline_" + tag + ".json")


def hash_file(path):
    """Return the SHA-256 fingerprint of one file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(4096)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def get_files(path):
    """Return a list of files: the single file, or every file inside the folder."""
    if os.path.isfile(path):
        return [path]
    if not os.path.isdir(path):
        print("ERROR: '" + path + "' is not a file or folder.")
        sys.exit(2)
    files = []
    for folder, subfolders, names in os.walk(path):
        for name in names:
            files.append(os.path.join(folder, name))
    return files


def compute_hashes(path):
    """Return {file name: fingerprint} for every file."""
    result = {}
    for file in get_files(path):
        result[os.path.abspath(file)] = hash_file(file)
    return result


def save_baseline(baseline_file, hashes):
    """Store the fingerprints on disk, readable only by the owner."""
    os.makedirs(BASELINE_DIR, exist_ok=True)
    with open(baseline_file, "w") as f:
        json.dump(hashes, f, indent=2)
    try:
        os.chmod(BASELINE_DIR, 0o700)
        os.chmod(baseline_file, 0o600)
    except OSError:
        pass


def load_baseline(baseline_file):
    """Read the saved fingerprints back."""
    with open(baseline_file) as f:
        return json.load(f)


def compare(old, new):
    """Compare saved vs current fingerprints and print a clear report."""
    problems = 0
    for file in old:
        if file not in new:
            print("MISSING :", file, "(deleted?)")
            problems += 1
        elif old[file] != new[file]:
            print("MODIFIED:", file, "(content changed!)")
            problems += 1
    for file in new:
        if file not in old:
            print("NEW     :", file, "(not in saved list)")
            problems += 1
    if problems == 0:
        print("All files OK - no tampering found.")
    else:
        print("WARNING:", problems, "problem(s) found - possible tampering!")
    return problems


def main():
    if len(sys.argv) < 2:
        print("Usage: python integrity.py <file-or-folder> [--reinit]")
        return

    path = sys.argv[1]
    reinit = "--reinit" in sys.argv

    baseline_file = baseline_path_for(path)
    current = compute_hashes(path)

    # First use, or manual re-initialization
    if reinit or not os.path.exists(baseline_file):
        save_baseline(baseline_file, current)
        print("Baseline saved for", len(current), "file(s).")
        return

    # Normal use: compare with the saved list
    saved = load_baseline(baseline_file)
    problems = compare(saved, current)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()