"""Standard User only. Never call the elevated installer or pass it a user path."""
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile


def perform(ui, root, data, action, service):
    if not re.fullmatch(r"OpenGuardKidsLab-[a-f0-9]{32}", service):
        raise ValueError("Unexpected binding")
    if action == "install":
        ui.install(root, data)
    elif action == "check":
        ui.check_runtime(root, trusted=data)
    elif action == "open":
        child = ui.launch(root, service, trusted=data)
        try:
            return child.wait(timeout=2) or 2
        except subprocess.TimeoutExpired:
            return 0
    elif action == "remove":
        ui.uninstall(root, trusted=data)
    else:
        raise ValueError("Unknown UI operation")
    return 0


def main():
    import ogk_setup_core as ui
    from ui_build import PAYLOAD_SHA

    action, service = sys.argv[1:]
    ui.require_client()
    base = Path(os.environ["LOCALAPPDATA"])/"OpenGuardKidsCloudLab"
    if not base.is_absolute() or base.drive.startswith("\\") or Path(sys.argv[0]) != base/"ui.pyz":
        raise ValueError("Wrong UI folder")
    ui.check_parent(base/"View")
    with ZipFile(sys.argv[0]) as archive:
        data = ui.read_kit(archive.read("payload.zip"), PAYLOAD_SHA)
    return perform(ui, base/"View", data, action, service)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        raise SystemExit(2) from None
