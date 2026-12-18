"""Reject missing, skipped, failed or incomplete NT3 JUnit receipts."""
import sys
from xml.etree import ElementTree


def main(path, expected):
    root = ElementTree.parse(path).getroot()
    cases = root.findall(".//testcase")
    passed = 0
    for case in cases:
        bad = next((node.tag for node in case if node.tag in ("failure", "error", "skipped")), None)
        print(f"{case.get('classname')}::{case.get('name')} {bad or 'PASS'} {case.get('time')}s")
        passed += bad is None
    print(f"NT3 receipt: {passed}/{expected} passed; collected={len(cases)}")
    return 0 if passed == len(cases) == expected else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], int(sys.argv[2])))
