"""The referee of the self-correcting loop.

lock <name>   remember what the tests look like, before fixing starts
run <name>    run the tests; refuse if they changed or 5 runs have failed
reset <name>  forget the lock (only when the user agrees)
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

MAX_FAILURES = 5


def fingerprints(name):
    """A short signature of each protected file, to detect any change."""
    files = [f"tests/test_{name}.py", "tests/conftest.py", "pytest.ini"]
    return {
        file: hashlib.sha256(Path(file).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for file in files
    }


def main():
    command, name = sys.argv[1], sys.argv[2]
    state_file = Path(".loop") / f"{name}.json"

    if command == "reset":
        state_file.unlink(missing_ok=True)
        print("Lock removed.")
    elif command == "lock":
        if state_file.exists():
            sys.exit("STOP: already locked. Ask the user before using reset.")
        state_file.parent.mkdir(exist_ok=True)
        state_file.write_text(json.dumps({"files": fingerprints(name), "failures": 0}))
        print("Tests locked.")
    elif command == "run":
        if not state_file.exists():
            sys.exit("STOP: lock the tests first.")
        state = json.loads(state_file.read_text())
        if fingerprints(name) != state["files"]:
            sys.exit("STOP: the tests were changed after locking. Undo that change.")
        if state["failures"] >= MAX_FAILURES:
            sys.exit(f"STOP: {MAX_FAILURES} failed runs. Report the problem to the user.")
        result = subprocess.run([sys.executable, "-m", "pytest", f"tests/test_{name}.py", "-q"])
        state["failures"] = 0 if result.returncode == 0 else state["failures"] + 1
        state_file.write_text(json.dumps(state))
        print("PASSED" if result.returncode == 0 else f"FAILED ({state['failures']}/{MAX_FAILURES})")
        sys.exit(result.returncode)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
