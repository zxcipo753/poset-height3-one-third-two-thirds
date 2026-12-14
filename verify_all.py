"""Run the nine exact checks from any working directory."""

import ast
from pathlib import Path
import subprocess
import sys


SCRIPTS = Path(__file__).resolve().parent / "scripts"
CHECKS = (
    "verify_extensions.py",
    "verify_geometry.py",
    "verify_deadlines.py",
    "verify_slots.py",
    "verify_antichain.py",
    "verify_height.py",
    "verify_windows.py",
    "verify_prefix.py",
    "verify_obstructions.py",
)


def main():
    if {path.name for path in SCRIPTS.glob("verify_*.py")} != set(CHECKS):
        raise SystemExit("Unexpected or missing verification script")
    for name in CHECKS:
        tree = ast.parse((SCRIPTS / name).read_bytes(), filename=name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assert) or (
                isinstance(node, ast.Constant) and isinstance(node.value, float)
            ):
                raise SystemExit(f"{name} line {node.lineno} contains an assert or float literal")
    print("Source audit passed for nine scripts (no asserts or float literals).", flush=True)
    for index, name in enumerate(CHECKS, 1):
        print(f"\n[{index}/{len(CHECKS)}] {name}", flush=True)
        subprocess.run(
            [sys.executable, "-O", "-I", "-W", "error", "-B", name],
            cwd=SCRIPTS,
            check=True,
        )
    print("\nAll nine scripts passed.")


if __name__ == "__main__":
    main()
