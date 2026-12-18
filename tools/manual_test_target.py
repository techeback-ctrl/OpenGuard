"""Run one explicitly selected pytest file or node in the existing isolated Lab."""
import argparse
from pathlib import Path
import subprocess
import sys


def target_path(value, root):
    file, separator, node = value.partition("::")
    path = Path(file)
    if (not file.startswith("tests/") or path.suffix != ".py"
            or any(part in ("..", ".") for part in file.split("/"))
            or "\\" in file or not (root / path).resolve().is_relative_to(root / "tests")
            or not (root / path).is_file() or (separator and not node.strip())
            or any(ord(char) < 32 for char in value)):
        raise ValueError("Choose an existing tests/...py file or exact pytest node ID")
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=("linux", "windows"))
    parser.add_argument("target")
    parser.add_argument("receipt")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        target = target_path(args.target, root)
    except ValueError as exc:
        parser.error(str(exc))
    module = "tools.windows_lab_pytest" if args.platform == "windows" else "pytest"
    receipt = str(Path(args.receipt).resolve())
    return subprocess.call([sys.executable, "-m", module, "-vv", "-ra", "--tb=short",
                            "--show-capture=no", "--no-showlocals",
                            "--junitxml=" + receipt, "--", target], cwd=root)


if __name__ == "__main__":
    sys.exit(main())
